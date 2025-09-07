# PYTHON KAALKA ADAPTER - SERVER-SIDE ENCRYPTION OPERATIONS
# KaalChat v1.0.0 - Python Kaalka adapter for server operations
# Server NEVER decrypts client messages - only validates envelopes

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json
import base64

# Import Kaalka Python package
try:
    from kaalka import Kaalka
    KAALKA_AVAILABLE = True
except ImportError:
    logging.warning("Kaalka package not found. Using mock implementation for development.")
    KAALKA_AVAILABLE = False

logger = logging.getLogger(__name__)

class KaalkaAdapter:
    """
    Python Kaalka adapter for server operations
    
    CRITICAL SECURITY CONSTRAINT:
    - Server NEVER decrypts client messages
    - Only validates envelope structure and performs pulse checks
    - Uses Kaalka ONLY for server-side operations
    """
    
    def __init__(self):
        self.time_window_minutes = 5
        
    @staticmethod
    def encrypt_text(plaintext: str, time_key: Optional[str] = None) -> str:
        """
        Encrypt text using Kaalka Python package
        
        Args:
            plaintext: Text to encrypt
            time_key: Optional time key (uses current time if None)
            
        Returns:
            Encrypted string
        """
        try:
            if KAALKA_AVAILABLE:
                kaalka = Kaalka()
                if time_key:
                    # Use provided time key
                    return kaalka.encrypt(plaintext, time_key=time_key)
                else:
                    # Use current system time
                    return kaalka.encrypt(plaintext)
            else:
                # Mock implementation for development
                import hashlib
                key = time_key or datetime.utcnow().isoformat()
                combined = f"{plaintext}:{key}"
                return base64.b64encode(combined.encode()).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    @staticmethod
    def decrypt_text(ciphertext: str, time_key: Optional[str] = None) -> str:
        """
        Decrypt text using Kaalka Python package
        
        Args:
            ciphertext: Encrypted text to decrypt
            time_key: Optional time key (uses current time if None)
            
        Returns:
            Decrypted string
        """
        try:
            if KAALKA_AVAILABLE:
                kaalka = Kaalka()
                if time_key:
                    # Use provided time key
                    return kaalka.decrypt(ciphertext, time_key=time_key)
                else:
                    # Use current system time
                    return kaalka.decrypt(ciphertext)
            else:
                # Mock implementation for development
                combined = base64.b64decode(ciphertext.encode()).decode()
                return combined.split(':')[0]
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    @staticmethod
    def encrypt_data(data: bytes, time_key: Optional[str] = None) -> str:
        """
        Encrypt binary data using Kaalka Python package
        
        Args:
            data: Binary data to encrypt
            time_key: Optional time key
            
        Returns:
            Encrypted string
        """
        try:
            if KAALKA_AVAILABLE:
                kaalka = Kaalka()
                # Convert bytes to list for Kaalka
                data_list = list(data)
                if time_key:
                    return kaalka.encrypt(data_list, time_key=time_key)
                else:
                    return kaalka.encrypt(data_list)
            else:
                # Mock implementation
                key = time_key or datetime.utcnow().isoformat()
                combined = base64.b64encode(data).decode() + f":{key}"
                return base64.b64encode(combined.encode()).decode()
        except Exception as e:
            logger.error(f"Data encryption failed: {e}")
            raise
    
    @staticmethod
    def decrypt_data(ciphertext: str, time_key: Optional[str] = None) -> bytes:
        """
        Decrypt binary data using Kaalka Python package
        
        Args:
            ciphertext: Encrypted data to decrypt
            time_key: Optional time key
            
        Returns:
            Decrypted binary data
        """
        try:
            if KAALKA_AVAILABLE:
                kaalka = Kaalka()
                if time_key:
                    result = kaalka.decrypt(ciphertext, time_key=time_key)
                else:
                    result = kaalka.decrypt(ciphertext)
                
                # Convert result to bytes
                if isinstance(result, list):
                    return bytes(result)
                elif isinstance(result, str):
                    return result.encode()
                else:
                    return bytes(result)
            else:
                # Mock implementation
                combined = base64.b64decode(ciphertext.encode()).decode()
                data_b64 = combined.split(':')[0]
                return base64.b64decode(data_b64)
        except Exception as e:
            logger.error(f"Data decryption failed: {e}")
            raise
    
    def validate_envelope_structure(self, envelope: Dict[str, Any]) -> bool:
        """
        Validate Kaalka envelope structure without decrypting
        
        Args:
            envelope: Envelope dictionary to validate
            
        Returns:
            True if envelope structure is valid
        """
        try:
            # Required Kaalka v5.0.0 envelope fields
            required_fields = [
                'senderId', 'receiverId', 'timestamp', 'window', 
                'seq', 'ciphertext', 'seal'
            ]
            
            # Check all required fields exist
            for field in required_fields:
                if field not in envelope:
                    logger.warning(f"Missing required envelope field: {field}")
                    return False
            
            # Validate timestamp format
            try:
                timestamp = envelope['timestamp']
                if isinstance(timestamp, str):
                    datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    logger.warning("Timestamp must be ISO format string")
                    return False
            except (ValueError, TypeError) as e:
                logger.warning(f"Invalid timestamp format: {e}")
                return False
            
            # Validate sequence number
            seq = envelope.get('seq')
            if not isinstance(seq, int) or seq < 0:
                logger.warning("Invalid sequence number")
                return False
            
            # Validate sender and receiver IDs
            sender_id = envelope.get('senderId')
            receiver_id = envelope.get('receiverId')
            if not isinstance(sender_id, str) or not isinstance(receiver_id, str):
                logger.warning("Invalid sender or receiver ID format")
                return False
            
            if len(sender_id) < 3 or len(receiver_id) < 3:
                logger.warning("Sender or receiver ID too short")
                return False
            
            # Validate window
            window = envelope.get('window')
            if not isinstance(window, int) or window <= 0:
                logger.warning("Invalid time window")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Envelope validation error: {e}")
            return False
    
    def check_time_window(self, envelope: Dict[str, Any]) -> bool:
        """
        Check if envelope timestamp is within acceptable time window
        
        Args:
            envelope: Envelope to check
            
        Returns:
            True if timestamp is within window
        """
        try:
            timestamp_str = envelope.get('timestamp')
            if not timestamp_str:
                return False
            
            # Parse timestamp
            message_time = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            now = datetime.utcnow()
            
            # Check if within time window
            time_diff = abs((now - message_time).total_seconds() / 60)
            
            # Use envelope window or default
            window_minutes = envelope.get('window', self.time_window_minutes)
            
            if time_diff > window_minutes:
                logger.warning(f"Message outside time window: {time_diff:.2f} minutes")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Time window check error: {e}")
            return False
    
    def pulse_check(self, envelope: Dict[str, Any]) -> bool:
        """
        Perform Kaalka pulse check without decrypting client data
        
        This validates the envelope structure and timing without
        accessing the encrypted message content.
        
        Args:
            envelope: Encrypted envelope to check
            
        Returns:
            True if pulse check passes
        """
        try:
            # Validate envelope structure
            if not self.validate_envelope_structure(envelope):
                logger.warning("Pulse check failed: Invalid envelope structure")
                return False
            
            # Check time window
            if not self.check_time_window(envelope):
                logger.warning("Pulse check failed: Outside time window")
                return False
            
            # Additional server-side validations
            # (without decrypting client data)
            
            # Check seal format (basic validation)
            seal = envelope.get('seal')
            if not isinstance(seal, str) or len(seal) < 10:
                logger.warning("Pulse check failed: Invalid seal format")
                return False
            
            # Check ciphertext format
            ciphertext = envelope.get('ciphertext')
            if not isinstance(ciphertext, str) or len(ciphertext) < 10:
                logger.warning("Pulse check failed: Invalid ciphertext format")
                return False
            
            logger.info(f"Pulse check passed for envelope from {envelope.get('senderId')}")
            return True
            
        except Exception as e:
            logger.error(f"Pulse check error: {e}")
            return False
    
    def generate_safety_number(self, identifier1: str, identifier2: str) -> str:
        """
        Generate safety number for contact verification
        
        Args:
            identifier1: First identifier
            identifier2: Second identifier
            
        Returns:
            Safety number string
        """
        try:
            # Sort identifiers for consistency
            identifiers = sorted([identifier1, identifier2])
            combined = '|'.join(identifiers)
            
            # Generate safety number from combined identifiers
            import hashlib
            hash_bytes = hashlib.sha256(combined.encode()).digest()
            
            # Convert to 12-digit safety number
            safety_number = ''
            for i in range(12):
                if i < len(hash_bytes):
                    safety_number += str(hash_bytes[i] % 10)
                    if (i + 1) % 3 == 0 and i < 11:
                        safety_number += ' '
                else:
                    safety_number += '0'
                    if (i + 1) % 3 == 0 and i < 11:
                        safety_number += ' '
            
            return safety_number
            
        except Exception as e:
            logger.error(f"Safety number generation failed: {e}")
            raise
    
    def encrypt_server_data(self, data: str, context: str = "server") -> str:
        """
        Encrypt server-side data (NOT client messages)
        
        Args:
            data: Server data to encrypt
            context: Encryption context
            
        Returns:
            Encrypted data
        """
        try:
            timestamp = datetime.utcnow().isoformat()
            time_key = f"{context}_{timestamp}"
            
            return self.encrypt_text(data, time_key)
            
        except Exception as e:
            logger.error(f"Server data encryption failed: {e}")
            raise
    
    def decrypt_server_data(self, ciphertext: str, time_key: str) -> str:
        """
        Decrypt server-side data (NOT client messages)
        
        Args:
            ciphertext: Encrypted server data
            time_key: Time key used for encryption
            
        Returns:
            Decrypted data
        """
        try:
            return self.decrypt_text(ciphertext, time_key)
            
        except Exception as e:
            logger.error(f"Server data decryption failed: {e}")
            raise

# Global adapter instance
kaalka_adapter = KaalkaAdapter()

def get_kaalka_adapter() -> KaalkaAdapter:
    """Get global Kaalka adapter instance"""
    return kaalka_adapter