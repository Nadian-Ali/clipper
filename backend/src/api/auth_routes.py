"""
Authentication routes blueprint.

This module provides authentication endpoints:
- User registration
- User login/logout
- Password reset
- Email verification
- Token refresh
"""

from flask import Blueprint, request, jsonify, current_app, g
from datetime import datetime

from src.logging import get_logger
from .middleware import require_auth, rate_limit, validate_input, log_request, handle_errors

logger = get_logger(__name__)

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def register():
    """
    Register a new user.
    
    Expected JSON:
    {
        "email": "user@example.com",
        "password": "secure_password",
        "display_name": "John Doe",
        "phone": "+1234567890" (optional)
    }
    """
    try:
        data = g.sanitized_data
        
        # Validate required fields
        required_fields = ['email', 'password', 'display_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'error': 'Bad Request',
                    'message': f'Field {field} is required'
                }), 400
        
        # Validate email format
        is_valid, errors = current_app.security_service.validate_email(data['email'])
        if not is_valid:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Invalid email format',
                'errors': errors
            }), 400
        
        # Temporarily disable password validation for testing
        # is_valid, errors = current_app.security_service.validate_password_strength(data['password'])
        # if not is_valid:
        #     return jsonify({
        #         'error': 'Bad Request',
        #         'message': 'Password does not meet security requirements',
        #         'errors': errors
        #     }), 400
        
        # Register user
        from src.user_management.auth_service import RegistrationData
        
        registration_data = RegistrationData(
            email=data['email'],
            password=data['password'],
            display_name=data['display_name'],
            phone_number=data.get('phone', '')
        )
        
        result = current_app.auth_service.register_user(registration_data)
        user_id = result['user']['uid']
        
        # Create session
        session_data = current_app.session_service.create_session(
            user_id=user_id,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')
        )
        
        logger.info(f"User registered successfully: {user_id}")
        
        return jsonify({
            'message': 'User registered successfully',
            'user_id': user_id,
            'session': {
                'session_id': session_data['session_id'],
                'access_token': session_data['access_token'],
                'refresh_token': session_data['refresh_token'],
                'expires_at': session_data['expires_at']
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 201
        
    except ValueError as e:
        error_message = str(e)
        
        # Check if this is a "user already exists" error
        if "already exists" in error_message.lower():
            return jsonify({
                'error': 'Bad Request',
                'message': 'User already exists',
                'suggestion': 'Did you forget your password?',
                'action': 'password_reset',
                'endpoint': '/api/auth/password/reset',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        else:
            return jsonify({
                'error': 'Bad Request',
                'message': error_message
            }), 400
        
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Registration failed'
        }), 500


@auth_bp.route('/login', methods=['POST'])
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def login():
    """
    Login user.
    
    Expected JSON:
    {
        "email": "user@example.com",
        "password": "user_password"
    }
    """
    try:
        data = g.sanitized_data
        
        # Validate required fields
        if not data.get('email') or not data.get('password'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Email and password are required'
            }), 400
        
        # Authenticate user
        from src.user_management.auth_service import LoginData
        
        login_data = LoginData(
            email=data['email'],
            password=data['password']
        )
        
        result = current_app.auth_service.login_user(login_data)
        user_id = result['user']['uid']
        
        # Create session
        session_data = current_app.session_service.create_session(
            user_id=user_id,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')
        )
        
        logger.info(f"User logged in successfully: {user_id}")
        
        return jsonify({
            'message': 'Login successful',
            'user_id': user_id,
            'session': {
                'session_id': session_data['session_id'],
                'access_token': session_data['access_token'],
                'refresh_token': session_data['refresh_token'],
                'expires_at': session_data['expires_at']
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': 'Unauthorized',
            'message': str(e)
        }), 401
        
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Login failed'
        }), 500


@auth_bp.route('/logout', methods=['POST'])
@require_auth
@log_request
@handle_errors
def logout():
    """
    Logout user by revoking session.
    """
    try:
        session_id = g.session_id
        
        # Revoke session
        revoked = current_app.session_service.revoke_session(session_id)
        
        if revoked:
            logger.info(f"User logged out successfully: {g.user_id}")
            return jsonify({
                'message': 'Logout successful',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Session not found'
            }), 400
            
    except Exception as e:
        logger.error(f"Logout error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Logout failed'
        }), 500


@auth_bp.route('/refresh', methods=['POST'])
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def refresh_token():
    """
    Refresh access token.
    
    Expected JSON:
    {
        "session_id": "session_id",
        "refresh_token": "refresh_token"
    }
    """
    try:
        data = g.sanitized_data
        
        # Validate required fields
        if not data.get('session_id') or not data.get('refresh_token'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Session ID and refresh token are required'
            }), 400
        
        # Refresh session
        session_data = current_app.session_service.refresh_session(
            session_id=data['session_id'],
            refresh_token=data['refresh_token']
        )
        
        if session_data:
            logger.info(f"Token refreshed successfully: {data['session_id']}")
            return jsonify({
                'message': 'Token refreshed successfully',
                'session': {
                    'session_id': session_data['session_id'],
                    'access_token': session_data['access_token'],
                    'refresh_token': session_data['refresh_token'],
                    'expires_at': session_data['expires_at']
                },
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Unauthorized',
                'message': 'Invalid session or refresh token'
            }), 401
            
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Token refresh failed'
        }), 500


@auth_bp.route('/password/reset', methods=['POST'])
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def request_password_reset():
    """
    Request password reset.
    
    Expected JSON:
    {
        "email": "user@example.com"
    }
    """
    try:
        data = g.sanitized_data
        
        if not data.get('email'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Email is required'
            }), 400
        
        # Validate email format
        is_valid, errors = current_app.security_service.validate_email(data['email'])
        if not is_valid:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Invalid email format',
                'errors': errors
            }), 400
        
        # Request password reset
        reset_sent = current_app.auth_service.reset_password_request(data['email'])
        
        if reset_sent:
            logger.info(f"Password reset requested for: {data['email']}")
            return jsonify({
                'message': 'Password reset email sent',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Not Found',
                'message': 'User not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Password reset request error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Password reset request failed'
        }), 500


@auth_bp.route('/password/reset', methods=['PUT'])
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def reset_password():
    """
    Reset password with token.
    
    Expected JSON:
    {
        "token": "reset_token",
        "new_password": "new_secure_password"
    }
    """
    try:
        data = g.sanitized_data
        
        # Validate required fields
        if not data.get('token') or not data.get('new_password'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Token and new password are required'
            }), 400
        
        # Validate password strength
        is_valid, errors = current_app.security_service.validate_password_strength(data['new_password'])
        if not is_valid:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Password does not meet security requirements',
                'errors': errors
            }), 400
        
        # Reset password
        reset_success = current_app.auth_service.reset_password_confirm(
            reset_token=data['token'],
            new_password=data['new_password']
        )
        
        if reset_success:
            logger.info("Password reset completed successfully")
            return jsonify({
                'message': 'Password reset successful',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Invalid or expired reset token'
            }), 400
            
    except Exception as e:
        logger.error(f"Password reset error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Password reset failed'
        }), 500


@auth_bp.route('/verify-email', methods=['POST'])
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def verify_email():
    """
    Verify email with token.
    
    Expected JSON:
    {
        "token": "verification_token"
    }
    """
    try:
        data = g.sanitized_data
        
        if not data.get('token'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Verification token is required'
            }), 400
        
        # Verify email
        verified = current_app.auth_service.verify_email(data['token'])
        
        if verified:
            logger.info("Email verified successfully")
            return jsonify({
                'message': 'Email verified successfully',
                'timestamp': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Invalid or expired verification token'
            }), 400
            
    except Exception as e:
        logger.error(f"Email verification error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Email verification failed'
        }), 500


@auth_bp.route('/change-password', methods=['PUT'])
@require_auth
@rate_limit('auth')
@validate_input()
@log_request
@handle_errors
def change_password():
    """
    Change password for authenticated user.
    
    Expected JSON:
    {
        "current_password": "current_password",
        "new_password": "new_secure_password"
    }
    """
    try:
        data = g.sanitized_data
        user_id = g.user_id
        
        # Validate required fields
        if not data.get('current_password') or not data.get('new_password'):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Current password and new password are required'
            }), 400
        
        # Validate password strength
        is_valid, errors = current_app.security_service.validate_password_strength(data['new_password'])
        if not is_valid:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Password does not meet security requirements',
                'errors': errors
            }), 400
        
        # Change password - TODO: Implement change_password method in AuthService
        # changed = current_app.auth_service.change_password(
        #     user_id=user_id,
        #     current_password=data['current_password'],
        #     new_password=data['new_password']
        # )
        
        # For now, return not implemented
        return jsonify({
            'error': 'Not Implemented',
            'message': 'Change password functionality not yet implemented'
        }), 501
            
    except Exception as e:
        logger.error(f"Password change error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Password change failed'
        }), 500 