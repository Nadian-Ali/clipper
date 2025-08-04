"""
Unit tests for AuthService class.

This module tests all authentication functionality including:
- User registration and validation
- Login and logout functionality
- Email verification
- Password reset functionality
- JWT token management
"""

import pytest
import jwt
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from firebase_admin.auth import UserNotFoundError, EmailAlreadyExistsError

from src.user_management.auth_service import AuthService, RegistrationData, LoginData


class TestAuthService:
    """Test cases for AuthService class."""
    
    @pytest.fixture
    def auth_service(self):
        """Create an AuthService instance for testing."""
        with patch('src.user_management.auth_service.firebase_admin') as mock_firebase:
            mock_firebase._apps = {}
            service = AuthService()
            return service
    
    @pytest.fixture
    def mock_user_service(self):
        """Create a mock UserService for testing."""
        return Mock()
    
    @pytest.fixture
    def valid_registration_data(self):
        """Create valid registration data for testing."""
        return RegistrationData(
            email="test@example.com",
            password="Password123",
            display_name="Test User",
            phone_number="+1234567890"
        )
    
    @pytest.fixture
    def valid_login_data(self):
        """Create valid login data for testing."""
        return LoginData(
            email="test@example.com",
            password="Password123"
        )
    
    def test_initialization_success(self, auth_service):
        """Test successful AuthService initialization."""
        assert auth_service is not None
        assert auth_service.jwt_secret is not None
        assert auth_service.jwt_expiry_hours == 24
    
    def test_register_user_success(self, auth_service, valid_registration_data):
        """Test successful user registration."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            with patch.object(auth_service.user_service, 'create_user') as mock_create_user:
                mock_get_user.return_value = None  # User doesn't exist
                mock_create_user.return_value = {
                    'uid': 'test_uid_123',
                    'email': 'test@example.com',
                    'display_name': 'Test User',
                    'email_verified': False,
                    'status': 'active'
                }
                
                result = auth_service.register_user(valid_registration_data)
                
                assert result['success'] is True
                assert result['user']['uid'] == 'test_uid_123'
                assert 'verification_token' in result
                assert 'message' in result
                
                mock_get_user.assert_called_once_with('test@example.com')
                mock_create_user.assert_called_once()
    
    def test_register_user_email_exists(self, auth_service, valid_registration_data):
        """Test user registration with existing email."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = {'uid': 'existing_uid', 'email': 'test@example.com'}
            
            with pytest.raises(EmailAlreadyExistsError):
                auth_service.register_user(valid_registration_data)
    
    def test_register_user_invalid_email(self, auth_service):
        """Test user registration with invalid email."""
        invalid_data = RegistrationData(
            email="invalid-email",
            password="Password123"
        )
        
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(invalid_data)
    
    def test_register_user_weak_password(self, auth_service):
        """Test user registration with weak password."""
        weak_password_data = RegistrationData(
            email="test@example.com",
            password="123"  # Too short
        )
        
        with pytest.raises(ValueError, match="Password must be at least 8 characters long"):
            auth_service.register_user(weak_password_data)
    
    def test_register_user_password_no_uppercase(self, auth_service):
        """Test user registration with password missing uppercase."""
        no_uppercase_data = RegistrationData(
            email="test@example.com",
            password="password123"  # No uppercase
        )
        
        with pytest.raises(ValueError, match="Password must contain at least one uppercase letter"):
            auth_service.register_user(no_uppercase_data)
    
    def test_register_user_password_no_lowercase(self, auth_service):
        """Test user registration with password missing lowercase."""
        no_lowercase_data = RegistrationData(
            email="test@example.com",
            password="PASSWORD123"  # No lowercase
        )
        
        with pytest.raises(ValueError, match="Password must contain at least one lowercase letter"):
            auth_service.register_user(no_lowercase_data)
    
    def test_register_user_password_no_digit(self, auth_service):
        """Test user registration with password missing digit."""
        no_digit_data = RegistrationData(
            email="test@example.com",
            password="PasswordABC"  # No digit
        )
        
        with pytest.raises(ValueError, match="Password must contain at least one digit"):
            auth_service.register_user(no_digit_data)
    
    def test_register_user_invalid_phone(self, auth_service):
        """Test user registration with invalid phone number."""
        invalid_phone_data = RegistrationData(
            email="test@example.com",
            password="Password123",
            phone_number="invalid-phone"
        )
        
        with pytest.raises(ValueError, match="Invalid phone number format"):
            auth_service.register_user(invalid_phone_data)
    
    def test_register_user_short_display_name(self, auth_service):
        """Test user registration with short display name."""
        short_name_data = RegistrationData(
            email="test@example.com",
            password="Password123",
            display_name="A"  # Too short
        )
        
        with pytest.raises(ValueError, match="Display name must be at least 2 characters long"):
            auth_service.register_user(short_name_data)
    
    def test_login_user_success(self, auth_service, valid_login_data):
        """Test successful user login."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            with patch.object(auth_service.user_service, 'update_user') as mock_update_user:
                mock_get_user.return_value = {
                    'uid': 'test_uid_123',
                    'email': 'test@example.com',
                    'status': 'active'
                }
                mock_update_user.return_value = mock_get_user.return_value
                
                result = auth_service.login_user(valid_login_data)
                
                assert result['success'] is True
                assert result['user']['uid'] == 'test_uid_123'
                assert 'token' in result
                assert 'expires_at' in result
                assert 'message' in result
                
                mock_get_user.assert_called_once_with('test@example.com')
    
    def test_login_user_not_found(self, auth_service, valid_login_data):
        """Test login with non-existent user."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = None
            
            with pytest.raises(UserNotFoundError):
                auth_service.login_user(valid_login_data)
    
    def test_login_user_disabled_account(self, auth_service, valid_login_data):
        """Test login with disabled account."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = {
                'uid': 'test_uid_123',
                'email': 'test@example.com',
                'status': 'disabled'
            }
            
            with pytest.raises(ValueError, match="User account is disabled"):
                auth_service.login_user(valid_login_data)
    
    def test_login_user_invalid_email(self, auth_service):
        """Test login with invalid email."""
        invalid_login_data = LoginData(
            email="invalid-email",
            password="Password123"
        )
        
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.login_user(invalid_login_data)
    
    def test_login_user_short_password(self, auth_service):
        """Test login with short password."""
        short_password_data = LoginData(
            email="test@example.com",
            password="123"
        )
        
        with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
            auth_service.login_user(short_password_data)
    
    def test_verify_email_success(self, auth_service):
        """Test successful email verification."""
        # Create a valid verification token
        payload = {
            'uid': 'test_uid_123',
            'type': 'email_verification',
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
        token = jwt.encode(payload, auth_service.jwt_secret, algorithm='HS256')
        
        with patch.object(auth_service.user_service, 'update_user') as mock_update_user:
            mock_update_user.return_value = {
                'uid': 'test_uid_123',
                'email': 'test@example.com',
                'email_verified': True
            }
            
            result = auth_service.verify_email(token)
            
            assert result['success'] is True
            assert result['user']['email_verified'] is True
            mock_update_user.assert_called_once_with('test_uid_123', email_verified=True)
    
    def test_verify_email_invalid_token(self, auth_service):
        """Test email verification with invalid token."""
        with pytest.raises(ValueError, match="Invalid verification token"):
            auth_service.verify_email("invalid-token")
    
    def test_verify_email_expired_token(self, auth_service):
        """Test email verification with expired token."""
        # Create an expired token
        payload = {
            'uid': 'test_uid_123',
            'type': 'email_verification',
            'exp': datetime.utcnow() - timedelta(hours=1),  # Expired
            'iat': datetime.utcnow() - timedelta(hours=2)
        }
        token = jwt.encode(payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Verification token has expired"):
            auth_service.verify_email(token)
    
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
    
    def test_reset_password_request_user_not_found(self, auth_service):
        """Test password reset request for non-existent user."""
        with patch.object(auth_service.user_service, 'get_user_by_email') as mock_get_user:
            mock_get_user.return_value = None
            
            result = auth_service.reset_password_request('nonexistent@example.com')
            
            assert result['success'] is True
            assert 'message' in result
    
    def test_reset_password_confirm_success(self, auth_service):
        """Test successful password reset confirmation."""
        # Create a valid reset token
        payload = {
            'uid': 'test_uid_123',
            'type': 'password_reset',
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
        token = jwt.encode(payload, auth_service.jwt_secret, algorithm='HS256')
        
        with patch.object(auth_service.user_service, 'update_user') as mock_update_user:
            mock_update_user.return_value = {'uid': 'test_uid_123'}
            
            result = auth_service.reset_password_confirm(token, 'NewPassword123')
            
            assert result['success'] is True
            assert 'message' in result
            mock_update_user.assert_called_once_with('test_uid_123', password='NewPassword123')
    
    def test_reset_password_confirm_invalid_token(self, auth_service):
        """Test password reset confirmation with invalid token."""
        with pytest.raises(ValueError, match="Invalid reset token"):
            auth_service.reset_password_confirm("invalid-token", "NewPassword123")
    
    def test_reset_password_confirm_weak_password(self, auth_service):
        """Test password reset confirmation with weak password."""
        # Create a valid reset token
        payload = {
            'uid': 'test_uid_123',
            'type': 'password_reset',
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
        token = jwt.encode(payload, auth_service.jwt_secret, algorithm='HS256')
        
        with pytest.raises(ValueError, match="Password must be at least 8 characters long"):
            auth_service.reset_password_confirm(token, "weak")
    
    def test_logout_user_success(self, auth_service):
        """Test successful user logout."""
        result = auth_service.logout_user("some-token")
        
        assert result['success'] is True
        assert 'message' in result
    
    def test_verify_token_valid(self, auth_service):
        """Test valid token verification."""
        # Create a valid session token
        payload = {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'type': 'session',
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
        token = jwt.encode(payload, auth_service.jwt_secret, algorithm='HS256')
        
        result = auth_service.verify_token(token)
        
        assert result is not None
        assert result['uid'] == 'test_uid_123'
        assert result['email'] == 'test@example.com'
    
    def test_verify_token_invalid(self, auth_service):
        """Test invalid token verification."""
        result = auth_service.verify_token("invalid-token")
        
        assert result is None
    
    def test_verify_token_expired(self, auth_service):
        """Test expired token verification."""
        # Create an expired token
        payload = {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'type': 'session',
            'exp': datetime.utcnow() - timedelta(hours=1),  # Expired
            'iat': datetime.utcnow() - timedelta(hours=2)
        }
        token = jwt.encode(payload, auth_service.jwt_secret, algorithm='HS256')
        
        result = auth_service.verify_token(token)
        
        assert result is None
    
    def test_validate_email_valid(self, auth_service):
        """Test email validation with valid email."""
        # Should not raise any exception
        auth_service._validate_email("test@example.com")
        auth_service._validate_email("user.name@domain.co.uk")
    
    def test_validate_email_invalid(self, auth_service):
        """Test email validation with invalid email."""
        invalid_emails = [
            "invalid-email",
            "test@",
            "@domain.com",
            "test@domain",
            ""
        ]
        
        for email in invalid_emails:
            with pytest.raises(ValueError, match="Invalid email format"):
                auth_service._validate_email(email)
    
    def test_validate_password_valid(self, auth_service):
        """Test password validation with valid password."""
        # Should not raise any exception
        auth_service._validate_password("Password123")
        auth_service._validate_password("MySecurePass1")
    
    def test_validate_password_invalid(self, auth_service):
        """Test password validation with invalid password."""
        invalid_passwords = [
            "short",  # Too short
            "nouppercase123",  # No uppercase
            "NOLOWERCASE123",  # No lowercase
            "NoDigits",  # No digits
            ""  # Empty
        ]
        
        for password in invalid_passwords:
            with pytest.raises(ValueError):
                auth_service._validate_password(password)
    
    def test_validate_phone_number_valid(self, auth_service):
        """Test phone number validation with valid numbers."""
        valid_numbers = [
            "+1234567890",
            "1234567890",
            "+44123456789"
        ]
        
        for number in valid_numbers:
            assert auth_service._validate_phone_number(number) is True
    
    def test_validate_phone_number_invalid(self, auth_service):
        """Test phone number validation with invalid numbers."""
        invalid_numbers = [
            "invalid",
            "123",
            "+123",
            "abc123def"
        ]
        
        for number in invalid_numbers:
            assert auth_service._validate_phone_number(number) is False


if __name__ == "__main__":
    pytest.main([__file__]) 