"""
Authentication Middleware for Flask

This module provides authentication middleware for Flask applications including:
- JWT token validation
- Route protection
- User session management
- Role-based access control preparation
"""

from functools import wraps
from typing import Optional, Dict, Any, Callable
from flask import request, jsonify, current_app
from flask import g

from src.logging import get_logger
from .user_management.auth_service import AuthService

# Get centralized logger
logger = get_logger(__name__)


class AuthMiddleware:
    """
    Authentication middleware for Flask applications.
    
    This middleware provides:
    - JWT token validation
    - Route protection
    - User session management
    - Automatic user context injection
    """
    
    def __init__(self, auth_service: Optional[AuthService] = None):
        """
        Initialize the authentication middleware.
        
        Args:
            auth_service (AuthService, optional): AuthService instance
        """
        self.auth_service = auth_service or AuthService()
    
    def require_auth(self, f: Callable) -> Callable:
        """
        Decorator to require authentication for a route.
        
        Args:
            f (Callable): Flask route function to protect
            
        Returns:
            Callable: Wrapped function with authentication
        """
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get token from request
            token = self._get_token_from_request()
            
            if not token:
                return jsonify({
                    'error': 'Authentication required',
                    'message': 'No authentication token provided'
                }), 401
            
            # Verify token
            payload = self.auth_service.verify_token(token)
            
            if not payload:
                return jsonify({
                    'error': 'Invalid token',
                    'message': 'Authentication token is invalid or expired'
                }), 401
            
            # Check if token is a session token
            if payload.get('type') != 'session':
                return jsonify({
                    'error': 'Invalid token type',
                    'message': 'Token is not a valid session token'
                }), 401
            
            # Get user data
            user_data = self.auth_service.user_service.get_user(payload['uid'])
            
            if not user_data:
                return jsonify({
                    'error': 'User not found',
                    'message': 'User associated with token not found'
                }), 401
            
            # Check if user is active
            if user_data.get('status') != 'active':
                return jsonify({
                    'error': 'Account disabled',
                    'message': 'User account is disabled'
                }), 403
            
            # Store user data in Flask g object
            g.current_user = user_data
            g.current_user_id = payload['uid']
            g.current_user_email = payload['email']
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    def require_email_verified(self, f: Callable) -> Callable:
        """
        Decorator to require email verification for a route.
        
        Args:
            f (Callable): Flask route function to protect
            
        Returns:
            Callable: Wrapped function with email verification requirement
        """
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # First require authentication
            auth_result = self.require_auth(lambda: None)()
            
            if auth_result is not None:
                return auth_result
            
            # Check if email is verified
            if not g.current_user.get('email_verified', False):
                return jsonify({
                    'error': 'Email verification required',
                    'message': 'Please verify your email address before accessing this resource'
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    def optional_auth(self, f: Callable) -> Callable:
        """
        Decorator for optional authentication.
        
        This decorator will authenticate if a token is provided,
        but won't fail if no token is provided.
        
        Args:
            f (Callable): Flask route function
            
        Returns:
            Callable: Wrapped function with optional authentication
        """
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get token from request
            token = self._get_token_from_request()
            
            if token:
                # Verify token
                payload = self.auth_service.verify_token(token)
                
                if payload and payload.get('type') == 'session':
                    # Get user data
                    user_data = self.auth_service.user_service.get_user(payload['uid'])
                    
                    if user_data and user_data.get('status') == 'active':
                        # Store user data in Flask g object
                        g.current_user = user_data
                        g.current_user_id = payload['uid']
                        g.current_user_email = payload['email']
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    def _get_token_from_request(self) -> Optional[str]:
        """
        Extract JWT token from request.
        
        Returns:
            Optional[str]: JWT token if found, None otherwise
        """
        # Check Authorization header
        auth_header = request.headers.get('Authorization')
        if auth_header:
            if auth_header.startswith('Bearer '):
                return auth_header[7:]  # Remove 'Bearer ' prefix
        
        # Check query parameter
        token = request.args.get('token')
        if token:
            return token
        
        # Check form data
        token = request.form.get('token')
        if token:
            return token
        
        # Check JSON body
        if request.is_json:
            data = request.get_json()
            if data and 'token' in data:
                return data['token']
        
        return None
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """
        Get current authenticated user.
        
        Returns:
            Optional[Dict[str, Any]]: Current user data or None if not authenticated
        """
        return getattr(g, 'current_user', None)
    
    def get_current_user_id(self) -> Optional[str]:
        """
        Get current authenticated user ID.
        
        Returns:
            Optional[str]: Current user ID or None if not authenticated
        """
        return getattr(g, 'current_user_id', None)
    
    def get_current_user_email(self) -> Optional[str]:
        """
        Get current authenticated user email.
        
        Returns:
            Optional[str]: Current user email or None if not authenticated
        """
        return getattr(g, 'current_user_email', None)
    
    def is_authenticated(self) -> bool:
        """
        Check if current request is authenticated.
        
        Returns:
            bool: True if authenticated, False otherwise
        """
        return self.get_current_user() is not None
    
    def is_email_verified(self) -> bool:
        """
        Check if current user's email is verified.
        
        Returns:
            bool: True if email is verified, False otherwise
        """
        user = self.get_current_user()
        return user is not None and user.get('email_verified', False)


def init_auth_middleware(app, auth_service: Optional[AuthService] = None):
    """
    Initialize authentication middleware for Flask app.
    
    Args:
        app: Flask application instance
        auth_service (AuthService, optional): AuthService instance
    """
    middleware = AuthMiddleware(auth_service)
    
    # Make middleware available globally
    app.auth_middleware = middleware
    
    # Add helper functions to app context
    app.require_auth = middleware.require_auth
    app.require_email_verified = middleware.require_email_verified
    app.optional_auth = middleware.optional_auth
    app.get_current_user = middleware.get_current_user
    app.get_current_user_id = middleware.get_current_user_id
    app.get_current_user_email = middleware.get_current_user_email
    app.is_authenticated = middleware.is_authenticated
    app.is_email_verified = middleware.is_email_verified
    
    logger.info("Authentication middleware initialized successfully")


# Convenience functions for use in routes
def require_auth(f: Callable) -> Callable:
    """Decorator to require authentication for a route."""
    return AuthMiddleware().require_auth(f)


def require_email_verified(f: Callable) -> Callable:
    """Decorator to require email verification for a route."""
    return AuthMiddleware().require_email_verified(f)


def optional_auth(f: Callable) -> Callable:
    """Decorator for optional authentication."""
    return AuthMiddleware().optional_auth(f) 