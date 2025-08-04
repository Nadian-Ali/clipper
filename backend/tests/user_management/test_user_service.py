"""
Unit tests for UserService class.

This module tests all user management functionality including:
- User creation and validation
- User retrieval and updates
- Error handling and edge cases
"""

import pytest
import unittest.mock as mock
from unittest.mock import Mock, patch, MagicMock
from firebase_admin.auth import UserRecord, UserNotFoundError, EmailAlreadyExistsError

from src.user_management.user_service import UserService


class TestUserService:
    """Test cases for UserService class."""
    
    @pytest.fixture
    def user_service(self):
        """Create a UserService instance for testing."""
        with patch('src.user_management.user_service.firebase_admin') as mock_firebase:
            mock_firebase._apps = {}
            service = UserService("test_credentials.json")
            return service
    
    @pytest.fixture
    def mock_user_record(self):
        """Create a mock UserRecord for testing."""
        user_record = Mock(spec=UserRecord)
        user_record.uid = "test_uid_123"
        user_record.email = "test@example.com"
        user_record.display_name = "Test User"
        user_record.email_verified = False
        user_record.phone_number = "+1234567890"
        user_record.disabled = False
        
        # Mock metadata
        user_record.user_metadata = Mock()
        user_record.user_metadata.creation_timestamp = 1640995200000  # 2022-01-01
        user_record.user_metadata.last_sign_in_timestamp = 1640995200000
        
        return user_record
    
    def test_initialization_success(self, user_service):
        """Test successful UserService initialization."""
        assert user_service is not None
        assert user_service.firebase_credentials_path == "test_credentials.json"
    
    def test_create_user_success(self, user_service, mock_user_record):
        """Test successful user creation."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.create_user.return_value = mock_user_record
            
            result = user_service.create_user(
                email="test@example.com",
                password="password123",
                display_name="Test User"
            )
            
            assert result['uid'] == "test_uid_123"
            assert result['email'] == "test@example.com"
            assert result['display_name'] == "Test User"
            assert result['status'] == "active"
            
            mock_auth.create_user.assert_called_once()
    
    def test_create_user_invalid_email(self, user_service):
        """Test user creation with invalid email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            user_service.create_user(
                email="invalid-email",
                password="password123"
            )
    
    def test_create_user_invalid_password(self, user_service):
        """Test user creation with invalid password."""
        with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
            user_service.create_user(
                email="test@example.com",
                password="123"
            )
    
    def test_create_user_email_exists(self, user_service):
        """Test user creation with existing email."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.create_user.side_effect = EmailAlreadyExistsError("Email already exists")
            
            with pytest.raises(EmailAlreadyExistsError):
                user_service.create_user(
                    email="existing@example.com",
                    password="password123"
                )
    
    def test_get_user_success(self, user_service, mock_user_record):
        """Test successful user retrieval by UID."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.get_user.return_value = mock_user_record
            
            result = user_service.get_user("test_uid_123")
            
            assert result is not None
            assert result['uid'] == "test_uid_123"
            assert result['email'] == "test@example.com"
            assert result['status'] == "active"
            
            mock_auth.get_user.assert_called_once_with("test_uid_123")
    
    def test_get_user_not_found(self, user_service):
        """Test user retrieval when user doesn't exist."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.get_user.side_effect = UserNotFoundError("User not found")
            
            result = user_service.get_user("nonexistent_uid")
            
            assert result is None
    
    def test_get_user_by_email_success(self, user_service, mock_user_record):
        """Test successful user retrieval by email."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.get_user_by_email.return_value = mock_user_record
            
            result = user_service.get_user_by_email("test@example.com")
            
            assert result is not None
            assert result['email'] == "test@example.com"
            assert result['uid'] == "test_uid_123"
            
            mock_auth.get_user_by_email.assert_called_once_with("test@example.com")
    
    def test_get_user_by_email_not_found(self, user_service):
        """Test user retrieval by email when user doesn't exist."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.get_user_by_email.side_effect = UserNotFoundError("User not found")
            
            result = user_service.get_user_by_email("nonexistent@example.com")
            
            assert result is None
    
    def test_update_user_success(self, user_service, mock_user_record):
        """Test successful user update."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.update_user.return_value = mock_user_record
            mock_auth.get_user.return_value = mock_user_record
            
            result = user_service.update_user(
                uid="test_uid_123",
                display_name="Updated Name",
                email_verified=True
            )
            
            assert result is not None
            mock_auth.update_user.assert_called_once_with(
                "test_uid_123",
                display_name="Updated Name",
                email_verified=True
            )
    
    def test_update_user_invalid_fields(self, user_service):
        """Test user update with invalid fields."""
        with pytest.raises(ValueError, match="No valid fields to update"):
            user_service.update_user(
                uid="test_uid_123",
                invalid_field="value"
            )
    
    def test_delete_user_success(self, user_service):
        """Test successful user deletion."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.delete_user.return_value = None
            
            result = user_service.delete_user("test_uid_123")
            
            assert result is True
            mock_auth.delete_user.assert_called_once_with("test_uid_123")
    
    def test_delete_user_not_found(self, user_service):
        """Test user deletion when user doesn't exist."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_auth.delete_user.side_effect = UserNotFoundError("User not found")
            
            result = user_service.delete_user("nonexistent_uid")
            
            assert result is False
    
    def test_list_users_success(self, user_service, mock_user_record):
        """Test successful user listing."""
        with patch('src.user_management.user_service.auth') as mock_auth:
            mock_page = Mock()
            mock_page.users = [mock_user_record]
            mock_auth.list_users.return_value = mock_page
            
            result = user_service.list_users(max_results=10)
            
            assert len(result) == 1
            assert result[0]['uid'] == "test_uid_123"
            assert result[0]['email'] == "test@example.com"
            
            mock_auth.list_users.assert_called_once_with(max_results=10)
    
    def test_get_user_count(self, user_service):
        """Test user count retrieval."""
        with patch.object(user_service, 'list_users') as mock_list_users:
            mock_list_users.return_value = [Mock(), Mock(), Mock()]  # 3 users
            
            count = user_service.get_user_count()
            
            assert count == 3
            mock_list_users.assert_called_once()
    
    def test_validate_email_valid(self, user_service):
        """Test email validation with valid email."""
        # Should not raise any exception
        user_service._validate_email("test@example.com")
    
    def test_validate_email_invalid(self, user_service):
        """Test email validation with invalid email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            user_service._validate_email("invalid-email")
    
    def test_validate_email_empty(self, user_service):
        """Test email validation with empty email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            user_service._validate_email("")
    
    def test_validate_password_valid(self, user_service):
        """Test password validation with valid password."""
        # Should not raise any exception
        user_service._validate_password("password123")
    
    def test_validate_password_too_short(self, user_service):
        """Test password validation with short password."""
        with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
            user_service._validate_password("123")
    
    def test_validate_password_empty(self, user_service):
        """Test password validation with empty password."""
        with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
            user_service._validate_password("")


if __name__ == "__main__":
    pytest.main([__file__]) 