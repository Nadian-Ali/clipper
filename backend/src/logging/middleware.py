"""
Logging middleware for Flask request/response logging.
"""

import time
import logging
from flask import request, g
from functools import wraps
from typing import Any, Callable

def log_requests(app):
    """Add request logging to Flask app."""
    
    @app.before_request
    def before_request():
        """Log incoming requests."""
        g.start_time = time.time()
        
        # Get logger
        try:
            from .config import get_logger
            request_logger = get_logger('api.requests')
        except ImportError:
            request_logger = logging.getLogger('lily.api.requests')
        
        request_logger.info(
            f"Incoming request: {request.method} {request.path} from {request.remote_addr}"
        )
    
    @app.after_request
    def after_request(response):
        """Log outgoing responses."""
        duration = time.time() - g.get('start_time', time.time())
        
        # Get logger
        try:
            from .config import get_logger
            request_logger = get_logger('api.requests')
            performance_logger = get_logger('performance')
        except ImportError:
            request_logger = logging.getLogger('lily.api.requests')
            performance_logger = logging.getLogger('lily.performance')
        
        # Log response
        request_logger.info(
            f"Response: {response.status_code} for {request.method} {request.path} "
            f"({round(duration * 1000, 2)}ms)"
        )
        
        # Log slow requests
        if duration > 1.0:  # Slower than 1 second
            performance_logger.warning(
                f"Slow request: {request.method} {request.path} took {round(duration * 1000, 2)}ms"
            )
        
        return response


def log_security_event(event_type: str, message: str, **kwargs):
    """Log security events."""
    try:
        from .config import get_logger
        security_logger = get_logger('security')
    except ImportError:
        security_logger = logging.getLogger('lily.security')
    
    extra_info = []
    if 'user_id' in kwargs:
        extra_info.append(f"User: {kwargs['user_id']}")
    if hasattr(request, 'remote_addr'):
        extra_info.append(f"IP: {request.remote_addr}")
    if hasattr(request, 'endpoint'):
        extra_info.append(f"Endpoint: {request.endpoint}")
    
    log_message = f"[{event_type}] {message}"
    if extra_info:
        log_message += f" ({', '.join(extra_info)})"
    
    security_logger.warning(log_message)


def performance_monitor(operation_name: str):
    """Decorator to monitor operation performance."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                from .config import get_logger
                performance_logger = get_logger('performance')
            except ImportError:
                performance_logger = logging.getLogger('lily.performance')
            
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                
                performance_logger.info(
                    f"Operation '{operation_name}' completed in {round(duration * 1000, 2)}ms"
                )
                return result
            except Exception as e:
                duration = time.time() - start_time
                performance_logger.error(
                    f"Operation '{operation_name}' failed after {round(duration * 1000, 2)}ms: {str(e)}"
                )
                raise
        return wrapper
    return decorator
