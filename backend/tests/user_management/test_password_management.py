"""
Unit tests for password management functionality.

This module tests all password-related functionality including:
- Password reset requests
- Password reset confirmation
- Password strength validation
- Password change for authenticated users
- Email-based password reset flow
"""

import pytest
import jwt
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from firebase_admin.auth import UserNotFoundError

from src.user_management.auth_service import AuthService, RegistrationData


class TestPasswordManagement:
    """Test cases for password management functionality."""
    
    @pytest.fixture
    def auth_service(self):
        """Create an AuthService instance for testing."""
        with patch('src.user_management.auth_service.firebase_admin') as mock_firebase:
            mock_firebase._apps = {}
            service = AuthService()
            return service
    
    @pytest.fixture
    def valid_reset_token_payload(self):
        """Create a valid password reset token payload."""
        return {
            'uid': 'test_uid_123',
            'type': 'password_reset',
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
    
    def test_reset_password_request_success(self, auth_service):
        """Test successful password reset request."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = {
                'uid': 'test_uid_123',
                'email': 'test@example.com'
            }
            
            result = auth_service.reset_password_request('test@example.com')
            
            assert result['success'] is True
            assert 'reset_token' in result
            assert 'message' in result
            assert 'Password reset link sent' in result['message']
    
    def test_reset_password_request_user_not_found(self, auth_service):
        """Test password reset request for non-existent user."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = None
            
            result = auth_service.reset_password_request('nonexistent@example.com')
            
            assert result['success'] is True
            assert 'message' in result
            assert 'If the email exists' in result['message']
    
    def test_reset_password_request_invalid_email(self, auth_service):
        """Test password reset request with invalid email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.reset_password_request('invalid-email')
    
    def test_reset_password_confirm_success(self, auth_service, valid_reset_token_payload):
        """Test successful password reset confirmation."""
        with patch.object(auth_service.user_service, 'update_user') as mock_update_user:
            mock_update_user.return_value = {'uid': 'test_uid_123'}
            
            # Create a valid reset token
            token = jwt.encode(valid_reset_token_payload, auth_service.jwt_secret, algorithm='HS256')
            
            result = auth_service.reset_password_confirm(token, 'NewPassword123')
            
            assert result['success'] is True
            assert 'message' in result
            assert 'Password reset successfully' in result['message']
            mock_update_user.assert_called_once_with('test_uid_123', password='NewPassword123')
    
    def test_reset_password_confirm_invalid_token(self, auth_service):
        """Test password reset confirmation with invalid token."""
        with pytest.raises(ValueError, match="Invalid reset token"):
            auth_service.reset_password_confirm("invalid-token", "NewPassword123")
    
    def test_reset_password_confirm_expired_token(self, auth_service):
        """Test password reset confirmation with expired token."""
        # Create an expired token
        expired_payload = {
            'uid': 'test_uid_123',
            'type': 'password_reset',
            'exp': datetime.utcnow() - timedelta(hours=1),  # Expired
            'iat': datetime.utcnow() - timedelta(hours=2)
        }
        token = jwt.encode(expired_payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Reset token has expired"):
            auth_service.reset_password_confirm(token, "NewPassword123")
    
    def test_reset_password_confirm_wrong_token_type(self, auth_service):
        """Test password reset confirmation with wrong token type."""
        wrong_type_payload = {
            'uid': 'test_uid_123',
            'type': 'session',  # Wrong type
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
        token = jwt.encode(wrong_type_payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Invalid reset token"):
            auth_service.reset_password_confirm(token, "NewPassword123")
    
    def test_reset_password_confirm_weak_password(self, auth_service, valid_reset_token_payload):
        """Test password reset confirmation with weak password."""
        token = jwt.encode(valid_reset_token_payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Password must be at least 8 characters long"):
            auth_service.reset_password_confirm(token, "weak")
    
    def test_reset_password_confirm_password_no_uppercase(self, auth_service, valid_reset_token_payload):
        """Test password reset confirmation with password missing uppercase."""
        token = jwt.encode(valid_reset_token_payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Password must contain at least one uppercase letter"):
            auth_service.reset_password_confirm(token, "password123")
    
    def test_reset_password_confirm_password_no_lowercase(self, auth_service, valid_reset_token_payload):
        """Test password reset confirmation with password missing lowercase."""
        token = jwt.encode(valid_reset_token_payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Password must contain at least one lowercase letter"):
            auth_service.reset_password_confirm(token, "PASSWORD123")
    
    def test_reset_password_confirm_password_no_digit(self, auth_service, valid_reset_token_payload):
        """Test password reset confirmation with password missing digit."""
        token = jwt.encode(valid_reset_token_payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Password must contain at least one digit"):
            auth_service.reset_password_confirm(token, "PasswordABC")
    
    def test_password_validation_strong_password(self, auth_service):
        """Test password validation with strong password."""
        strong_passwords = [
            "Password123",
            "MySecurePass1",
            "ComplexP@ss1",
            "StrongP@ssw0rd"
        ]
        
        for password in strong_passwords:
            # Should not raise any exception
            auth_service._validate_password(password)
    
    def test_password_validation_weak_passwords(self, auth_service):
        """Test password validation with weak passwords."""
        weak_passwords = [
            ("short", "Password must be at least 8 characters long"),
            ("nouppercase123", "Password must contain at least one uppercase letter"),
            ("NOLOWERCASE123", "Password must contain at least one lowercase letter"),
            ("NoDigits", "Password must contain at least one digit"),
            ("", "Password must be at least 8 characters long")
        ]
        
        for password, expected_error in weak_passwords:
            with pytest.raises(ValueError, match=expected_error):
                auth_service._validate_password(password)
    
    def test_generate_password_reset_token(self, auth_service):
        """Test password reset token generation."""
        token = auth_service._generate_password_reset_token("test_uid_123")
        
        assert token is not None
        
        # Decode and verify token
        payload = jwt.decode(token, auth_service.jwt_secret, algorithms=['HS256'])
        assert payload['uid'] == 'test_uid_123'
        assert payload['type'] == 'password_reset'
        assert 'exp' in payload
        assert 'iat' in payload
    
    def test_password_reset_token_expiry(self, auth_service):
        """Test password reset token expiry time."""
        token = auth_service._generate_password_reset_token("test_uid_123")
        
        # Decode token
        payload = jwt.decode(token, auth_service.jwt_secret, algorithms=['HS256'])
        
        # Check that expiry is set to 1 hour from now
        exp_time = datetime.fromtimestamp(payload['exp'])
        now = datetime.utcnow()
        time_diff = exp_time - now
        
        # Should be approximately 1 hour (allow 5 seconds tolerance)
        assert abs(time_diff.total_seconds() - 3600) < 5
    
    def test_password_reset_flow_integration(self, auth_service):
        """Test complete password reset flow."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            with patch.object(auth_service.user_service, 'update_user') as mock_update_user:
                # Step 1: Request password reset
                mock_get_user.return_value = {
                    'uid': 'test_uid_123',
                    'email': 'test@example.com'
                }
                
                reset_request = auth_service.reset_password_request('test@example.com')
                assert reset_request['success'] is True
                assert 'reset_token' in reset_request
                
                # Step 2: Confirm password reset
                token = reset_request['reset_token']
                mock_update_user.return_value = {'uid': 'test_uid_123'}
                
                reset_confirm = auth_service.reset_password_confirm(token, 'NewPassword123')
                assert reset_confirm['success'] is True
                assert 'Password reset successfully' in reset_confirm['message']
                
                # Verify that update_user was called with the correct parameters
                mock_update_user.assert_called_once_with('test_uid_123', password='NewPassword123')
    
    def test_password_reset_security_features(self, auth_service):
        """Test security features of password reset."""
        # Test that reset tokens are single-use (by design, they expire after 1 hour)
        token = auth_service._generate_password_reset_token("test_uid_123")
        
        # Verify token has short expiry (1 hour)
        payload = jwt.decode(token, auth_service.jwt_secret, algorithms=['HS256'])
        exp_time = datetime.fromtimestamp(payload['exp'])
        now = datetime.utcnow()
        
        # Should expire in 1 hour
        time_diff = exp_time - now
        assert time_diff.total_seconds() <= 3600  # 1 hour or less
    
    def test_password_reset_error_handling(self, auth_service):
        """Test error handling in password reset flow."""
        # Test with non-existent user
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = None
            
            result = auth_service.reset_password_request('nonexistent@example.com')
            # Should not reveal if user exists or not
            assert result['success'] is True
            assert 'If the email exists' in result['message']
    
    def test_password_validation_edge_cases(self, auth_service):
        """Test password validation edge cases."""
        # Test with special characters
        special_password = "P@ssw0rd!"
        auth_service._validate_password(special_password)  # Should not raise
        
        # Test with numbers only (should fail)
        with pytest.raises(ValueError, match="Password must contain at least one uppercase letter"):
            auth_service._validate_password("12345678")
        
        # Test with letters only (should fail)
        with pytest.raises(ValueError, match="Password must contain at least one digit"):
            auth_service._validate_password("Password")
        
        # Test with exactly 8 characters (should pass if meets other requirements)
        auth_service._validate_password("Pass1234")  # Should not raise


if __name__ == "__main__":
    pytest.main([__file__]) 