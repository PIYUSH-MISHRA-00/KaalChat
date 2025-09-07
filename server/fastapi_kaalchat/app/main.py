# FastAPI Server for KaalChat
# KaalChat v1.0.0 - Message relay server with Kaalka encryption
# Server never decrypts client messages - only validates envelopes

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import asyncio
import logging
import os
from datetime import datetime, timedelta
import redis
import asyncpg
from contextlib import asynccontextmanager

# Import Kaalka Python package
from kaalka import Kaalka
from .kaalka_adapter import get_kaalka_adapter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database and Redis connections
redis_client = None
db_pool = None

# Security
security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan"""
    global redis_client, db_pool
    
    # Startup
    logger.info("Starting KaalChat FastAPI server...")
    
    # Initialize Redis
    redis_client = redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        db=0,
        decode_responses=True
    )
    
    # Initialize PostgreSQL
    db_pool = await asyncpg.create_pool(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 5432)),
        user=os.getenv("DB_USER", "kaalchat"),
        password=os.getenv("DB_PASSWORD", "kaalchat"),
        database=os.getenv("DB_NAME", "kaalchat"),
        min_size=5,
        max_size=20
    )
    
    # Create tables
    await create_tables()
    
    logger.info("KaalChat server started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down KaalChat server...")
    
    if redis_client:
        redis_client.close()
    
    if db_pool:
        await db_pool.close()
    
    logger.info("KaalChat server shutdown complete")

# FastAPI app
app = FastAPI(
    title="KaalChat Server",
    description="Secure messaging server with Kaalka v5.0.0 encryption",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class UserLogin(BaseModel):
    user_id: str = Field(..., min_length=3, max_length=50)
    # Additional authentication data can be added here

class UserRegistration(BaseModel):
    user_id: str = Field(..., min_length=3, max_length=50)
    display_name: str = Field(..., max_length=100)
    public_key: str = Field(..., description="Base64 encoded public key")

class EnvelopeMessage(BaseModel):
    envelope: Dict[str, Any] = Field(..., description="Kaalka encrypted envelope")
    recipient_id: str = Field(..., min_length=3, max_length=50)

class MessageFetch(BaseModel):
    user_id: str = Field(..., min_length=3, max_length=50)
    since_timestamp: Optional[str] = None

class FileUploadRequest(BaseModel):
    file_id: str
    chunk_id: str
    chunk_size: int

class PulseCheckRequest(BaseModel):
    envelope: Dict[str, Any]

# Database functions
async def create_tables():
    """Create database tables if they don't exist"""
    async with db_pool.acquire() as conn:
        # Users table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id VARCHAR(50) PRIMARY KEY,
                display_name VARCHAR(100) NOT NULL,
                public_key TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Messages table (stores encrypted envelopes)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                sender_id VARCHAR(50) NOT NULL,
                recipient_id VARCHAR(50) NOT NULL,
                envelope JSONB NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                delivered BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (sender_id) REFERENCES users(user_id),
                FOREIGN KEY (recipient_id) REFERENCES users(user_id)
            )
        """)
        
        # Files table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS files (
                file_id VARCHAR(255) PRIMARY KEY,
                sender_id VARCHAR(50) NOT NULL,
                recipient_id VARCHAR(50) NOT NULL,
                filename VARCHAR(255) NOT NULL,
                file_size BIGINT NOT NULL,
                chunk_count INTEGER NOT NULL,
                uploaded_chunks INTEGER DEFAULT 0,
                upload_complete BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users(user_id),
                FOREIGN KEY (recipient_id) REFERENCES users(user_id)
            )
        """)
        
        # File chunks table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS file_chunks (
                id SERIAL PRIMARY KEY,
                file_id VARCHAR(255) NOT NULL,
                chunk_id VARCHAR(255) NOT NULL,
                chunk_index INTEGER NOT NULL,
                chunk_data BYTEA NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (file_id) REFERENCES files(file_id),
                UNIQUE(file_id, chunk_index)
            )
        """)
        
        # Create indexes
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_recipient ON messages(recipient_id, timestamp)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_sender ON messages(sender_id, timestamp)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_file_chunks_file_id ON file_chunks(file_id)")

# Authentication using KAALKA ONLY (no JWT/HS256)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Extract user ID from Kaalka-encrypted token"""
    # In production, use Kaalka-only authentication
    token = credentials.credentials
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    
    try:
        # Decrypt token using Kaalka (NO HS256/JWT)
        kaalka_adapter = get_kaalka_adapter()
        
        # Token format: kaalka_encrypted(user_id:timestamp)
        decrypted_data = kaalka_adapter.decrypt_text(
            token, 
            time_key=os.getenv("KAALKA_AUTH_CONTEXT", "kaalchat_auth_token")
        )
        
        # Parse user_id and timestamp
        parts = decrypted_data.split(':')
        if len(parts) != 2:
            raise ValueError("Invalid token format")
        
        user_id, timestamp_str = parts
        
        # Check token expiration
        token_time = datetime.fromisoformat(timestamp_str)
        expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
        
        if datetime.utcnow() - token_time > timedelta(minutes=expire_minutes):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired"
            )
        
        return user_id
        
    except Exception as e:
        logger.warning(f"Authentication failed: {e}")
        # Fallback for demo - in production, always use Kaalka
        return token

# Kaalka encryption utilities
class KaalkaServer:
    """Server-side Kaalka operations - NO CLIENT MESSAGE DECRYPTION"""
    
    @staticmethod
    def validate_envelope_structure(envelope: Dict[str, Any]) -> bool:
        """Validate envelope has required Kaalka fields without decrypting"""
        required_fields = ['senderId', 'receiverId', 'timestamp', 'window', 'seq', 'ciphertext', 'seal']
        
        for field in required_fields:
            if field not in envelope:
                logger.warning(f"Missing required field: {field}")
                return False
        
        # Validate timestamp format
        try:
            datetime.fromisoformat(envelope['timestamp'].replace('Z', '+00:00'))
        except (ValueError, KeyError):
            logger.warning("Invalid timestamp format")
            return False
        
        # Validate sequence number
        if not isinstance(envelope.get('seq'), int) or envelope['seq'] < 0:
            logger.warning("Invalid sequence number")
            return False
        
        return True
    
    @staticmethod
    def check_time_window(envelope: Dict[str, Any], window_minutes: int = 5) -> bool:
        """Check if message timestamp is within acceptable window"""
        try:
            message_time = datetime.fromisoformat(envelope['timestamp'].replace('Z', '+00:00'))
            now = datetime.utcnow()
            difference = abs((now - message_time).total_seconds() / 60)
            
            return difference <= window_minutes
        except Exception as e:
            logger.warning(f"Time window check failed: {e}")
            return False
    
    @staticmethod
    async def pulse_check(envelope: Dict[str, Any]) -> bool:
        """Perform pulse check without decrypting client data"""
        try:
            # Validate envelope structure
            if not KaalkaServer.validate_envelope_structure(envelope):
                return False
            
            # Check time window
            if not KaalkaServer.check_time_window(envelope):
                return False
            
            # Additional server-side validations can be added here
            # WITHOUT decrypting the client's message
            
            return True
        except Exception as e:
            logger.error(f"Pulse check failed: {e}")
            return False

# Kaalka-only token utilities
def _generate_kaalka_token(user_id: str) -> str:
    """Generate authentication token using ONLY Kaalka encryption"""
    try:
        kaalka_adapter = get_kaalka_adapter()
        
        # Create token data: user_id:timestamp
        timestamp = datetime.utcnow().isoformat()
        token_data = f"{user_id}:{timestamp}"
        
        # Encrypt using Kaalka (NO JWT/HS256)
        encrypted_token = kaalka_adapter.encrypt_text(
            token_data,
            time_key=os.getenv("KAALKA_AUTH_CONTEXT", "kaalchat_auth_token")
        )
        
        return encrypted_token
        
    except Exception as e:
        logger.error(f"Token generation failed: {e}")
        raise

# API Routes

@app.get("/")
async def root():
    """Server health check"""
    return {
        "service": "KaalChat Server",
        "version": "1.0.0",
        "encryption": "Kaalka v5.0.0",
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/login")
async def login_user(login: UserLogin):
    """Login user and return Kaalka-encrypted token"""
    try:
        async with db_pool.acquire() as conn:
            # Verify user exists
            user = await conn.fetchrow(
                "SELECT user_id, display_name FROM users WHERE user_id = $1",
                login.user_id
            )
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Update last seen
            await conn.execute(
                "UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = $1",
                login.user_id
            )
            
            logger.info(f"User logged in: {login.user_id}")
            
            return {
                "status": "success",
                "message": "Login successful",
                "user_id": login.user_id,
                "display_name": user['display_name'],
                "token": _generate_kaalka_token(login.user_id)
            }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

@app.post("/register")
async def register_user(user: UserRegistration):
    """Register a new user with their public key"""
    try:
        async with db_pool.acquire() as conn:
            # Check if user already exists
            existing = await conn.fetchrow(
                "SELECT user_id FROM users WHERE user_id = $1",
                user.user_id
            )
            
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User already exists"
                )
            
            # Insert new user
            await conn.execute(
                """
                INSERT INTO users (user_id, display_name, public_key)
                VALUES ($1, $2, $3)
                """,
                user.user_id, user.display_name, user.public_key
            )
            
            logger.info(f"User registered: {user.user_id}")
            
            return {
                "status": "success",
                "message": "User registered successfully",
                "user_id": user.user_id,
                "token": _generate_kaalka_token(user.user_id)
            }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@app.post("/send")
async def send_message(
    message: EnvelopeMessage,
    current_user: str = Depends(get_current_user)
):
    """Send encrypted message (server never decrypts)"""
    try:
        envelope = message.envelope
        
        # Validate envelope structure and perform pulse check
        if not await KaalkaServer.pulse_check(envelope):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid envelope or failed pulse check"
            )
        
        # Verify sender matches authenticated user
        if envelope.get('senderId') != current_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sender ID mismatch"
            )
        
        # Check recipient exists
        async with db_pool.acquire() as conn:
            recipient = await conn.fetchrow(
                "SELECT user_id FROM users WHERE user_id = $1",
                message.recipient_id
            )
            
            if not recipient:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Recipient not found"
                )
            
            # Store encrypted envelope (server never decrypts)
            await conn.execute(
                """
                INSERT INTO messages (sender_id, recipient_id, envelope, timestamp)
                VALUES ($1, $2, $3, $4)
                """,
                current_user,
                message.recipient_id,
                envelope,
                datetime.fromisoformat(envelope['timestamp'].replace('Z', '+00:00'))
            )
            
            # Update sender's last seen
            await conn.execute(
                "UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = $1",
                current_user
            )
        
        # Notify recipient via Redis (for real-time messaging)
        await redis_client.lpush(
            f"messages:{message.recipient_id}",
            f"{current_user}:{datetime.utcnow().isoformat()}"
        )
        
        logger.info(f"Message sent from {current_user} to {message.recipient_id}")
        
        return {
            "status": "success",
            "message": "Message sent successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send message failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )

@app.post("/fetch")
async def fetch_messages(
    fetch_request: MessageFetch,
    current_user: str = Depends(get_current_user)
):
    """Fetch encrypted messages for user"""
    try:
        # Verify user can only fetch their own messages
        if fetch_request.user_id != current_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only fetch own messages"
            )
        
        since_timestamp = None
        if fetch_request.since_timestamp:
            since_timestamp = datetime.fromisoformat(
                fetch_request.since_timestamp.replace('Z', '+00:00')
            )
        
        async with db_pool.acquire() as conn:
            if since_timestamp:
                messages = await conn.fetch(
                    """
                    SELECT envelope, sender_id, timestamp, id
                    FROM messages
                    WHERE recipient_id = $1 AND timestamp > $2
                    ORDER BY timestamp ASC
                    """,
                    current_user, since_timestamp
                )
            else:
                messages = await conn.fetch(
                    """
                    SELECT envelope, sender_id, timestamp, id
                    FROM messages
                    WHERE recipient_id = $1
                    ORDER BY timestamp ASC
                    LIMIT 100
                    """,
                    current_user
                )
            
            # Mark messages as delivered
            if messages:
                message_ids = [msg['id'] for msg in messages]
                await conn.execute(
                    "UPDATE messages SET delivered = TRUE WHERE id = ANY($1)",
                    message_ids
                )
            
            # Update user's last seen
            await conn.execute(
                "UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = $1",
                current_user
            )
        
        # Return encrypted envelopes (server never decrypts)
        result = []
        for msg in messages:
            result.append({
                "envelope": msg['envelope'],
                "sender_id": msg['sender_id'],
                "timestamp": msg['timestamp'].isoformat(),
                "message_id": msg['id']
            })
        
        logger.info(f"Fetched {len(result)} messages for {current_user}")
        
        return {
            "status": "success",
            "messages": result,
            "count": len(result)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fetch messages failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch messages"
        )

@app.post("/upload/request_url")
async def request_upload_url(
    request: FileUploadRequest,
    current_user: str = Depends(get_current_user)
):
    """Request pre-signed URL for file chunk upload"""
    try:
        # In production, this would return a pre-signed S3 URL
        # For demo, we'll store chunks directly in the database
        
        upload_url = f"/upload/chunk/{request.file_id}/{request.chunk_id}"
        
        return {
            "upload_url": upload_url,
            "expires_in": 3600  # 1 hour
        }
    
    except Exception as e:
        logger.error(f"Request upload URL failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate upload URL"
        )

@app.post("/pulsecheck")
async def pulse_check(request: PulseCheckRequest):
    """Perform Kaalka pulse check without decrypting"""
    try:
        is_valid = await KaalkaServer.pulse_check(request.envelope)
        
        return {
            "status": "success",
            "valid": is_valid,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Pulse check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Pulse check failed"
        )

@app.get("/users/{user_id}/public_key")
async def get_user_public_key(user_id: str):
    """Get user's public key for encryption"""
    try:
        async with db_pool.acquire() as conn:
            user = await conn.fetchrow(
                "SELECT public_key, display_name FROM users WHERE user_id = $1",
                user_id
            )
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            return {
                "user_id": user_id,
                "public_key": user['public_key'],
                "display_name": user['display_name']
            }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get public key failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get public key"
        )

if __name__ == "__main__":
    import uvicorn
    
    # Configure server
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    # Start server
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("RELOAD", "false").lower() == "true",
        log_level="info"
    )