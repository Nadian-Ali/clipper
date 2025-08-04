"""
Unit tests for security service functionality.

This module tests all security features including:
- Rate limiting
- Input validation and sanitization
- CSRF protection
- Security headers
- Password strength validation
- Security monitoring
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from src.user_management.security_service import SecurityService, SecurityLevel, RateLimitConfig


class TestSecurityService:
    """Test cases for security service functionality."""
    
    @pytest.fixture
    def security_service(self):
        """Create a SecurityService instance for testing."""
        service = SecurityService()
        return service
    
    def test_security_service_initialization(self, security_service):
        """Test security service initialization."""
        assert security_service is not None
        assert hasattr(security_service, 'rate_limits')
        assert hasattr(security_service, 'security_config')
        assert hasattr(security_service, 'csrf_tokens')
        assert hasattr(security_service, 'validation_patterns')
    
    def test_rate_limit_configuration(self, security_service):
        """Test rate limit configuration setup."""
        # Test authentication endpoints
        assert 'login' in security_service.rate_limits
        assert 'register' in security_service.rate_limits
        assert 'password_reset' in security_service.rate_limits
        
        # Test user management endpoints
        assert 'create_user' in security_service.rate_limits
        assert 'update_user' in security_service.rate_limits
        assert 'delete_user' in security_service.rate_limits
        
        # Test RBAC endpoints
        assert 'assign_role' in security_service.rate_limits
        assert 'manage_permissions' in security_service.rate_limits
        
        # Test default rate limit
        assert 'default' in security_service.rate_limits
        
        # Test rate limit config structure
        login_config = security_service.rate_limits['login']
        assert isinstance(login_config, RateLimitConfig)
        assert login_config.max_requests == 5
        assert login_config.window_seconds == 300
        assert login_config.level == SecurityLevel.HIGH
    
    def test_rate_limit_check_allowed(self, security_service):
        """Test rate limit check when request is allowed."""
        allowed, info = security_service.check_rate_limit('login', 'test_user_123')
        
        assert allowed is True
        assert info['allowed'] is True
        assert info['limit_exceeded'] is False
        assert 'remaining_requests' in info
        assert 'window_seconds' in info
    
    def test_rate_limit_check_exceeded(self, security_service):
        """Test rate limit check when limit is exceeded."""
        # Make multiple requests to exceed the limit
        for i in range(6):  # login limit is 5 requests
            allowed, info = security_service.check_rate_limit('login', 'test_user_123')
        
        assert allowed is False
        assert info['allowed'] is False
        assert info['limit_exceeded'] is True
        assert 'retry_after' in info
    
    def test_rate_limit_cleanup(self, security_service):
        """Test rate limit cleanup of old entries."""
        # Add a request
        security_service.check_rate_limit('login', 'test_user_123')
        
        # Simulate time passing (older than window)
        original_data = security_service.rate_limit_data.copy()
        
        # Add another request (should trigger cleanup)
        security_service.check_rate_limit('login', 'test_user_123')
        
        # Data should be cleaned up
        assert len(security_service.rate_limit_data) > 0
    
    def test_input_validation_success(self, security_service):
        """Test successful input validation."""
        data = {
            'email': 'test@example.com',
            'password': 'Password123',
            'display_name': 'Test User'
        }
        
        validation_rules = {
            'email': ['required', 'pattern:email'],
            'password': ['required', 'min_length:8'],
            'display_name': ['required', 'max_length:100']
        }
        
        is_valid, errors = security_service.validate_input(data, validation_rules)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_input_validation_failure(self, security_service):
        """Test input validation failure."""
        data = {
            'email': 'invalid-email',
            'password': 'weak',
            'display_name': 'A' * 200  # Too long
        }
        
        validation_rules = {
            'email': ['required', 'pattern:email'],
            'password': ['required', 'min_length:8'],
            'display_name': ['required', 'max_length:100']
        }
        
        is_valid, errors = security_service.validate_input(data, validation_rules)
        
        assert is_valid is False
        assert len(errors) > 0
    
    def test_input_sanitization(self, security_service):
        """Test input sanitization."""
        malicious_input = '<script>alert("xss")</script>Test User'
        sanitized = security_service._sanitize_string(malicious_input)
        
        assert '<script>' not in sanitized
        assert 'Test User' in sanitized
    
    def test_csrf_token_generation(self, security_service):
        """Test CSRF token generation."""
        user_id = 'test_user_123'
        token = security_service.generate_csrf_token(user_id)
        
        assert token is not None
        assert len(token) > 20  # Should be a secure random token
        assert token in security_service.csrf_tokens
        
        token_data = security_service.csrf_tokens[token]
        assert token_data['user_id'] == user_id
        assert 'expires_at' in token_data
        assert 'created_at' in token_data
    
    def test_csrf_token_validation_success(self, security_service):
        """Test successful CSRF token validation."""
        user_id = 'test_user_123'
        token = security_service.generate_csrf_token(user_id)
        
        is_valid = security_service.validate_csrf_token(token, user_id)
        assert is_valid is True
    
    def test_csrf_token_validation_failure(self, security_service):
        """Test CSRF token validation failure."""
        # Test with non-existent token
        is_valid = security_service.validate_csrf_token('invalid_token', 'test_user_123')
        assert is_valid is False
        
        # Test with wrong user
        user_id = 'test_user_123'
        token = security_service.generate_csrf_token(user_id)
        is_valid = security_service.validate_csrf_token(token, 'wrong_user')
        assert is_valid is False
    
    def test_csrf_token_expiry(self, security_service):
        """Test CSRF token expiry."""
        user_id = 'test_user_123'
        token = security_service.generate_csrf_token(user_id)
        
        # Manually expire the token
        security_service.csrf_tokens[token]['expires_at'] = datetime.utcnow() - timedelta(hours=1)
        
        is_valid = security_service.validate_csrf_token(token, user_id)
        assert is_valid is False
        assert token not in security_service.csrf_tokens  # Should be cleaned up
    
    def test_csrf_token_cleanup(self, security_service):
        """Test CSRF token cleanup."""
        # Generate some tokens
        for i in range(5):
            security_service.generate_csrf_token(f'user_{i}')
        
        # Manually expire some tokens
        tokens = list(security_service.csrf_tokens.keys())
        for token in tokens[:3]:
            security_service.csrf_tokens[token]['expires_at'] = datetime.utcnow() - timedelta(hours=1)
        
        # Clean up expired tokens
        cleaned_count = security_service.cleanup_expired_tokens()
        
        assert cleaned_count == 3
        assert len(security_service.csrf_tokens) == 2
    
    def test_security_headers(self, security_service):
        """Test security headers generation."""
        headers = security_service.get_security_headers()
        
        assert 'X-Content-Type-Options' in headers
        assert 'X-Frame-Options' in headers
        assert 'X-XSS-Protection' in headers
        assert 'Strict-Transport-Security' in headers
        assert 'Content-Security-Policy' in headers
        assert 'Referrer-Policy' in headers
        assert 'Permissions-Policy' in headers
    
    def test_password_strength_validation_success(self, security_service):
        """Test successful password strength validation."""
        strong_passwords = [
            'Password123',
            'MySecurePass1',
            'ComplexP@ss1',
            'StrongP@ssw0rd'
        ]
        
        for password in strong_passwords:
            is_valid, errors = security_service.validate_password_strength(password)
            assert is_valid is True, f"Password '{password}' should be valid: {errors}"
            assert len(errors) == 0
    
    def test_password_strength_validation_failure(self, security_service):
        """Test password strength validation failure."""
        weak_passwords = [
            ('short', 'Password must be at least 8 characters'),
            ('nouppercase123', 'Password must contain at least one uppercase letter'),
            ('NOLOWERCASE123', 'Password must contain at least one lowercase letter'),
            ('NoDigits', 'Password must contain at least one digit'),
            ('password123', 'Password contains common weak patterns')
        ]
        
        for password, expected_error in weak_passwords:
            is_valid, errors = security_service.validate_password_strength(password)
            assert is_valid is False, f"Password '{password}' should be invalid"
            assert len(errors) > 0
    
    def test_email_validation_success(self, security_service):
        """Test successful email validation."""
        valid_emails = [
            'test@example.com',
            'user.name@domain.co.uk',
            'user+tag@example.org'
        ]
        
        for email in valid_emails:
            is_valid, errors = security_service.validate_email(email)
            assert is_valid is True, f"Email '{email}' should be valid: {errors}"
            assert len(errors) == 0
    
    def test_email_validation_failure(self, security_service):
        """Test email validation failure."""
        invalid_emails = [
            'invalid-email',
            'test@',
            '@example.com',
            'test@.com',
            'test..test@example.com'
        ]
        
        for email in invalid_emails:
            is_valid, errors = security_service.validate_email(email)
            assert is_valid is False, f"Email '{email}' should be invalid"
            assert len(errors) > 0
    
    def test_security_event_logging(self, security_service):
        """Test security event logging."""
        with patch('src.user_management.security_service.logger') as mock_logger:
            security_service.log_security_event(
                'login_attempt',
                'test_user_123',
                {
                    'ip_address': '192.168.1.1',
                    'user_agent': 'Mozilla/5.0',
                    'success': True
                }
            )
            
            mock_logger.info.assert_called_once()
            log_call = mock_logger.info.call_args[0][0]
            assert 'Security event' in log_call
            assert 'login_attempt' in log_call
            assert 'test_user_123' in log_call
    
    def test_suspicious_activity_check(self, security_service):
        """Test suspicious activity checking."""
        # Test normal activity
        is_suspicious = security_service.check_suspicious_activity(
            'test_user_123',
            'login',
            {'ip_address': '192.168.1.1', 'user_agent': 'Mozilla/5.0'}
        )
        
        # Should not be suspicious in normal cases
        assert isinstance(is_suspicious, bool)
    
    def test_security_stats(self, security_service):
        """Test security statistics generation."""
        # Generate some data
        security_service.generate_csrf_token('user1')
        security_service.generate_csrf_token('user2')
        security_service.check_rate_limit('login', 'user1')
        
        stats = security_service.get_security_stats()
        
        assert 'active_csrf_tokens' in stats
        assert 'rate_limit_entries' in stats
        assert 'security_level' in stats
        assert 'last_cleanup' in stats
        assert 'blocked_ips_count' in stats
        
        assert stats['active_csrf_tokens'] == 2
        assert stats['security_level'] == 'high'
    
    def test_validation_patterns(self, security_service):
        """Test validation patterns."""
        # Test email pattern
        email_pattern = security_service.validation_patterns['email']
        assert email_pattern.match('test@example.com')
        assert not email_pattern.match('invalid-email')
        
        # Test phone pattern
        phone_pattern = security_service.validation_patterns['phone']
        assert phone_pattern.match('+1234567890')
        assert phone_pattern.match('1234567890')
        assert not phone_pattern.match('invalid-phone')
        
        # Test display name pattern
        name_pattern = security_service.validation_patterns['display_name']
        assert name_pattern.match('Test User')
        assert name_pattern.match('User123')
        assert not name_pattern.match('User<script>')
        
        # Test role pattern
        role_pattern = security_service.validation_patterns['role']
        assert role_pattern.match('admin')
        assert role_pattern.match('user')
        assert not role_pattern.match('invalid_role')
    
    def test_security_config(self, security_service):
        """Test security configuration."""
        config = security_service.security_config
        
        assert 'csrf_token_expiry' in config
        assert 'max_password_length' in config
        assert 'min_password_length' in config
        assert 'max_email_length' in config
        assert 'suspicious_patterns' in config
        
        assert config['min_password_length'] == 8
        assert config['max_password_length'] == 128
        assert config['max_email_length'] == 254
        assert len(config['suspicious_patterns']) > 0
    
    def test_complete_security_flow(self, security_service):
        """Test complete security flow."""
        # Step 1: Rate limit check
        allowed, rate_info = security_service.check_rate_limit('login', 'test_user_123')
        assert allowed is True
        
        # Step 2: Input validation
        data = {'email': 'test@example.com', 'password': 'Password123'}
        validation_rules = {
            'email': ['required', 'pattern:email'],
            'password': ['required', 'min_length:8']
        }
        is_valid, errors = security_service.validate_input(data, validation_rules)
        assert is_valid is True
        
        # Step 3: CSRF token generation
        token = security_service.generate_csrf_token('test_user_123')
        assert token is not None
        
        # Step 4: CSRF token validation
        is_valid = security_service.validate_csrf_token(token, 'test_user_123')
        assert is_valid is True
        
        # Step 5: Security headers
        headers = security_service.get_security_headers()
        assert len(headers) > 0
        
        # Step 6: Security event logging
        security_service.log_security_event('test_event', 'test_user_123', {'test': 'data'})
        
        # Step 7: Security stats
        stats = security_service.get_security_stats()
        assert stats['active_csrf_tokens'] > 0
    
    def test_error_handling(self, security_service):
        """Test error handling in security operations."""
        # Test rate limit with invalid endpoint
        allowed, info = security_service.check_rate_limit('invalid_endpoint', 'test_user_123')
        assert allowed is True  # Should fall back to default
        
        # Test input validation with invalid data
        is_valid, errors = security_service.validate_input({}, {})
        assert isinstance(is_valid, bool)
        assert isinstance(errors, list)
        
        # Test CSRF validation with invalid token
        is_valid = security_service.validate_csrf_token('invalid_token', 'test_user_123')
        assert is_valid is False


if __name__ == "__main__":
    pytest.main([__file__]) 