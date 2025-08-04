"""
Security Service - Enterprise-level security features

This module provides comprehensive security features including:
- Rate limiting implementation
- Input validation and sanitization
- CSRF protection
- Security headers
- Request validation
- Security monitoring
"""

import hashlib
import secrets
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import re
import html
from dataclasses import dataclass
from enum import Enum

from src.logging import get_logger

# Get centralized logger
logger = get_logger(__name__)


class SecurityLevel(Enum):
    """Security levels for different operations."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting."""
    max_requests: int
    window_seconds: int
    level: SecurityLevel


class SecurityService:
    """
    Comprehensive security service for user management system.
    
    This service provides enterprise-level security features including
    rate limiting, input validation, CSRF protection, and security monitoring.
    """
    
    def __init__(self):
        """Initialize the security service."""
        self._setup_rate_limits()
        self._setup_security_config()
        self._initialize_csrf_tokens()
        self._setup_input_validation()
    
    def _setup_rate_limits(self) -> None:
        """Setup rate limiting configurations."""
        self.rate_limits = {
            # Authentication endpoints
            'login': RateLimitConfig(max_requests=5, window_seconds=300, level=SecurityLevel.HIGH),
            'register': RateLimitConfig(max_requests=3, window_seconds=600, level=SecurityLevel.HIGH),
            'password_reset': RateLimitConfig(max_requests=3, window_seconds=3600, level=SecurityLevel.HIGH),
            
            # User management endpoints
            'create_user': RateLimitConfig(max_requests=10, window_seconds=3600, level=SecurityLevel.MEDIUM),
            'update_user': RateLimitConfig(max_requests=20, window_seconds=3600, level=SecurityLevel.MEDIUM),
            'delete_user': RateLimitConfig(max_requests=5, window_seconds=3600, level=SecurityLevel.CRITICAL),
            
            # Profile management
            'get_profile': RateLimitConfig(max_requests=50, window_seconds=300, level=SecurityLevel.LOW),
            'update_profile': RateLimitConfig(max_requests=20, window_seconds=300, level=SecurityLevel.MEDIUM),
            
            # RBAC endpoints
            'assign_role': RateLimitConfig(max_requests=10, window_seconds=3600, level=SecurityLevel.CRITICAL),
            'manage_permissions': RateLimitConfig(max_requests=10, window_seconds=3600, level=SecurityLevel.CRITICAL),
            
            # Default rate limit
            'default': RateLimitConfig(max_requests=100, window_seconds=300, level=SecurityLevel.LOW)
        }
        
        # Store rate limit data
        self.rate_limit_data = defaultdict(list)
    
    def _setup_security_config(self) -> None:
        """Setup security configuration."""
        self.security_config = {
            'csrf_token_expiry': 3600,  # 1 hour
            'max_password_length': 128,
            'min_password_length': 8,
            'max_email_length': 254,
            'max_display_name_length': 100,
            'max_phone_length': 20,
            'allowed_email_domains': [],  # Empty means all domains allowed
            'blocked_ips': set(),
            'suspicious_patterns': [
                r'<script.*?>.*?</script>',  # Script tags
                r'javascript:',  # JavaScript protocol
                r'on\w+\s*=',  # Event handlers
                r'data:text/html',  # Data URLs
                r'vbscript:',  # VBScript
                r'expression\s*\(',  # CSS expressions
            ]
        }
    
    def _initialize_csrf_tokens(self) -> None:
        """Initialize CSRF token storage."""
        self.csrf_tokens = {}
    
    def _setup_input_validation(self) -> None:
        """Setup input validation patterns."""
        self.validation_patterns = {
            'email': re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'),
            'phone': re.compile(r'^\+?[1-9]\d{1,14}$'),
            'display_name': re.compile(r'^[a-zA-Z0-9\s\-_\.]{1,100}$'),
            'password': re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{8,}$'),
            'uid': re.compile(r'^[a-zA-Z0-9]{20,}$'),
            'role': re.compile(r'^(admin|moderator|user|guest)$'),
            'permission': re.compile(r'^[a-z_]+$')
        }
    
    def check_rate_limit(self, endpoint: str, identifier: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Check if request is within rate limits.
        
        Args:
            endpoint (str): API endpoint being accessed
            identifier (str): User identifier (IP, UID, etc.)
            
        Returns:
            Tuple[bool, Dict[str, Any]]: (allowed, rate_limit_info)
        """
        try:
            # Get rate limit config
            config = self.rate_limits.get(endpoint, self.rate_limits['default'])
            current_time = time.time()
            
            # Clean old entries
            key = f"{endpoint}:{identifier}"
            self.rate_limit_data[key] = [
                timestamp for timestamp in self.rate_limit_data[key]
                if current_time - timestamp < config.window_seconds
            ]
            
            # Check if limit exceeded
            if len(self.rate_limit_data[key]) >= config.max_requests:
                logger.warning(f"Rate limit exceeded for {endpoint} by {identifier}")
                return False, {
                    'allowed': False,
                    'limit_exceeded': True,
                    'max_requests': config.max_requests,
                    'window_seconds': config.window_seconds,
                    'retry_after': config.window_seconds - (current_time - self.rate_limit_data[key][0])
                }
            
            # Add current request
            self.rate_limit_data[key].append(current_time)
            
            return True, {
                'allowed': True,
                'limit_exceeded': False,
                'remaining_requests': config.max_requests - len(self.rate_limit_data[key]),
                'window_seconds': config.window_seconds
            }
            
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            return True, {'allowed': True, 'error': str(e)}
    
    def validate_input(self, data: Dict[str, Any], validation_rules: Dict[str, List[str]]) -> Tuple[bool, List[str]]:
        """
        Validate and sanitize input data.
        
        Args:
            data (Dict[str, Any]): Input data to validate
            validation_rules (Dict[str, List[str]]): Validation rules for each field
            
        Returns:
            Tuple[bool, List[str]]: (is_valid, error_messages)
        """
        errors = []
        sanitized_data = {}
        
        try:
            for field, rules in validation_rules.items():
                if field not in data:
                    if 'required' in rules:
                        errors.append(f"{field} is required")
                    continue
                
                value = data[field]
                
                # Type validation
                if 'type' in rules:
                    expected_type = rules['type']
                    if not isinstance(value, eval(expected_type)):
                        errors.append(f"{field} must be {expected_type}")
                        continue
                
                # String validation
                if isinstance(value, str):
                    # Length validation
                    if 'min_length' in rules and len(value) < rules['min_length']:
                        errors.append(f"{field} must be at least {rules['min_length']} characters")
                    
                    if 'max_length' in rules and len(value) > rules['max_length']:
                        errors.append(f"{field} must be no more than {rules['max_length']} characters")
                    
                    # Pattern validation
                    if 'pattern' in rules:
                        pattern = self.validation_patterns.get(rules['pattern'])
                        if pattern and not pattern.match(value):
                            errors.append(f"{field} format is invalid")
                    
                    # Sanitize string
                    sanitized_value = self._sanitize_string(value)
                    if sanitized_value != value:
                        logger.warning(f"Input sanitized for field {field}")
                    
                    sanitized_data[field] = sanitized_value
                else:
                    sanitized_data[field] = value
                
                # Custom validation
                if 'custom' in rules:
                    custom_validator = rules['custom']
                    if not custom_validator(value):
                        errors.append(f"{field} validation failed")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            logger.error(f"Input validation failed: {e}")
            return False, [f"Validation error: {str(e)}"]
    
    def _sanitize_string(self, value: str) -> str:
        """Sanitize string input."""
        # HTML escape
        sanitized = html.escape(value)
        
        # Remove suspicious patterns
        for pattern in self.security_config['suspicious_patterns']:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
        
        return sanitized.strip()
    
    def generate_csrf_token(self, user_id: str) -> str:
        """
        Generate a CSRF token for a user.
        
        Args:
            user_id (str): User identifier
            
        Returns:
            str: CSRF token
        """
        try:
            token = secrets.token_urlsafe(32)
            expiry = datetime.utcnow() + timedelta(seconds=self.security_config['csrf_token_expiry'])
            
            self.csrf_tokens[token] = {
                'user_id': user_id,
                'expires_at': expiry,
                'created_at': datetime.utcnow()
            }
            
            logger.info(f"CSRF token generated for user {user_id}")
            return token
            
        except Exception as e:
            logger.error(f"Failed to generate CSRF token: {e}")
            raise RuntimeError(f"CSRF token generation failed: {e}")
    
    def validate_csrf_token(self, token: str, user_id: str) -> bool:
        """
        Validate a CSRF token.
        
        Args:
            token (str): CSRF token to validate
            user_id (str): User identifier
            
        Returns:
            bool: True if token is valid
        """
        try:
            if token not in self.csrf_tokens:
                return False
            
            token_data = self.csrf_tokens[token]
            
            # Check if token is expired
            if datetime.utcnow() > token_data['expires_at']:
                del self.csrf_tokens[token]
                return False
            
            # Check if token belongs to user
            if token_data['user_id'] != user_id:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"CSRF token validation failed: {e}")
            return False
    
    def cleanup_expired_tokens(self) -> int:
        """
        Clean up expired CSRF tokens.
        
        Returns:
            int: Number of tokens cleaned up
        """
        try:
            current_time = datetime.utcnow()
            expired_tokens = [
                token for token, data in self.csrf_tokens.items()
                if current_time > data['expires_at']
            ]
            
            for token in expired_tokens:
                del self.csrf_tokens[token]
            
            if expired_tokens:
                logger.info(f"Cleaned up {len(expired_tokens)} expired CSRF tokens")
            
            return len(expired_tokens)
            
        except Exception as e:
            logger.error(f"CSRF token cleanup failed: {e}")
            return 0
    
    def get_security_headers(self) -> Dict[str, str]:
        """
        Get security headers for HTTP responses.
        
        Returns:
            Dict[str, str]: Security headers
        """
        return {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
            'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'",
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
            'Cache-Control': 'no-store, no-cache, must-revalidate, proxy-revalidate',
            'Pragma': 'no-cache',
            'Expires': '0'
        }
    
    def validate_password_strength(self, password: str) -> Tuple[bool, List[str]]:
        """
        Validate password strength.
        
        Args:
            password (str): Password to validate
            
        Returns:
            Tuple[bool, List[str]]: (is_valid, error_messages)
        """
        errors = []
        
        try:
            # Length validation
            if len(password) < self.security_config['min_password_length']:
                errors.append(f"Password must be at least {self.security_config['min_password_length']} characters")
            
            if len(password) > self.security_config['max_password_length']:
                errors.append(f"Password must be no more than {self.security_config['max_password_length']} characters")
            
            # Character requirements
            if not re.search(r'[a-z]', password):
                errors.append("Password must contain at least one lowercase letter")
            
            if not re.search(r'[A-Z]', password):
                errors.append("Password must contain at least one uppercase letter")
            
            if not re.search(r'\d', password):
                errors.append("Password must contain at least one digit")
            
            # Check for common weak patterns
            weak_patterns = [
                r'123456',
                r'password',
                r'qwerty',
                r'admin',
                r'user',
                r'123456789',
                r'12345678',
                r'1234567'
            ]
            
            for pattern in weak_patterns:
                if pattern.lower() in password.lower():
                    errors.append("Password contains common weak patterns")
                    break
            
            return len(errors) == 0, errors
            
        except Exception as e:
            logger.error(f"Password strength validation failed: {e}")
            return False, [f"Password validation error: {str(e)}"]
    
    def validate_email(self, email: str) -> Tuple[bool, List[str]]:
        """
        Validate email address.
        
        Args:
            email (str): Email to validate
            
        Returns:
            Tuple[bool, List[str]]: (is_valid, error_messages)
        """
        errors = []
        
        try:
            # Basic format validation
            if not self.validation_patterns['email'].match(email):
                errors.append("Invalid email format")
                return False, errors
            
            # Length validation
            if len(email) > self.security_config['max_email_length']:
                errors.append(f"Email must be no more than {self.security_config['max_email_length']} characters")
            
            # Domain validation (if configured)
            if self.security_config['allowed_email_domains']:
                domain = email.split('@')[1].lower()
                if domain not in self.security_config['allowed_email_domains']:
                    errors.append("Email domain not allowed")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            logger.error(f"Email validation failed: {e}")
            return False, [f"Email validation error: {str(e)}"]
    
    def validate_phone(self, phone: str) -> Tuple[bool, List[str]]:
        """
        Validate phone number.
        
        Args:
            phone (str): Phone number to validate
            
        Returns:
            Tuple[bool, List[str]]: (is_valid, error_messages)
        """
        errors = []
        
        try:
            # Basic format validation
            if not self.validation_patterns['phone'].match(phone):
                errors.append("Invalid phone number format")
                return False, errors
            
            # Length validation
            if len(phone) > self.security_config['max_phone_length']:
                errors.append(f"Phone number must be no more than {self.security_config['max_phone_length']} characters")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            logger.error(f"Phone validation failed: {e}")
            return False, [f"Phone validation error: {str(e)}"]
    
    def log_security_event(self, event_type: str, user_id: Optional[str], details: Dict[str, Any]) -> None:
        """
        Log security events for monitoring.
        
        Args:
            event_type (str): Type of security event
            user_id (Optional[str]): User identifier
            details (Dict[str, Any]): Event details
        """
        try:
            log_entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'event_type': event_type,
                'user_id': user_id,
                'details': details,
                'ip_address': details.get('ip_address', 'unknown'),
                'user_agent': details.get('user_agent', 'unknown')
            }
            
            logger.info(f"Security event: {event_type} - User: {user_id} - Details: {details}")
            
            # In a production system, this would be stored in a security log
            # or sent to a security monitoring service
            
        except Exception as e:
            logger.error(f"Failed to log security event: {e}")
    
    def check_suspicious_activity(self, user_id: str, activity_type: str, details: Dict[str, Any]) -> bool:
        """
        Check for suspicious activity patterns.
        
        Args:
            user_id (str): User identifier
            activity_type (str): Type of activity
            details (Dict[str, Any]): Activity details
            
        Returns:
            bool: True if activity is suspicious
        """
        try:
            # This is a simplified implementation
            # In production, this would use machine learning or rule-based systems
            
            suspicious_indicators = []
            
            # Check for rapid successive actions
            if activity_type in ['login', 'password_reset', 'register']:
                # Would check against historical data
                pass
            
            # Check for unusual IP patterns
            if 'ip_address' in details:
                # Would check against user's usual IP addresses
                pass
            
            # Check for unusual time patterns
            current_hour = datetime.utcnow().hour
            if current_hour < 6 or current_hour > 22:
                suspicious_indicators.append("Unusual activity time")
            
            # Log suspicious activity
            if suspicious_indicators:
                self.log_security_event('suspicious_activity', user_id, {
                    'activity_type': activity_type,
                    'indicators': suspicious_indicators,
                    **details
                })
            
            return len(suspicious_indicators) > 0
            
        except Exception as e:
            logger.error(f"Suspicious activity check failed: {e}")
            return False
    
    def get_security_stats(self) -> Dict[str, Any]:
        """
        Get security statistics.
        
        Returns:
            Dict[str, Any]: Security statistics
        """
        try:
            return {
                'active_csrf_tokens': len(self.csrf_tokens),
                'rate_limit_entries': len(self.rate_limit_data),
                'security_level': 'high',
                'last_cleanup': datetime.utcnow().isoformat(),
                'blocked_ips_count': len(self.security_config['blocked_ips'])
            }
        except Exception as e:
            logger.error(f"Failed to get security stats: {e}")
            return {}


    def sanitize_input(self, data: Any) -> Any:
        """
        Sanitize input data to prevent XSS and injection attacks.
        
        Args:
            data: Input data to sanitize
            
        Returns:
            Sanitized data
        """
        if isinstance(data, str):
            return self._sanitize_string(data)
        elif isinstance(data, dict):
            return {k: self.sanitize_input(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.sanitize_input(item) for item in data]
        else:
            return data


if __name__ == "__main__":
    # Basic test
    security = SecurityService()
    print("Security Service initialized successfully")
    print(f"Rate limits configured: {len(security.rate_limits)}")
    print(f"Security patterns: {len(security.security_config['suspicious_patterns'])}")
    print(f"Validation patterns: {len(security.validation_patterns)}") 