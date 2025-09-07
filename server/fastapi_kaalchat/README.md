# KaalChat FastAPI Server

## Security Constraint: KAALKA v5.0.0 ONLY

**CRITICAL**: This server uses **ONLY** Kaalka v5.0.0 for ALL encryption operations. 

### Prohibited Cryptographic Libraries:
- ❌ NO JWT/HS256/RS256
- ❌ NO bcrypt/scrypt/pbkdf2  
- ❌ NO AES/ChaCha20/Salsa20
- ❌ NO SHA/HMAC/HKDF
- ❌ NO X25519/Ed25519/RSA
- ❌ NO libsodium/OpenSSL/cryptography

### ✅ ONLY ALLOWED: Kaalka v5.0.0

## Authentication Flow

1. **Registration**: User registers with public key → Server returns Kaalka-encrypted token
2. **Login**: User login → Server returns Kaalka-encrypted token  
3. **API Access**: All requests use `Authorization: Bearer <kaalka_encrypted_token>`
4. **Token Validation**: Server decrypts token using Kaalka (NO JWT verification)

## Server Operations

The server performs these operations with Kaalka:
- ✅ Authentication token encryption/decryption
- ✅ Envelope structure validation (without decrypting client messages)
- ✅ Pulse check validation
- ✅ Server-side data encryption
- ❌ **NEVER decrypts client messages** (end-to-end encryption maintained)

## Installation

```bash
cd server/fastapi_kaalchat
pip install -r requirements.txt
```

## Environment Setup

Copy `.env` file and configure:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

## Database Setup

```sql
-- PostgreSQL setup
CREATE DATABASE kaalchat;
CREATE USER kaalchat WITH PASSWORD 'kaalchat_secure_2024';
GRANT ALL PRIVILEGES ON DATABASE kaalchat TO kaalchat;
```

## Run Server

```bash
# Development
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Authentication
- `POST /register` - Register new user (returns Kaalka token)
- `POST /login` - Login user (returns Kaalka token)

### Messaging  
- `POST /send` - Send encrypted envelope (server never decrypts)
- `POST /fetch` - Fetch encrypted messages
- `POST /pulsecheck` - Validate envelope without decrypting

### Users
- `GET /users/{user_id}/public_key` - Get user's public key

### Files
- `POST /upload/request_url` - Request file upload URL

## Security Architecture

```
Client Message Flow:
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Client A      │    │   KaalChat       │    │   Client B      │
│                 │    │   Server         │    │                 │
│ 1. Encrypt with │───▶│ 2. Validate      │───▶│ 3. Decrypt with │
│    Kaalka       │    │    envelope      │    │    Kaalka       │
│                 │    │    (NO decrypt)  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘

Authentication Flow:
┌─────────────────┐    ┌──────────────────┐
│   Client        │    │   Server         │
│                 │    │                  │
│ 1. Login        │───▶│ 2. Generate      │
│    Request      │    │    Kaalka token  │
│                 │◀───│                  │
│ 3. Store        │    │ 4. Validate      │
│    Kaalka token │───▶│    Kaalka token  │
└─────────────────┘    └──────────────────┘
```

## Compliance

- ✅ Zero-knowledge server architecture
- ✅ End-to-end encryption maintained  
- ✅ No plaintext message storage
- ✅ Kaalka-only cryptographic operations
- ✅ Time-based encryption validation
- ✅ Replay attack protection