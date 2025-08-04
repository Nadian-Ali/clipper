"""
Unit tests for session management functionality.

This module tests all session management features including:
- Session creation and validation
- JWT token handling
- Session refresh and revocation
- Concurrent session management
- Session expiration and cleanup
- Security features
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from src.user_management.session_service import SessionService, SessionStatus, SessionInfo


class TestSessionService:
    """Test cases for session management functionality."""
    
    @pytest.fixture
    def session_service(self):
        """Create a SessionService instance for testing."""
        service = SessionService(
            jwt_secret="test_secret_key_12345",
            session_timeout=3600,
            refresh_timeout=86400,
            max_concurrent_sessions=3
        )
        return service
    
    def test_session_service_initialization(self, session_service):
        """Test session service initialization."""
        assert session_service is not None
        assert hasattr(session_service, 'jwt_secret')
        assert hasattr(session_service, 'session_timeout')
        assert hasattr(session_service, 'refresh_timeout')
        assert hasattr(session_service, 'max_concurrent_sessions')
        assert hasattr(session_service, 'active_sessions')
        assert hasattr(session_service, 'user_sessions')
    
    def test_create_session_success(self, session_service):
        """Test successful session creation."""
        user_id = 'test_user_123'
        ip_address = '192.168.1.1'
        user_agent = 'Mozilla/5.0'
        
        result = session_service.create_session(user_id, ip_address, user_agent)
        
        assert result is not None
        assert 'session_id' in result
        assert 'access_token' in result
        assert 'refresh_token' in result
        assert 'expires_at' in result
        assert 'user_id' in result
        assert result['user_id'] == user_id
        
        # Check that session was stored
        session_id = result['session_id']
        assert session_id in session_service.active_sessions
        assert session_id in session_service.user_sessions[user_id]
    
    def test_create_session_concurrent_limit(self, session_service):
        """Test session creation with concurrent session limit."""
        user_id = 'test_user_123'
        ip_address = '192.168.1.1'
        user_agent = 'Mozilla/5.0'
        
        # Create maximum number of sessions
        sessions = []
        for i in range(4):  # Max is 3, so 4th should trigger cleanup
            result = session_service.create_session(user_id, ip_address, user_agent)
            sessions.append(result)
        
        # Should have only 3 active sessions
        assert len(session_service.user_sessions[user_id]) == 3
        assert len(session_service.active_sessions) == 3
    
    def test_validate_session_success(self, session_service):
        """Test successful session validation."""
        # Create a session
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        session_id = result['session_id']
        access_token = result['access_token']
        
        # Validate session
        is_valid, session_info = session_service.validate_session(session_id, access_token)
        
        assert is_valid is True
        assert session_info is not None
        assert session_info['user_id'] == user_id
        assert session_info['session_id'] == session_id
    
    def test_validate_session_invalid_token(self, session_service):
        """Test session validation with invalid token."""
        # Create a session
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        session_id = result['session_id']
        
        # Validate with invalid token
        is_valid, session_info = session_service.validate_session(session_id, 'invalid_token')
        
        assert is_valid is False
        assert session_info is None
    
    def test_validate_session_nonexistent(self, session_service):
        """Test session validation for non-existent session."""
        is_valid, session_info = session_service.validate_session('nonexistent_session', 'token')
        
        assert is_valid is False
        assert session_info is None
    
    def test_refresh_session_success(self, session_service):
        """Test successful session refresh."""
        # Create a session
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        session_id = result['session_id']
        refresh_token = result['refresh_token']
        
        # Refresh session
        refresh_result = session_service.refresh_session(session_id, refresh_token)
        
        assert refresh_result is not None
        assert 'access_token' in refresh_result
        assert 'refresh_token' in refresh_result
        assert 'expires_at' in refresh_result
        assert refresh_result['session_id'] == session_id
    
    def test_refresh_session_invalid_token(self, session_service):
        """Test session refresh with invalid token."""
        # Create a session
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        session_id = result['session_id']
        
        # Refresh with invalid token
        refresh_result = session_service.refresh_session(session_id, 'invalid_token')
        
        assert refresh_result is None
    
    def test_refresh_session_limit_exceeded(self, session_service):
        """Test session refresh when limit is exceeded."""
        # Create a session
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        session_id = result['session_id']
        refresh_token = result['refresh_token']
        
        # Refresh multiple times to exceed limit
        for i in range(6):  # Max refresh count is 5
            refresh_result = session_service.refresh_session(session_id, refresh_token)
            if refresh_result:
                refresh_token = refresh_result['refresh_token']
            else:
                break
        
        # Session should be revoked after exceeding limit
        assert session_id not in session_service.active_sessions
    
    def test_revoke_session_success(self, session_service):
        """Test successful session revocation."""
        # Create a session
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        session_id = result['session_id']
        
        # Revoke session
        revoked = session_service.revoke_session(session_id)
        
        assert revoked is True
        assert session_id not in session_service.active_sessions
        assert session_id not in session_service.user_sessions[user_id]
    
    def test_revoke_session_nonexistent(self, session_service):
        """Test session revocation for non-existent session."""
        revoked = session_service.revoke_session('nonexistent_session')
        
        assert revoked is False
    
    def test_revoke_user_sessions(self, session_service):
        """Test revoking all sessions for a user."""
        user_id = 'test_user_123'
        
        # Create multiple sessions
        for i in range(3):
            session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        # Revoke all sessions
        revoked_count = session_service.revoke_user_sessions(user_id)
        
        assert revoked_count == 3
        assert len(session_service.user_sessions[user_id]) == 0
    
    def test_revoke_user_sessions_keep_current(self, session_service):
        """Test revoking user sessions while keeping current one."""
        user_id = 'test_user_123'
        
        # Create multiple sessions
        sessions = []
        for i in range(3):
            result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
            sessions.append(result['session_id'])
        
        # Revoke all sessions except current
        keep_session = sessions[0]
        revoked_count = session_service.revoke_user_sessions(user_id, keep_session)
        
        assert revoked_count == 2
        assert keep_session in session_service.user_sessions[user_id]
        assert len(session_service.user_sessions[user_id]) == 1
    
    def test_get_user_sessions(self, session_service):
        """Test getting user sessions."""
        user_id = 'test_user_123'
        
        # Create multiple sessions
        for i in range(3):
            session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        # Get user sessions
        sessions = session_service.get_user_sessions(user_id)
        
        assert len(sessions) == 3
        for session in sessions:
            assert 'session_id' in session
            assert 'created_at' in session
            assert 'last_activity' in session
            assert 'ip_address' in session
            assert 'user_agent' in session
            assert 'refresh_count' in session
    
    def test_cleanup_expired_sessions(self, session_service):
        """Test cleanup of expired sessions."""
        user_id = 'test_user_123'
        
        # Create a session
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        session_id = result['session_id']
        
        # Manually expire the session
        session_info = session_service.active_sessions[session_id]
        session_info.expires_at = datetime.utcnow() - timedelta(hours=1)
        
        # Clean up expired sessions
        cleaned_count = session_service.cleanup_expired_sessions()
        
        assert cleaned_count == 1
        assert session_id not in session_service.active_sessions
        assert session_id not in session_service.user_sessions[user_id]
    
    def test_get_session_stats(self, session_service):
        """Test getting session statistics."""
        user_id = 'test_user_123'
        
        # Create some sessions
        for i in range(2):
            session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        # Get stats
        stats = session_service.get_session_stats()
        
        assert 'total_sessions' in stats
        assert 'active_sessions' in stats
        assert 'users_with_sessions' in stats
        assert 'user_session_counts' in stats
        assert 'session_timeout' in stats
        assert 'refresh_timeout' in stats
        assert 'max_concurrent_sessions' in stats
        
        assert stats['total_sessions'] == 2
        assert stats['active_sessions'] == 2
        assert stats['users_with_sessions'] == 1
        assert stats['user_session_counts'][user_id] == 2
    
    def test_check_suspicious_activity(self, session_service):
        """Test suspicious activity detection."""
        user_id = 'test_user_123'
        ip_address = '192.168.1.1'
        
        # Create sessions from same IP
        for i in range(4):  # More than threshold (3)
            session_service.create_session(user_id, ip_address, 'Mozilla/5.0')
        
        # Check for suspicious activity
        is_suspicious = session_service.check_suspicious_activity(user_id, ip_address)
        
        assert is_suspicious is True
    
    def test_update_session_activity(self, session_service):
        """Test updating session activity."""
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        session_id = result['session_id']
        
        # Get original activity time
        original_activity = session_service.active_sessions[session_id].last_activity
        
        # Update activity
        updated = session_service.update_session_activity(session_id)
        
        assert updated is True
        
        # Check that activity time was updated
        new_activity = session_service.active_sessions[session_id].last_activity
        assert new_activity > original_activity
    
    def test_session_expiration(self, session_service):
        """Test session expiration handling."""
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        session_id = result['session_id']
        access_token = result['access_token']
        
        # Manually expire the session
        session_info = session_service.active_sessions[session_id]
        session_info.expires_at = datetime.utcnow() - timedelta(hours=1)
        
        # Try to validate expired session
        is_valid, session_info = session_service.validate_session(session_id, access_token)
        
        assert is_valid is False
        assert session_info is None
    
    def test_session_status_management(self, session_service):
        """Test session status management."""
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        session_id = result['session_id']
        
        # Check initial status
        session_info = session_service.active_sessions[session_id]
        assert session_info.status == SessionStatus.ACTIVE
        
        # Revoke session
        session_service.revoke_session(session_id)
        assert session_info.status == SessionStatus.REVOKED
    
    def test_jwt_token_generation(self, session_service):
        """Test JWT token generation."""
        user_id = 'test_user_123'
        result = session_service.create_session(user_id, '192.168.1.1', 'Mozilla/5.0')
        
        access_token = result['access_token']
        refresh_token = result['refresh_token']
        
        # Decode tokens
        import jwt
        access_payload = jwt.decode(access_token, session_service.jwt_secret, algorithms=['HS256'])
        refresh_payload = jwt.decode(refresh_token, session_service.jwt_secret, algorithms=['HS256'])
        
        assert access_payload['type'] == 'access'
        assert refresh_payload['type'] == 'refresh'
        assert access_payload['user_id'] == user_id
        assert refresh_payload['user_id'] == user_id
    
    def test_complete_session_flow(self, session_service):
        """Test complete session management flow."""
        user_id = 'test_user_123'
        ip_address = '192.168.1.1'
        user_agent = 'Mozilla/5.0'
        
        # Step 1: Create session
        result = session_service.create_session(user_id, ip_address, user_agent)
        session_id = result['session_id']
        access_token = result['access_token']
        refresh_token = result['refresh_token']
        
        assert session_id in session_service.active_sessions
        
        # Step 2: Validate session
        is_valid, session_info = session_service.validate_session(session_id, access_token)
        assert is_valid is True
        
        # Step 3: Refresh session
        refresh_result = session_service.refresh_session(session_id, refresh_token)
        assert refresh_result is not None
        
        # Step 4: Update activity
        updated = session_service.update_session_activity(session_id)
        assert updated is True
        
        # Step 5: Get user sessions
        sessions = session_service.get_user_sessions(user_id)
        assert len(sessions) == 1
        
        # Step 6: Revoke session
        revoked = session_service.revoke_session(session_id)
        assert revoked is True
        assert session_id not in session_service.active_sessions
    
    def test_error_handling(self, session_service):
        """Test error handling in session operations."""
        # Test with invalid data
        try:
            session_service.create_session('', '', '')
        except Exception as e:
            assert isinstance(e, RuntimeError)
        
        # Test validation with invalid data
        is_valid, session_info = session_service.validate_session('', '')
        assert is_valid is False
        assert session_info is None
        
        # Test refresh with invalid data
        refresh_result = session_service.refresh_session('', '')
        assert refresh_result is None


if __name__ == "__main__":
    pytest.main([__file__]) 