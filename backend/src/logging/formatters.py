"""
Custom logging formatters for different environments and use cases.
"""

import logging
import json
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging in production."""
    
    def format(self, record):
        """Format log record as JSON."""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
            'message': record.getMessage(),
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, default=str)


class ColoredFormatter(logging.Formatter):
    """Colored formatter for development console output."""
    
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        """Format log record with colors."""
        color = self.COLORS.get(record.levelname, '')
        reset = self.RESET
        
        # Format: [TIMESTAMP] LEVEL | LOGGER | MESSAGE
        formatted = f"{color}[{datetime.now().strftime('%H:%M:%S')}] {record.levelname:<8}{reset} | " \
                   f"{record.name:<20} | {record.getMessage()}"
        
        # Add exception info if present
        if record.exc_info:
            formatted += '\n' + self.formatException(record.exc_info)
        
        return formatted


class SecurityFormatter(logging.Formatter):
    """Special formatter for security events."""
    
    def format(self, record):
        """Format security log record."""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'SECURITY',
            'event_type': getattr(record, 'event_type', 'UNKNOWN'),
            'user_id': getattr(record, 'user_id', None),
            'ip_address': getattr(record, 'ip_address', None),
            'user_agent': getattr(record, 'user_agent', None),
            'endpoint': getattr(record, 'endpoint', None),
            'message': record.getMessage(),
        }
        
        return json.dumps(log_entry, default=str)
