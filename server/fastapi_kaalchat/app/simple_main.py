# Simple FastAPI Server for KaalChat Demo
# KaalChat v1.0.0 - Basic message relay server without database

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import logging
import os
from datetime import datetime

# Import Kaalka Python package
from kaalka import Kaalka
from .kaalka_adapter import get_kaalka_adapter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="KaalChat Server (Demo)",
    description="Simple messaging server with Kaalka v5.0.0 encryption",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for demo
users = {}
messages = []

# Pydantic models
class UserLogin(BaseModel):
    user_id: str = Field(..., min_length=3, max_length=50)

class UserRegistration(BaseModel):
    user_id: str = Field(..., min_length=3, max_length=50)
    display_name: str = Field(..., max_length=100)
    public_key: str = Field(..., description="Base64 encoded public key")

class EnvelopeMessage(BaseModel):
    envelope: Dict[str, Any] = Field(..., description="Kaalka encrypted envelope")
    recipient_id: str = Field(..., min_length=3, max_length=50)

class PulseCheckRequest(BaseModel):
    envelope: Dict[str, Any]

# Kaalka server operations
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
            
            return True
        except Exception as e:
            logger.error(f"Pulse check failed: {e}")
            return False

# API Routes

@app.get("/")
async def root():
    """Server health check"""
    return {
        "service": "KaalChat Server (Demo)",
        "version": "1.0.0",
        "encryption": "Kaalka v5.0.0",
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/register")
async def register_user(user: UserRegistration):
    """Register a new user with their public key"""
    try:
        # Check if user already exists
        if user.user_id in users:
            raise HTTPException(
                status_code=409,
                detail="User already exists"
            )
        
        # Store user
        users[user.user_id] = {
            "display_name": user.display_name,
            "public_key": user.public_key,
            "created_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"User registered: {user.user_id}")
        
        return {
            "status": "success",
            "message": "User registered successfully",
            "user_id": user.user_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Registration failed"
        )

@app.post("/login")
async def login_user(login: UserLogin):
    """Login user"""
    try:
        # Verify user exists
        if login.user_id not in users:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        user = users[login.user_id]
        
        logger.info(f"User logged in: {login.user_id}")
        
        return {
            "status": "success",
            "message": "Login successful",
            "user_id": login.user_id,
            "display_name": user["display_name"]
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Login failed"
        )

@app.post("/send")
async def send_message(message: EnvelopeMessage):
    """Send encrypted message (server never decrypts)"""
    try:
        envelope = message.envelope
        
        # Validate envelope structure and perform pulse check
        if not await KaalkaServer.pulse_check(envelope):
            raise HTTPException(
                status_code=400,
                detail="Invalid envelope or failed pulse check"
            )
        
        # Check recipient exists
        if message.recipient_id not in users:
            raise HTTPException(
                status_code=404,
                detail="Recipient not found"
            )
        
        # Store encrypted envelope (server never decrypts)
        messages.append({
            "envelope": envelope,
            "recipient_id": message.recipient_id,
            "timestamp": datetime.utcnow().isoformat(),
            "delivered": False
        })
        
        logger.info(f"Message sent from {envelope.get('senderId')} to {message.recipient_id}")
        
        return {
            "status": "success",
            "message": "Message sent successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send message failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to send message"
        )

@app.get("/fetch/{user_id}")
async def fetch_messages(user_id: str):
    """Fetch encrypted messages for user"""
    try:
        # Check user exists
        if user_id not in users:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        # Get user's messages
        user_messages = [
            {
                "envelope": msg["envelope"],
                "timestamp": msg["timestamp"]
            }
            for msg in messages
            if msg["recipient_id"] == user_id
        ]
        
        logger.info(f"Fetched {len(user_messages)} messages for {user_id}")
        
        return {
            "status": "success",
            "messages": user_messages,
            "count": len(user_messages)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fetch messages failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch messages"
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
            status_code=500,
            detail="Pulse check failed"
        )

@app.get("/users/{user_id}/public_key")
async def get_user_public_key(user_id: str):
    """Get user's public key for encryption"""
    try:
        if user_id not in users:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        user = users[user_id]
        
        return {
            "user_id": user_id,
            "public_key": user["public_key"],
            "display_name": user["display_name"]
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get public key failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to get public key"
        )

if __name__ == "__main__":
    import uvicorn
    
    # Configure server
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    # Start server
    uvicorn.run(
        "simple_main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )