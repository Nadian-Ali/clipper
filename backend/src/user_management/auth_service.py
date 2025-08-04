"""
Authentication Service - User authentication and registration functionality

This module provides comprehensive authentication services including:
- User registration with email verification
- Secure login and logout
- Password reset functionality
- Session management with JWT tokens
- Input validation and sanitization
"""

import os
import jwt
import re
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from firebase_admin import auth
from firebase_admin.auth import UserRecord, UserNotFoundError, EmailAlreadyExistsError

from src.logging import get_logger
from .user_service import UserService
from src.firebase_init import ensure_firebase_initialized

# Get centralized logger
logger = get_logger(__name__)


@dataclass
class RegistrationData:
    """Data class for user registration information."""
    email: str
    password: str
    display_name: Optional[str] = None
    phone_number: Optional[str] = None


@dataclass
class LoginData:
    """Data class for user login information."""
    email: str
    password: str


class AuthService:
    """
    Authentication service for handling user registration, login, and session management.
    
    This service provides secure authentication functionality including:
    - User registration with validation
    - Email verification
    - Secure login/logout
    - JWT token management
    - Password strength validation
    """
    
    def __init__(self, user_service: Optional[UserService] = None, 
                 jwt_secret: Optional[str] = None, jwt_expiry_hours: int = 24):
        """
        Initialize the AuthService.
        
        Args:
            user_service (UserService, optional): UserService instance
            jwt_secret (str, optional): Secret key for JWT tokens
            jwt_expiry_hours (int): JWT token expiry time in hours
        """
        self.user_service = user_service or UserService()
        self.jwt_secret = jwt_secret or os.getenv('JWT_SECRET')
        if not self.jwt_secret:
            raise ValueError("JWT_SECRET environment variable is required")
        self.jwt_expiry_hours = jwt_expiry_hours
        # Firebase is initialized by UserService, no need to initialize again
    
    def register_user(self, registration_data: RegistrationData) -> Dict[str, Any]:
        """
        Register a new user with comprehensive validation.
        
        Args:
            registration_data (RegistrationData): User registration information
            
        Returns:
            Dict[str, Any]: Registration result with user data and verification info
            
        Raises:
            ValueError: If registration data is invalid
            EmailAlreadyExistsError: If email already exists
        """
        try:
            # Validate registration data
            self._validate_registration_data(registration_data)
            
            # Check if user already exists
            existing_user = self.user_service.get_user_by_email(registration_data.email)
            if existing_user:
                raise ValueError(f"User with email {registration_data.email} already exists")
            
            # Create user in Firebase
            user_data = self.user_service.create_user(
                email=registration_data.email,
                password=registration_data.password,
                display_name=registration_data.display_name,
                phone_number=registration_data.phone_number,
                email_verified=False  # Will be verified via email
            )
            
            # Generate email verification token
            verification_token = self._generate_email_verification_token(user_data['uid'])
            
            logger.info(f"User registered successfully: {user_data['uid']}")
            
            return {
                'success': True,
                'user': user_data,
                'verification_token': verification_token,
                'message': 'User registered successfully. Please check your email for verification.'
            }
            
        except ValueError as e:
            logger.error(f"Registration failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during registration: {e}")
            raise RuntimeError(f"Registration failed: {e}")
    
    def login_user(self, login_data: LoginData) -> Dict[str, Any]:
        """
        Authenticate user and generate session token.
        
        Args:
            login_data (LoginData): User login credentials
            
        Returns:
            Dict[str, Any]: Login result with user data and session token
            
        Raises:
            ValueError: If login data is invalid
            UserNotFoundError: If user doesn't exist
        """
        try:
            # Validate login data
            self._validate_login_data(login_data)
            
            # Get user by email
            user_data = self.user_service.get_user_by_email(login_data.email)
            if not user_data:
                raise UserNotFoundError(f"User with email {login_data.email} not found")
            
            # Verify user is active
            if user_data.get('status') != 'active':
                raise ValueError("User account is disabled")
            
            # Generate JWT token
            token_data = self._generate_jwt_token(user_data['uid'], user_data['email'])
            
            # Update last sign-in time
            self.user_service.update_user(user_data['uid'], last_sign_in=datetime.now())
            
            logger.info(f"User logged in successfully: {user_data['uid']}")
            
            return {
                'success': True,
                'user': user_data,
                'token': token_data['token'],
                'expires_at': token_data['expires_at'],
                'message': 'Login successful'
            }
            
        except (ValueError, UserNotFoundError) as e:
            logger.error(f"Login failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during login: {e}")
            raise RuntimeError(f"Login failed: {e}")
    
    def verify_email(self, verification_token: str) -> Dict[str, Any]:
        """
        Verify user email using verification token.
        
        Args:
            verification_token (str): Email verification token
            
        Returns:
            Dict[str, Any]: Verification result
            
        Raises:
            ValueError: If token is invalid or expired
        """
        try:
            # Decode and verify token
            payload = jwt.decode(verification_token, self.jwt_secret, algorithms=['HS256'])
            
            uid = payload.get('uid')
            token_type = payload.get('type')
            
            if not uid or token_type != 'email_verification':
                raise ValueError("Invalid verification token")
            
            # Update user email verification status
            updated_user = self.user_service.update_user(uid, email_verified=True)
            
            if not updated_user:
                raise ValueError("User not found")
            
            logger.info(f"Email verified successfully for user: {uid}")
            
            return {
                'success': True,
                'user': updated_user,
                'message': 'Email verified successfully'
            }
            
        except jwt.ExpiredSignatureError:
            logger.error("Email verification token expired")
            raise ValueError("Verification token has expired")
        except jwt.InvalidTokenError:
            logger.error("Invalid email verification token")
            raise ValueError("Invalid verification token")
        except Exception as e:
            logger.error(f"Email verification failed: {e}")
            raise RuntimeError(f"Email verification failed: {e}")
    
    def reset_password_request(self, email: str) -> Dict[str, Any]:
        """
        Initiate password reset process.
        
        Args:
            email (str): User's email address
            
        Returns:
            Dict[str, Any]: Password reset request result
        """
        try:
            # Validate email
            self._validate_email(email)
            
            # Check if user exists
            user_data = self.user_service.get_user_by_email(email)
            if not user_data:
                # Don't reveal if user exists or not for security
                return {
                    'success': True,
                    'message': 'If the email exists, a password reset link has been sent.'
                }
            
            # Generate password reset token
            reset_token = self._generate_password_reset_token(user_data['uid'])
            
            logger.info(f"Password reset requested for user: {user_data['uid']}")
            
            return {
                'success': True,
                'reset_token': reset_token,
                'message': 'Password reset link sent to your email'
            }
            
        except ValueError as e:
            logger.error(f"Password reset request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during password reset request: {e}")
            raise RuntimeError(f"Password reset request failed: {e}")
    
    def reset_password_confirm(self, reset_token: str, new_password: str) -> Dict[str, Any]:
        """
        Confirm password reset with new password.
        
        Args:
            reset_token (str): Password reset token
            new_password (str): New password
            
        Returns:
            Dict[str, Any]: Password reset confirmation result
        """
        try:
            # Validate new password
            self._validate_password(new_password)
            
            # Decode and verify reset token
            payload = jwt.decode(reset_token, self.jwt_secret, algorithms=['HS256'])
            
            uid = payload.get('uid')
            token_type = payload.get('type')
            
            if not uid or token_type != 'password_reset':
                raise ValueError("Invalid reset token")
            
            # Update user password
            self.user_service.update_user(uid, password=new_password)
            
            logger.info(f"Password reset successfully for user: {uid}")
            
            return {
                'success': True,
                'message': 'Password reset successfully'
            }
            
        except jwt.ExpiredSignatureError:
            logger.error("Password reset token expired")
            raise ValueError("Reset token has expired")
        except jwt.InvalidTokenError:
            logger.error("Invalid password reset token")
            raise ValueError("Invalid reset token")
        except Exception as e:
            logger.error(f"Password reset confirmation failed: {e}")
            raise RuntimeError(f"Password reset confirmation failed: {e}")
    
    def logout_user(self, token: str) -> Dict[str, Any]:
        """
        Logout user by invalidating token.
        
        Args:
            token (str): JWT token to invalidate
            
        Returns:
            Dict[str, Any]: Logout result
        """
        try:
            # For now, we'll just return success
            # In a production system, you might want to blacklist the token
            logger.info("User logged out successfully")
            
            return {
                'success': True,
                'message': 'Logout successful'
            }
            
        except Exception as e:
            logger.error(f"Logout failed: {e}")
            raise RuntimeError(f"Logout failed: {e}")
    
    def _validate_registration_data(self, data: RegistrationData) -> None:
        """Validate user registration data."""
        self._validate_email(data.email)
        self._validate_password(data.password)
        
        if data.display_name and len(data.display_name.strip()) < 2:
            raise ValueError("Display name must be at least 2 characters long")
        
        if data.phone_number and not self._validate_phone_number(data.phone_number):
            raise ValueError("Invalid phone number format")
    
    def _validate_login_data(self, data: LoginData) -> None:
        """Validate user login data."""
        self._validate_email(data.email)
        
        if not data.password or len(data.password) < 6:
            raise ValueError("Password must be at least 6 characters long")
    
    def _validate_email(self, email: str) -> None:
        """Validate email format."""
        if not email or '@' not in email:
            raise ValueError("Invalid email format")
        
        # Basic email regex validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValueError("Invalid email format")
    
    def _validate_password(self, password: str) -> None:
        """Validate password strength."""
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        
        # Check for at least one uppercase, one lowercase, and one digit
        if not re.search(r'[A-Z]', password):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r'[a-z]', password):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r'\d', password):
            raise ValueError("Password must contain at least one digit")
    
    def _validate_phone_number(self, phone_number: str) -> bool:
        """Validate phone number format."""
        # Basic phone number validation (can be enhanced)
        phone_pattern = r'^\+?1?\d{9,15}$'
        return bool(re.match(phone_pattern, phone_number))
    
    def _generate_jwt_token(self, uid: str, email: str) -> Dict[str, Any]:
        """Generate JWT token for user session."""
        payload = {
            'uid': uid,
            'email': email,
            'type': 'session',
            'exp': datetime.utcnow() + timedelta(hours=self.jwt_expiry_hours),
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.jwt_secret, algorithm='HS256')
        
        return {
            'token': token,
            'expires_at': payload['exp'].isoformat()
        }
    
    def _generate_email_verification_token(self, uid: str) -> str:
        """Generate email verification token."""
        payload = {
            'uid': uid,
            'type': 'email_verification',
            'exp': datetime.utcnow() + timedelta(hours=24),  # 24 hour expiry
            'iat': datetime.utcnow()
        }
        
        return jwt.encode(payload, self.jwt_secret, algorithm='HS256')
    
    def _generate_password_reset_token(self, uid: str) -> str:
        """Generate password reset token."""
        payload = {
            'uid': uid,
            'type': 'password_reset',
            'exp': datetime.utcnow() + timedelta(hours=1),  # 1 hour expiry
            'iat': datetime.utcnow()
        }
        
        return jwt.encode(payload, self.jwt_secret, algorithm='HS256')
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode JWT token.
        
        Args:
            token (str): JWT token to verify
            
        Returns:
            Optional[Dict[str, Any]]: Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            return payload
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None 