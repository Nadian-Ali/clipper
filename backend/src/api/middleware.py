"""
Authentication middleware for API routes.

This module provides middleware functions for:
- JWT token validation
- Role-based access control
- Rate limiting
- Request validation
"""

from functools import wraps
from flask import request, jsonify, current_app, g
from datetime import datetime

from src.logging import get_logger

logger = get_logger(__name__)


def require_auth(f):
    """
    Decorator to require authentication for routes.
    
    Args:
        f: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Get authorization header
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                return jsonify({
                    'error': 'Unauthorized',
                    'message': 'Authorization header required'
                }), 401
            
            # Extract token
            if not auth_header.startswith('Bearer '):
                return jsonify({
                    'error': 'Unauthorized',
                    'message': 'Bearer token required'
                }), 401
            
            token = auth_header.split(' ')[1]
            
            # Get session ID from request
            session_id = request.headers.get('X-Session-ID')
            if not session_id:
                return jsonify({
                    'error': 'Unauthorized',
                    'message': 'Session ID required'
                }), 401
            
            # Validate session and token
            is_valid, session_info = current_app.session_service.validate_session(session_id, token)
            
            if not is_valid:
                return jsonify({
                    'error': 'Unauthorized',
                    'message': 'Invalid session or token'
                }), 401
            
            # Store user info in request context
            g.user_id = session_info['user_id']
            g.session_id = session_info['session_id']
            g.session_info = session_info
            
            # Update session activity
            current_app.session_service.update_session_activity(session_id)
            
            return f(*args, **kwargs)
            
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return jsonify({
                'error': 'Internal Server Error',
                'message': 'Authentication failed'
            }), 500
    
    return decorated_function


def require_role(required_role):
    """
    Decorator to require specific role for routes.
    
    Args:
        required_role (str): Required role
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        @require_auth
        def decorated_function(*args, **kwargs):
            try:
                user_id = g.user_id
                
                # Check if user has required role
                has_permission = current_app.rbac_service.has_role(user_id, required_role)
                
                if not has_permission:
                    return jsonify({
                        'error': 'Forbidden',
                        'message': f'Role {required_role} required'
                    }), 403
                
                return f(*args, **kwargs)
                
            except Exception as e:
                logger.error(f"Role check error: {e}")
                return jsonify({
                    'error': 'Internal Server Error',
                    'message': 'Role verification failed'
                }), 500
        
        return decorated_function
    return decorator


def require_permission(required_permission):
    """
    Decorator to require specific permission for routes.
    
    Args:
        required_permission (str): Required permission
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        @require_auth
        def decorated_function(*args, **kwargs):
            try:
                user_id = g.user_id
                
                # Check if user has required permission
                has_permission = current_app.rbac_service.has_permission(user_id, required_permission)
                
                if not has_permission:
                    return jsonify({
                        'error': 'Forbidden',
                        'message': f'Permission {required_permission} required'
                    }), 403
                
                return f(*args, **kwargs)
                
            except Exception as e:
                logger.error(f"Permission check error: {e}")
                return jsonify({
                    'error': 'Internal Server Error',
                    'message': 'Permission verification failed'
                }), 500
        
        return decorated_function
    return decorator


def rate_limit(limit_key='default'):
    """
    Decorator to apply rate limiting to routes.
    
    Args:
        limit_key (str): Rate limit key
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # Get client identifier
                client_id = request.remote_addr
                
                # Check rate limit
                allowed, info = current_app.security_service.check_rate_limit(limit_key, client_id)
                
                if not allowed:
                    return jsonify({
                        'error': 'Too Many Requests',
                        'message': 'Rate limit exceeded',
                        'retry_after': info.get('retry_after', 60)
                    }), 429
                
                return f(*args, **kwargs)
                
            except Exception as e:
                logger.error(f"Rate limiting error: {e}")
                # Continue without rate limiting if there's an error
                return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def validate_input(schema=None):
    """
    Decorator to validate request input.
    
    Args:
        schema: Validation schema (optional)
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # Basic input validation
                if request.is_json:
                    data = request.get_json()
                    logger.info(f"Received JSON data: {data}")
                    
                    # Sanitize input
                    try:
                        sanitized_data = current_app.security_service.sanitize_input(data)
                        logger.info(f"Sanitized data: {sanitized_data}")
                    except Exception as sanitize_error:
                        logger.error(f"Sanitization error: {sanitize_error}")
                        # Continue with original data if sanitization fails
                        sanitized_data = data
                    
                    # Store sanitized data in request context
                    g.sanitized_data = sanitized_data
                    
                    # Additional schema validation if provided
                    if schema:
                        # This would integrate with a validation library like Pydantic
                        pass
                
                return f(*args, **kwargs)
                
            except Exception as e:
                logger.error(f"Input validation error: {e}")
                return jsonify({
                    'error': 'Bad Request',
                    'message': 'Invalid input data',
                    'details': str(e)
                }), 400
        
        return decorated_function
    return decorator


def log_request(f):
    """
    Decorator to log request details.
    
    Args:
        f: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = datetime.utcnow()
        
        # Log request
        logger.info(f"Request: {request.method} {request.path} from {request.remote_addr}")
        
        # Execute function
        response = f(*args, **kwargs)
        
        # Log response
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        logger.info(f"Response: {response[1] if isinstance(response, tuple) else 200} "
                   f"for {request.method} {request.path} in {duration:.3f}s")
        
        return response
    
    return decorated_function


def handle_errors(f):
    """
    Decorator to handle common errors.
    
    Args:
        f: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
            
        except ValueError as e:
            logger.warning(f"Validation error: {e}")
            return jsonify({
                'error': 'Bad Request',
                'message': str(e)
            }), 400
            
        except PermissionError as e:
            logger.warning(f"Permission error: {e}")
            return jsonify({
                'error': 'Forbidden',
                'message': str(e)
            }), 403
            
        except FileNotFoundError as e:
            logger.warning(f"Resource not found: {e}")
            return jsonify({
                'error': 'Not Found',
                'message': str(e)
            }), 404
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return jsonify({
                'error': 'Internal Server Error',
                'message': 'An unexpected error occurred'
            }), 500
    
    return decorated_function 