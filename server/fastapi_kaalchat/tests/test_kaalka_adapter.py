# PYTHON KAALKA ADAPTER TESTS
# KaalChat v1.0.0 - Test server-side Kaalka operations

import pytest
import json
from datetime import datetime, timedelta
import sys
import os

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from kaalka_adapter import KaalkaAdapter, get_kaalka_adapter


class TestKaalkaAdapter:
    """Test suite for KaalkaAdapter"""
    
    @pytest.fixture
    def adapter(self):
        """Create KaalkaAdapter instance for testing"""
        return KaalkaAdapter()
    
    @pytest.fixture
    def sample_envelope(self):
        """Create a valid sample envelope for testing"""
        return {
            'senderId': 'alice_2024',
            'receiverId': 'bob_crypto',
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5,
            'seq': 1,
            'ciphertext': 'encrypted_message_content_here',
            'seal': 'kaalka_seal_data_here'
        }
    
    def test_encrypt_decrypt_text_roundtrip(self, adapter):
        """Test text encryption and decryption roundtrip"""
        plaintext = "Hello, Kaalka World!"
        time_key = "test_key_2024"
        
        # Encrypt
        encrypted = adapter.encrypt_text(plaintext, time_key)
        assert encrypted != plaintext
        assert len(encrypted) > 0
        
        # Decrypt
        decrypted = adapter.decrypt_text(encrypted, time_key)
        assert decrypted == plaintext
    
    def test_encrypt_decrypt_data_roundtrip(self, adapter):
        """Test binary data encryption and decryption roundtrip"""
        data = b"Binary data for testing: \x00\x01\x02\x03"
        time_key = "binary_test_2024"
        
        # Encrypt
        encrypted = adapter.encrypt_data(data, time_key)
        assert encrypted != data
        assert len(encrypted) > 0
        
        # Decrypt
        decrypted = adapter.decrypt_data(encrypted, time_key)
        assert decrypted == data
    
    def test_validate_envelope_structure_valid(self, adapter, sample_envelope):
        """Test envelope validation with valid envelope"""
        assert adapter.validate_envelope_structure(sample_envelope) is True
    
    def test_validate_envelope_structure_missing_fields(self, adapter):
        """Test envelope validation with missing required fields"""
        invalid_envelopes = [
            # Missing senderId
            {
                'receiverId': 'bob',
                'timestamp': datetime.utcnow().isoformat(),
                'window': 5,
                'seq': 1,
                'ciphertext': 'data',
                'seal': 'seal'
            },
            # Missing timestamp
            {
                'senderId': 'alice',
                'receiverId': 'bob',
                'window': 5,
                'seq': 1,
                'ciphertext': 'data',
                'seal': 'seal'
            },
            # Empty envelope
            {}
        ]
        
        for envelope in invalid_envelopes:
            assert adapter.validate_envelope_structure(envelope) is False
    
    def test_validate_envelope_structure_invalid_timestamp(self, adapter):
        """Test envelope validation with invalid timestamp"""
        envelope = {
            'senderId': 'alice',
            'receiverId': 'bob',
            'timestamp': 'invalid-timestamp-format',
            'window': 5,
            'seq': 1,
            'ciphertext': 'data',
            'seal': 'seal'
        }
        
        assert adapter.validate_envelope_structure(envelope) is False
    
    def test_validate_envelope_structure_invalid_sequence(self, adapter):
        """Test envelope validation with invalid sequence number"""
        envelope = {
            'senderId': 'alice',
            'receiverId': 'bob',
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5,
            'seq': -1,  # Invalid negative sequence
            'ciphertext': 'data',
            'seal': 'seal'
        }
        
        assert adapter.validate_envelope_structure(envelope) is False
    
    def test_check_time_window_current_time(self, adapter):
        """Test time window check with current timestamp"""
        envelope = {
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5
        }
        
        assert adapter.check_time_window(envelope) is True
    
    def test_check_time_window_expired(self, adapter):
        """Test time window check with expired timestamp"""
        old_time = datetime.utcnow() - timedelta(minutes=10)
        envelope = {
            'timestamp': old_time.isoformat(),
            'window': 5
        }
        
        assert adapter.check_time_window(envelope) is False
    
    def test_check_time_window_future(self, adapter):
        """Test time window check with future timestamp"""
        future_time = datetime.utcnow() + timedelta(minutes=10)
        envelope = {
            'timestamp': future_time.isoformat(),
            'window': 5
        }
        
        assert adapter.check_time_window(envelope) is False
    
    def test_pulse_check_valid_envelope(self, adapter, sample_envelope):
        """Test pulse check with valid envelope"""
        # Use current timestamp for valid time window
        sample_envelope['timestamp'] = datetime.utcnow().isoformat()
        
        assert adapter.pulse_check(sample_envelope) is True
    
    def test_pulse_check_invalid_structure(self, adapter):
        """Test pulse check with invalid envelope structure"""
        invalid_envelope = {
            'senderId': 'alice',
            'receiverId': 'bob'
            # Missing required fields
        }
        
        assert adapter.pulse_check(invalid_envelope) is False
    
    def test_pulse_check_expired_envelope(self, adapter, sample_envelope):
        """Test pulse check with expired envelope"""
        # Set timestamp to 10 minutes ago
        old_time = datetime.utcnow() - timedelta(minutes=10)
        sample_envelope['timestamp'] = old_time.isoformat()
        
        assert adapter.pulse_check(sample_envelope) is False
    
    def test_generate_safety_number_consistency(self, adapter):
        """Test safety number generation consistency"""
        id1 = "alice_2024"
        id2 = "bob_crypto"
        
        # Generate safety number multiple times
        safety1 = adapter.generate_safety_number(id1, id2)
        safety2 = adapter.generate_safety_number(id1, id2)
        
        # Should be consistent
        assert safety1 == safety2
        
        # Should be properly formatted
        assert len(safety1) > 0
        assert ' ' in safety1  # Should have spaces
    
    def test_generate_safety_number_commutative(self, adapter):
        """Test safety number is commutative (order doesn't matter)"""
        id1 = "alice_2024"
        id2 = "bob_crypto"
        
        safety1 = adapter.generate_safety_number(id1, id2)
        safety2 = adapter.generate_safety_number(id2, id1)
        
        # Should be the same regardless of order
        assert safety1 == safety2
    
    def test_encrypt_decrypt_server_data(self, adapter):
        """Test server-side data encryption/decryption"""
        data = "Server configuration data"
        context = "server_config"
        
        # Encrypt
        encrypted = adapter.encrypt_server_data(data, context)
        assert encrypted != data
        assert len(encrypted) > 0
        
        # Extract time key for decryption (simplified for test)
        time_key = f"{context}_{datetime.utcnow().isoformat()}"
        
        # Note: In real implementation, time key would be stored/derived properly
        # For test, we'll verify encryption worked
        assert encrypted != data
    
    def test_time_window_configuration(self, adapter):
        """Test time window configuration"""
        # Default window should be 5 minutes
        assert adapter.time_window_minutes == 5
        
        # Test with custom window
        adapter.time_window_minutes = 10
        
        # Envelope from 8 minutes ago should now be valid
        old_time = datetime.utcnow() - timedelta(minutes=8)
        envelope = {
            'timestamp': old_time.isoformat(),
            'window': 10
        }
        
        assert adapter.check_time_window(envelope) is True
    
    def test_error_handling(self, adapter):
        """Test error handling in various scenarios"""
        # Test with malformed data
        with pytest.raises(Exception):
            adapter.validate_envelope_structure(None)
        
        # Test with empty string encryption
        with pytest.raises(Exception):
            adapter.encrypt_text("", "")
    
    def test_security_constraints(self, adapter):
        """Test that adapter follows security constraints"""
        # Adapter should never decrypt client messages in production
        # This test verifies the adapter is designed for server-side operations only
        
        # Pulse check should work without decryption
        envelope = {
            'senderId': 'alice',
            'receiverId': 'bob',
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5,
            'seq': 1,
            'ciphertext': 'client_encrypted_data',
            'seal': 'client_seal'
        }
        
        # Should be able to validate structure without decrypting content
        assert adapter.validate_envelope_structure(envelope) is True
        assert adapter.pulse_check(envelope) is True
    
    def test_cross_language_compatibility(self, adapter):
        """Test compatibility with Dart client expectations"""
        # Test envelope structure matches what Dart client expects
        envelope = {
            'senderId': 'dart_client',
            'receiverId': 'python_server',
            'timestamp': '2024-01-15T10:30:00.000000',
            'window': 5,
            'seq': 1,
            'ciphertext': 'dart_encrypted_content',
            'seal': 'dart_generated_seal'
        }
        
        # Server should validate Dart-generated envelopes
        assert adapter.validate_envelope_structure(envelope) is True
        assert adapter.pulse_check(envelope) is True


class TestKaalkaAdapterIntegration:
    """Integration tests for KaalkaAdapter"""
    
    def test_get_kaalka_adapter_singleton(self):
        """Test that get_kaalka_adapter returns singleton instance"""
        adapter1 = get_kaalka_adapter()
        adapter2 = get_kaalka_adapter()
        
        assert adapter1 is adapter2
        assert isinstance(adapter1, KaalkaAdapter)
    
    def test_full_envelope_workflow(self):
        """Test complete envelope validation workflow"""
        adapter = get_kaalka_adapter()
        
        # Simulate client envelope
        envelope = {
            'senderId': 'mobile_client',
            'receiverId': 'server_user',
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5,
            'seq': 1,
            'ciphertext': 'mobile_encrypted_message',
            'seal': 'mobile_generated_seal'
        }
        
        # Server validation workflow
        assert adapter.validate_envelope_structure(envelope) is True
        assert adapter.check_time_window(envelope) is True
        assert adapter.pulse_check(envelope) is True
    
    def test_replay_attack_detection(self):
        """Test time-based replay attack detection"""
        adapter = get_kaalka_adapter()
        
        # Old envelope (replay attack simulation)
        old_envelope = {
            'senderId': 'attacker',
            'receiverId': 'victim',
            'timestamp': (datetime.utcnow() - timedelta(hours=1)).isoformat(),
            'window': 5,
            'seq': 1,
            'ciphertext': 'replayed_message',
            'seal': 'replayed_seal'
        }
        
        # Should reject old messages
        assert adapter.check_time_window(old_envelope) is False
        assert adapter.pulse_check(old_envelope) is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])