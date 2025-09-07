# KaalChat Protocol Specification v1.0.0

## Table of Contents
1. [Overview](#overview)
2. [Security Model](#security-model)
3. [Kaalka Integration](#kaalka-integration)
4. [Time-First Protocol](#time-first-protocol)
5. [Envelope Structure](#envelope-structure)
6. [Message Flow](#message-flow)
7. [File Transfer](#file-transfer)
8. [Authentication](#authentication)
9. [Server Architecture](#server-architecture)
10. [Security Considerations](#security-considerations)

## Overview

KaalChat implements a secure messaging protocol using **ONLY** Kaalka v5.0.0 encryption. The protocol is designed with a zero-knowledge server architecture where the server never decrypts client messages.

### Design Principles
- **Kaalka-Only Constraint**: No external cryptographic libraries allowed
- **Zero-Knowledge Server**: Server cannot decrypt message contents
- **Time-First Protocol**: All operations are time-based with replay protection
- **Cross-Platform Compatibility**: Dart ↔ Python interoperability
- **Audit-Ready**: Complete security event logging

## Security Model

### Threat Model
```
PROTECTED AGAINST:
✅ Server compromise (zero-knowledge architecture)
✅ Replay attacks (time window validation)
✅ Message tampering (Kaalka seal verification)
✅ Traffic analysis (envelope structure protection)
✅ Cryptographic downgrade (Kaalka-only constraint)

ASSUMPTIONS:
⚠️  Client devices are secure
⚠️  Kaalka v5.0.0 implementation is secure
⚠️  Time synchronization is available
⚠️  Network transport provides basic delivery
```

### Security Properties
- **Confidentiality**: Only intended recipients can read messages
- **Integrity**: Messages cannot be modified without detection
- **Authenticity**: Message origin can be verified
- **Forward Secrecy**: Past messages remain secure if keys compromised
- **Replay Protection**: Old messages cannot be reused

## Kaalka Integration

### Kaalka v5.0.0 Usage
```
KaalChat uses ONLY the following Kaalka v5.0.0 components:

📦 Dart (Flutter):
- import 'package:kaalka/kaalka_protocol.dart'
- import 'package:kaalka/kaalka_file.dart'  
- import 'package:kaalka/kaalka.dart'

📦 Python (Server):
- from kaalka import Kaalka

🚫 FORBIDDEN:
- Any external crypto libraries
- SHA/HMAC/HKDF/X25519/libsodium
- JWT/HS256 for authentication
```

### Kaalka Operations

#### Text Encryption (Dart)
```dart
// Encrypt message
final kaalka = Kaalka();
final encrypted = await kaalka.encrypt(plaintext, timeKey: timeKey);

// Decrypt message  
final decrypted = await kaalka.decrypt(ciphertext, timeKey: timeKey);
```

#### Envelope Encryption (Dart)
```dart
// Create encrypted envelope
final envelope = KaalkaProtocol.encryptEnvelope(
  plaintext,
  senderId,
  receiverId,
  timestamp: timestamp,
);

// Decrypt envelope
final protocol = KaalkaProtocol();
final plaintext = protocol.decryptEnvelope(
  envelope,
  receiverId,
  timestamp: timestamp,
);
```

#### File Encryption (Dart)
```dart
// Encrypt file chunks
final chunks = KaalkaFile.encryptFileChunks(
  fileBytes,
  senderId,
  receiverId,
  timestamp: timestamp,
);

// Decrypt file chunks
final fileBytes = KaalkaFile.decryptFileChunks(
  encryptedChunks,
  receiverId,
  timestamp: timestamp,
);
```

#### Server Operations (Python)
```python
# Server NEVER decrypts - only validates
kaalka = Kaalka()

# For server-side data only
encrypted = kaalka.encrypt(server_data, time_key=context)
decrypted = kaalka.decrypt(encrypted, time_key=context)
```

## Time-First Protocol

### Kaalka Ritual Sequence
```
1. RESONANCE → Initial time synchronization
2. WEAVE     → Message encryption with timestamp
3. SEAL      → Integrity verification
4. LEDGER    → Server validation (no decryption)
5. FILEWEAVE → File chunk encryption (if applicable)
```

### Time Window Validation
```
Message Acceptance Window: 5 minutes
├── message_time = parse(envelope.timestamp)
├── current_time = now()  
├── difference = abs(current_time - message_time)
└── accept = (difference <= 5 minutes)

REPLAY PROTECTION:
- Messages older than 5 minutes are rejected
- Future messages (clock skew) are rejected
- Sequence numbers prevent duplicate delivery
```

### Time Key Generation
```
Time keys are derived from:
├── ISO timestamp (UTC)
├── Sender identifier  
├── Receiver identifier
└── Message sequence number

Example: "2024-01-15T10:30:00.000Z:alice:bob:1"
```

## Envelope Structure

### Standard Message Envelope
```json
{
  "senderId": "string",      // Sender identifier
  "receiverId": "string",    // Receiver identifier  
  "timestamp": "ISO-8601",   // UTC timestamp
  "window": 5,               // Time window (minutes)
  "seq": 1,                  // Sequence number
  "ciphertext": "string",    // Kaalka encrypted content
  "seal": "string"           // Kaalka integrity seal
}
```

### Envelope Validation Rules
```
REQUIRED FIELDS: ✅
├── senderId    (string, 3-50 chars)
├── receiverId  (string, 3-50 chars)
├── timestamp   (ISO-8601 UTC format)
├── window      (integer, 1-60 minutes)
├── seq         (integer, >= 0)
├── ciphertext  (string, non-empty)
└── seal        (string, Kaalka generated)

VALIDATION CHECKS: ✅
├── Timestamp format is valid ISO-8601
├── Timestamp is within time window
├── Sequence number is valid integer
├── Sender/receiver IDs are non-empty
└── Ciphertext and seal are present
```

### File Transfer Envelope
```json
{
  "senderId": "string",
  "receiverId": "string", 
  "timestamp": "ISO-8601",
  "window": 5,
  "seq": 1,
  "fileId": "string",        // Unique file identifier
  "fileName": "string",      // Original filename
  "fileSize": 12345,         // File size in bytes
  "chunkCount": 10,          // Total number of chunks
  "chunks": [                // Array of encrypted chunks
    {
      "chunkId": "string",   // Chunk identifier
      "chunkIndex": 0,       // Chunk sequence
      "chunkData": "string"  // Kaalka encrypted chunk
    }
  ],
  "seal": "string"
}
```

## Message Flow

### Client-to-Client Message Flow
```
1. SENDER CLIENT:
   ├── Compose message
   ├── Encrypt with Kaalka
   ├── Create envelope
   ├── Sign with seal
   └── Send to server

2. SERVER:
   ├── Validate envelope structure
   ├── Check time window
   ├── Verify seal (no decryption)
   ├── Store encrypted envelope
   └── Notify recipient

3. RECIPIENT CLIENT:
   ├── Fetch encrypted envelope
   ├── Validate sender/timestamp
   ├── Decrypt with Kaalka
   ├── Verify message integrity
   └── Display message
```

### Sequence Diagram
```
Alice                Server               Bob
  │                    │                  │
  │ 1. Encrypt msg     │                  │
  │ 2. Create envelope │                  │
  │ 3. POST /send ────▶│                  │
  │                    │ 4. Validate      │
  │                    │ 5. Store encrypted│
  │                    │ 6. Notify ──────▶│
  │                    │                  │ 7. GET /fetch
  │                    │ 8. Return envelope◀─────│
  │                    │                  │ 9. Decrypt msg
  │                    │                  │ 10. Display
```

## File Transfer

### FileWeave Protocol
```
Large files are encrypted using Kaalka FileWeave:

1. CHUNKING:
   ├── Split file into 64KB chunks
   ├── Generate chunk sequence
   └── Create chunk metadata

2. ENCRYPTION:
   ├── Encrypt each chunk with Kaalka
   ├── Derive per-chunk keys
   └── Generate chunk seals

3. TRANSFER:
   ├── Upload chunks to server
   ├── Server validates structure
   └── Recipient downloads chunks

4. REASSEMBLY:
   ├── Download all chunks
   ├── Decrypt with Kaalka
   ├── Verify chunk integrity
   └── Reconstruct original file
```

### Chunk Structure
```json
{
  "chunkId": "uuid",
  "chunkIndex": 0,
  "chunkSize": 65536,
  "chunkData": "kaalka_encrypted_data",
  "chunkSeal": "kaalka_integrity_seal"
}
```

## Authentication

### Kaalka-Only Authentication
```
NO JWT/HS256 ALLOWED - Using Kaalka ONLY:

1. IDENTITY GENERATION:
   ├── Generate Kaalka Sundial identity
   ├── Store in secure platform storage
   └── Export as vault for backup

2. TOKEN GENERATION:
   ├── Create token: "user_id:timestamp"
   ├── Encrypt with Kaalka using auth context
   └── Send encrypted token to client

3. TOKEN VALIDATION:
   ├── Decrypt token with Kaalka
   ├── Parse user_id and timestamp
   ├── Validate expiration time
   └── Authorize user actions
```

### Authentication Flow
```
Client                          Server
  │                              │
  │ 1. Generate identity          │
  │ 2. POST /register ──────────▶│
  │                              │ 3. Store user data
  │ 4. POST /login ──────────────▶│
  │                              │ 5. Generate Kaalka token
  │ 6. Receive encrypted token ◀──│
  │ 7. Store token                │
  │ 8. Use token in requests ────▶│
  │                              │ 9. Validate with Kaalka
```

## Server Architecture

### Zero-Knowledge Design
```
SERVER NEVER DECRYPTS CLIENT MESSAGES

Allowed Operations:
✅ Validate envelope structure
✅ Check timestamp windows  
✅ Verify Kaalka seals
✅ Store encrypted envelopes
✅ Route messages to recipients
✅ Perform pulse checks

Forbidden Operations:
❌ Decrypt message content
❌ Access plaintext data
❌ Perform content analysis
❌ Store unencrypted messages
❌ Use non-Kaalka crypto
```

### Server Components
```
1. ENVELOPE VALIDATOR:
   ├── Structure validation
   ├── Time window checks
   ├── Sequence verification
   └── Seal validation

2. MESSAGE RELAY:
   ├── Encrypted storage
   ├── Recipient routing
   ├── Delivery tracking
   └── Real-time notifications

3. PULSE CHECK SERVICE:
   ├── Replay attack detection
   ├── Time synchronization
   ├── Health monitoring
   └── Security auditing
```

### API Endpoints
```
POST /register           # User registration
POST /login              # User authentication
POST /send               # Send encrypted message
GET  /fetch/{user_id}    # Fetch user messages
POST /pulsecheck         # Validate envelope
GET  /users/{id}/public_key  # Get user public key
```

## Security Considerations

### Cryptographic Security
```
KAALKA v5.0.0 ONLY:
✅ Time-based encryption
✅ Forward secrecy
✅ Replay protection
✅ Integrity verification
✅ Cross-platform compatibility

FORBIDDEN LIBRARIES:
❌ OpenSSL/LibreSSL
❌ libsodium  
❌ Cryptography library
❌ PyCryptodome
❌ JWT libraries
❌ Any non-Kaalka crypto
```

### Operational Security
```
SERVER SECURITY:
├── Zero-knowledge architecture
├── Encrypted audit logs
├── Time-based access controls
├── Envelope validation only
└── No message content access

CLIENT SECURITY:
├── Platform secure storage
├── Identity backup/restore
├── Contact verification
├── Safety number checking
└── Time synchronization
```

### Audit Compliance
```
AUDIT TRAIL:
├── All security events logged
├── Cryptographic operations tracked
├── User actions recorded
├── Server validations logged
└── Time synchronization monitored

COMPLIANCE FEATURES:
├── Zero-knowledge proofs
├── Cryptographic verification
├── Time-based validation
├── Integrity checking
└── Replay attack prevention
```

### Known Limitations
```
CURRENT LIMITATIONS:
├── Requires time synchronization
├── 5-minute time window constraint
├── Single-device identity (v1.0.0)
├── No voice/video calling yet
└── Limited group management

MITIGATION STRATEGIES:
├── NTP time synchronization
├── Configurable time windows
├── Vault-based identity backup
├── Future multi-device support
└── Enhanced group features planned
```

## Version History

### v1.0.0 (Current)
- Initial release with Kaalka v5.0.0
- Zero-knowledge server architecture
- Cross-platform Flutter application
- Comprehensive testing suite
- Complete protocol implementation

### Future Versions
- v1.1.0: Mobile deployment
- v1.2.0: Desktop applications  
- v2.0.0: Advanced features
- v3.0.0: Enterprise deployment

---

**PROTOCOL COMPLIANCE**: This specification ensures complete compliance with Kaalka v5.0.0 security requirements and zero-knowledge server architecture principles.