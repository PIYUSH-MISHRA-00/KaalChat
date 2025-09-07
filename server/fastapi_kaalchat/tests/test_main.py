# FASTAPI SERVER TESTS
# KaalChat v1.0.0 - Test server endpoints and authentication

import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
import json
from datetime import datetime
import sys
import os

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from main import app, get_current_user
from kaalka_adapter import get_kaalka_adapter


class TestKaalChatServer:
    """Test suite for KaalChat FastAPI server"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_db_pool(self):
        """Mock database pool"""
        with patch('main.db_pool') as mock_pool:
            mock_conn = AsyncMock()
            mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
            yield mock_conn
    
    @pytest.fixture
    def mock_redis(self):
        """Mock Redis client"""
        with patch('main.redis_client') as mock_redis:
            yield mock_redis
    
    @pytest.fixture
    def sample_user(self):
        """Sample user data for testing"""
        return {
            'user_id': 'test_user_2024',
            'display_name': 'Test User',
            'public_key': 'base64_encoded_public_key_here'
        }
    
    @pytest.fixture
    def sample_envelope(self):
        """Sample Kaalka envelope for testing"""
        return {
            'senderId': 'alice_2024',
            'receiverId': 'bob_crypto',
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5,
            'seq': 1,
            'ciphertext': 'kaalka_encrypted_content',
            'seal': 'kaalka_generated_seal'
        }
    
    def test_health_check(self, client):
        """Test server health check endpoint"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['service'] == 'KaalChat Server'
        assert data['version'] == '1.0.0'
        assert data['encryption'] == 'Kaalka v5.0.0'
        assert data['status'] == 'operational'
        assert 'timestamp' in data
    
    @patch('main.db_pool')
    def test_register_user_success(self, mock_db_pool, client, sample_user):
        """Test successful user registration"""
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = None  # User doesn't exist
        mock_conn.execute.return_value = None   # Insert succeeds
        
        response = client.post("/register", json=sample_user)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['status'] == 'success'
        assert data['user_id'] == sample_user['user_id']
        assert 'token' in data  # Should return Kaalka token
    
    @patch('main.db_pool')
    def test_register_user_duplicate(self, mock_db_pool, client, sample_user):
        """Test registration with duplicate user ID"""
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = {'user_id': sample_user['user_id']}  # User exists
        
        response = client.post("/register", json=sample_user)
        
        assert response.status_code == 409
        data = response.json()
        assert 'User already exists' in data['detail']
    
    @patch('main.db_pool')
    def test_login_user_success(self, mock_db_pool, client):
        """Test successful user login"""
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = {
            'user_id': 'test_user',
            'display_name': 'Test User'
        }
        mock_conn.execute.return_value = None
        
        login_data = {'user_id': 'test_user'}
        response = client.post("/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['status'] == 'success'
        assert data['user_id'] == 'test_user'
        assert 'token' in data
    
    @patch('main.db_pool')
    def test_login_user_not_found(self, mock_db_pool, client):
        """Test login with non-existent user"""
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = None  # User not found
        
        login_data = {'user_id': 'nonexistent_user'}
        response = client.post("/login", json=login_data)
        
        assert response.status_code == 404
        data = response.json()
        assert 'User not found' in data['detail']
    
    def test_send_message_no_auth(self, client, sample_envelope):
        """Test sending message without authentication"""
        message_data = {
            'envelope': sample_envelope,
            'recipient_id': 'bob_crypto'
        }
        
        response = client.post("/send", json=message_data)
        
        assert response.status_code == 401  # Unauthorized
    
    @patch('main.get_current_user')
    @patch('main.db_pool')
    @patch('main.redis_client')
    def test_send_message_success(self, mock_redis, mock_db_pool, mock_auth, client, sample_envelope):
        """Test successful message sending"""
        # Mock authentication
        mock_auth.return_value = 'alice_2024'
        
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = {'user_id': 'bob_crypto'}  # Recipient exists
        mock_conn.execute.return_value = None
        
        # Mock Redis
        mock_redis.lpush.return_value = None
        
        message_data = {
            'envelope': sample_envelope,
            'recipient_id': 'bob_crypto'
        }
        
        headers = {'Authorization': 'Bearer test_token'}
        response = client.post("/send", json=message_data, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
    
    def test_send_message_invalid_envelope(self, client):
        """Test sending message with invalid envelope"""
        invalid_envelope = {
            'senderId': 'alice',
            # Missing required fields
        }
        
        message_data = {
            'envelope': invalid_envelope,
            'recipient_id': 'bob'
        }
        
        headers = {'Authorization': 'Bearer test_token'}
        
        with patch('main.get_current_user', return_value='alice'):
            response = client.post("/send", json=message_data, headers=headers)
        
        assert response.status_code == 400  # Bad request
    
    @patch('main.get_current_user')
    @patch('main.db_pool')
    def test_fetch_messages_success(self, mock_db_pool, mock_auth, client):
        """Test successful message fetching"""
        # Mock authentication
        mock_auth.return_value = 'test_user'
        
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetch.return_value = [
            {
                'envelope': {'senderId': 'alice', 'ciphertext': 'encrypted'},
                'sender_id': 'alice',
                'timestamp': datetime.utcnow(),
                'id': 1
            }
        ]
        mock_conn.execute.return_value = None
        
        fetch_data = {'user_id': 'test_user'}
        headers = {'Authorization': 'Bearer test_token'}
        
        response = client.post("/fetch", json=fetch_data, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['status'] == 'success'
        assert 'messages' in data
        assert data['count'] == 1
    
    def test_fetch_messages_unauthorized_user(self, client):
        """Test fetching messages for different user"""
        fetch_data = {'user_id': 'other_user'}
        headers = {'Authorization': 'Bearer test_token'}
        
        with patch('main.get_current_user', return_value='test_user'):
            response = client.post("/fetch", json=fetch_data, headers=headers)
        
        assert response.status_code == 403  # Forbidden
    
    def test_pulse_check_valid_envelope(self, client, sample_envelope):
        """Test pulse check with valid envelope"""
        request_data = {'envelope': sample_envelope}
        
        response = client.post("/pulsecheck", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['status'] == 'success'
        assert data['valid'] is True
    
    def test_pulse_check_invalid_envelope(self, client):
        """Test pulse check with invalid envelope"""
        invalid_envelope = {
            'senderId': 'alice',
            # Missing required fields
        }
        
        request_data = {'envelope': invalid_envelope}
        
        response = client.post("/pulsecheck", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['status'] == 'success'
        assert data['valid'] is False
    
    @patch('main.db_pool')
    def test_get_user_public_key_success(self, mock_db_pool, client):
        """Test getting user's public key"""
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = {
            'public_key': 'test_public_key',
            'display_name': 'Test User'
        }
        
        response = client.get("/users/test_user/public_key")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data['user_id'] == 'test_user'
        assert data['public_key'] == 'test_public_key'
        assert data['display_name'] == 'Test User'
    
    @patch('main.db_pool')
    def test_get_user_public_key_not_found(self, mock_db_pool, client):
        """Test getting public key for non-existent user"""
        # Mock database operations
        mock_conn = AsyncMock()
        mock_db_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.fetchrow.return_value = None  # User not found
        
        response = client.get("/users/nonexistent/public_key")
        
        assert response.status_code == 404
    
    def test_request_upload_url(self, client):
        """Test requesting file upload URL"""
        request_data = {
            'file_id': 'test_file_123',
            'chunk_id': 'chunk_001',
            'chunk_size': 1024
        }
        
        headers = {'Authorization': 'Bearer test_token'}
        
        with patch('main.get_current_user', return_value='test_user'):
            response = client.post("/upload/request_url", json=request_data, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert 'upload_url' in data
        assert 'expires_in' in data


class TestKaalkaAuthentication:
    """Test Kaalka-only authentication system"""
    
    def test_kaalka_token_generation(self):
        """Test Kaalka token generation (no JWT)"""
        from main import _generate_kaalka_token
        
        user_id = "test_user_2024"
        
        # Generate token
        token = _generate_kaalka_token(user_id)
        
        assert token is not None
        assert len(token) > 0
        assert token != user_id  # Should be encrypted
    
    @patch('main.get_kaalka_adapter')
    def test_kaalka_token_validation(self, mock_adapter):
        """Test Kaalka token validation"""
        # Mock adapter behavior
        mock_adapter_instance = AsyncMock()
        mock_adapter.return_value = mock_adapter_instance
        mock_adapter_instance.decrypt_text.return_value = "test_user:2024-01-15T10:30:00"
        
        # Create mock credentials
        from fastapi.security import HTTPAuthorizationCredentials
        
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="kaalka_encrypted_token"
        )
        
        # Test token validation
        async def test_validation():
            with patch.dict(os.environ, {
                'KAALKA_AUTH_CONTEXT': 'test_context',
                'ACCESS_TOKEN_EXPIRE_MINUTES': '1440'
            }):
                user_id = await get_current_user(credentials)
                assert user_id == "test_user"
        
        # Run async test
        asyncio.run(test_validation())
    
    def test_no_jwt_dependencies(self):
        """Verify no JWT/HS256 dependencies are used"""
        # This test ensures we're not importing JWT libraries
        import main
        
        # Check that main module doesn't import JWT
        source = open(main.__file__).read()
        
        assert 'jwt' not in source.lower()
        assert 'hs256' not in source.lower()
        assert 'jose' not in source.lower()
        assert 'bcrypt' not in source.lower()


class TestServerSecurity:
    """Test server security constraints"""
    
    def test_server_never_decrypts_client_messages(self):
        """Verify server never decrypts client message content"""
        # This test verifies the security constraint that server
        # only validates envelopes without decrypting client messages
        
        adapter = get_kaalka_adapter()
        
        client_envelope = {
            'senderId': 'client',
            'receiverId': 'server',
            'timestamp': datetime.utcnow().isoformat(),
            'window': 5,
            'seq': 1,
            'ciphertext': 'client_secret_message_encrypted',
            'seal': 'client_generated_seal'
        }
        
        # Server should only validate structure, not decrypt content
        assert adapter.validate_envelope_structure(client_envelope) is True
        assert adapter.pulse_check(client_envelope) is True
        
        # Server should NOT have methods to decrypt client ciphertext
        assert not hasattr(adapter, 'decrypt_client_message')
        assert not hasattr(adapter, 'decrypt_envelope_content')
    
    def test_kaalka_only_constraint(self):
        """Verify only Kaalka is used for encryption"""
        # Check that no prohibited crypto libraries are imported
        import main
        import kaalka_adapter
        
        for module in [main, kaalka_adapter]:
            source = open(module.__file__).read().lower()
            
            # Prohibited crypto libraries
            prohibited = [
                'cryptography', 'pycrypto', 'pycryptodome', 
                'hashlib', 'hmac', 'bcrypt', 'scrypt',
                'aes', 'chacha', 'salsa', 'rsa', 'ed25519'
            ]
            
            for lib in prohibited:
                assert lib not in source, f"Prohibited library {lib} found in {module.__file__}"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])