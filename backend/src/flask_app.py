"""
Main Flask Application 

"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from datetime import datetime

# Import centralized logging system
from src.logging import setup_logging, get_logger
from src.logging.middleware import log_requests, log_security_event, performance_monitor

# Import our modular services
from src.user_management.user_service import UserService
from src.user_management.auth_service import AuthService
from src.user_management.session_service import SessionService
from src.user_management.rbac_service import RBACService
from src.user_management.security_service import SecurityService

# Import blueprints
from src.api.auth_routes import auth_bp
from src.api.user_routes import user_bp
from src.api.admin_routes import admin_bp
from src.api.session_routes import session_bp
from src.api.video_routes import video_bp

# Get logger for this module
logger = get_logger(__name__)


def create_app(config=None):
    """
    Application factory pattern for creating Flask app.
    
    Args:
        config: Configuration object or dict
        
    Returns:
        Flask: Configured Flask application
    """
    app = Flask(__name__)
    
    # Load configuration
    if config:
        if hasattr(config, '__dict__'):
            # It's a class, so we need to load from it
            app.config.from_object(config)
        else:
            # It's a dict
            app.config.update(config)
    else:
        # Load default configuration
        from src.config import get_config
        config_class = get_config()
        app.config.from_object(config_class)
    
    # Initialize centralized logging system
    if app.config.get('LOGGING_ENABLED', True):
        setup_logging(app.config)
        logger.info(f"Flask application starting with {app.config.get('FLASK_ENV', 'default')} configuration")
    
    # Initialize CORS
    CORS(app, origins=app.config.get('CORS_ORIGINS', []))
    
    # Initialize logging middleware
    if app.config.get('LOGGING_REQUEST_ENABLED', True):
        log_requests(app)
    
    # Initialize services with centralized logging
    try:
        # Initialize Firebase only for UserService (the only service that directly uses Firebase)
        from src.firebase_init import ensure_firebase_initialized, FirebaseConfig, get_firebase_status
        
        # Configure Firebase with app settings
        firebase_config = FirebaseConfig(
            credentials_path=app.config.get('FIREBASE_CREDENTIALS_PATH', 'Firebase.json'),
            project_id=app.config.get('FIREBASE_PROJECT_ID'),
            app_name=app.config.get('FIREBASE_APP_NAME', 'default')
        )
        
        ensure_firebase_initialized(firebase_config)
        
        # Log Firebase status
        firebase_status = get_firebase_status()
        logger.info(f"Firebase initialization status: {firebase_status}")
        
        app.user_service = UserService()
        
        # Services that don't need Firebase (they delegate to UserService or use in-memory storage)
        app.auth_service = AuthService()  # Uses UserService internally
        app.session_service = SessionService()
        app.rbac_service = RBACService()
        app.security_service = SecurityService()
        
        logger.info("All user management services initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        raise
    
    # Register blueprints
    try:
        app.register_blueprint(auth_bp, url_prefix='/api/auth')
        app.register_blueprint(user_bp, url_prefix='/api/users')
        app.register_blueprint(admin_bp, url_prefix='/api/admin')
        app.register_blueprint(session_bp, url_prefix='/api/sessions')
        app.register_blueprint(video_bp, url_prefix='/api/video')
        logger.info("All blueprints registered successfully")
    except Exception as e:
        logger.error(f"Failed to register blueprints: {str(e)}")
        raise
    
    # Security headers middleware
    @app.after_request
    def add_security_headers(response):
        """Add security headers to all responses."""
        try:
            headers = app.config.get('SECURITY_HEADERS', {})
            for header, value in headers.items():
                response.headers[header] = value
            return response
        except Exception as e:
            logger.error(f"Error adding security headers: {str(e)}")
            return response
    
    # Global error handlers with logging
    @app.errorhandler(400)
    def bad_request(error):
        logger.warning(f"Bad request: {request.url} - {str(error)}")
        log_security_event('bad_request', {
            'url': request.url,
            'method': request.method,
            'error': str(error),
            'ip': request.remote_addr
        })
        return jsonify({
            'error': 'Bad Request',
            'message': 'The request could not be understood or was missing required parameters.',
            'status_code': 400
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        logger.warning(f"Unauthorized access attempt: {request.url}")
        log_security_event('unauthorized_access', {
            'url': request.url,
            'method': request.method,
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent', 'Unknown')
        })
        return jsonify({
            'error': 'Unauthorized',
            'message': 'Authentication required or invalid credentials.',
            'status_code': 401
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        logger.warning(f"Forbidden access attempt: {request.url}")
        log_security_event('forbidden_access', {
            'url': request.url,
            'method': request.method,
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent', 'Unknown')
        })
        return jsonify({
            'error': 'Forbidden',
            'message': 'Insufficient permissions to access this resource.',
            'status_code': 403
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        logger.info(f"Resource not found: {request.url}")
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested resource could not be found.',
            'status_code': 404
        }), 404
    
    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        logger.warning(f"Rate limit exceeded: {request.url} - IP: {request.remote_addr}")
        log_security_event('rate_limit_exceeded', {
            'url': request.url,
            'method': request.method,
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent', 'Unknown')
        })
        return jsonify({
            'error': 'Too Many Requests',
            'message': 'Rate limit exceeded. Please try again later.',
            'status_code': 429
        }), 429
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {request.url} - {str(error)}")
        log_security_event('internal_error', {
            'url': request.url,
            'method': request.method,
            'error': str(error),
            'ip': request.remote_addr
        })
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred. Please try again later.',
            'status_code': 500
        }), 500
    
    # Health check endpoint with logging
    @app.route('/health')
    def health_check():
        """Health check endpoint."""
        try:
            # Test database connectivity (if applicable)
            health_status = {
                'status': 'healthy',
                'timestamp': datetime.utcnow().isoformat(),
                'version': app.config.get('API_VERSION', '1.0.0'),
                'environment': app.config.get('FLASK_ENV', 'unknown')
            }
            
            logger.debug("Health check passed")
            return jsonify(health_status), 200
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return jsonify({
                'status': 'unhealthy',
                'timestamp': datetime.utcnow().isoformat(),
                'error': str(e)
            }), 503
    
    # API info endpoint
    @app.route('/api/info')
    def api_info():
        """API information endpoint."""
        logger.debug("API info requested")
        return jsonify({
            'title': app.config.get('API_TITLE', 'User Management API'),
            'version': app.config.get('API_VERSION', '1.0.0'),
            'description': app.config.get('API_DESCRIPTION', ''),
            'endpoints': {
                'auth': '/api/auth/*',
                'users': '/api/users/*',
                'admin': '/api/admin/*',
                'sessions': '/api/sessions/*',
                'video': '/api/video/*'
            }
        }), 200
    
    logger.info("Flask application setup completed successfully")
    return app


# Development server entry point
if __name__ == '__main__':
    from src.config import get_config
    
    # Get configuration
    config_class = get_config()
    app = create_app(config_class)
    
    # Run development server
    logger.info("Starting development server")
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config.get('DEBUG', False)
    ) 