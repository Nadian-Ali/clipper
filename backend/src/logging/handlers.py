"""
Custom logging handlers for specialized logging needs.
"""

import logging.handlers
from pathlib import Path


class SecurityHandler(logging.handlers.RotatingFileHandler):
    """Specialized handler for security events."""
    
    def emit(self, record):
        """Emit security log record with special handling."""
        # Ensure security logs are always written
        try:
            super().emit(record)
            self.flush()  # Immediate flush for security events
        except Exception:
            self.handleError(record)


class PerformanceHandler(logging.handlers.RotatingFileHandler):
    """Handler for performance monitoring logs."""
    
    def emit(self, record):
        """Emit performance log record."""
        # Add performance-specific metadata
        if not hasattr(record, 'performance_type'):
            record.performance_type = 'general'
        
        super().emit(record)
