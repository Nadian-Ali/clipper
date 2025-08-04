# Centralized Logging System Documentation

## Overview

The Lily project uses a comprehensive centralized logging system that provides structured, environment-aware logging with advanced features like automatic rotation, performance monitoring, and security event tracking.

## Table of Contents

- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Log Categories](#log-categories)
- [Environment-Specific Behavior](#environment-specific-behavior)
- [Advanced Features](#advanced-features)
- [Log File Management](#log-file-management)
- [Security Logging](#security-logging)
- [Performance Monitoring](#performance-monitoring)
- [Troubleshooting](#troubleshooting)

## Quick Start

### Basic Usage

```python
from src.logging import get_logger

# Get a logger for your module
logger = get_logger(__name__)

# Use it throughout your code
logger.info("Application started successfully")
logger.warning("Configuration value missing, using default")
logger.error("Failed to connect to database", exc_info=True)
```

### Flask Integration

The logging system is automatically initialized when you create a Flask app:

```python
from src.flask_app import create_app

app = create_app()  # Logging is automatically configured
```

## Architecture

### Components

```
src/logging/
├── __init__.py          # Main exports and setup function
├── config.py           # Environment-based configuration
├── formatters.py       # Custom log formatters
├── handlers.py         # Specialized log handlers
└── middleware.py       # Flask request/response logging
```

### Key Functions

- `setup_logging(config)` - Initialize the logging system
- `get_logger(name)` - Get a configured logger instance
- `log_security_event()` - Log security-related events
- `performance_monitor()` - Decorator for performance tracking

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LOGGING_ENABLED` | `True` | Enable/disable logging system |
| `LOGGING_LEVEL` | `INFO` | Global log level |
| `LOGGING_DIR` | `logs` | Directory for log files |
| `LOGGING_MAX_BYTES` | `52428800` | Max file size (50MB) |
| `LOGGING_BACKUP_COUNT` | `10` | Number of backup files |
| `LOGGING_REQUEST_ENABLED` | `True` | Enable request/response logging |
| `LOGGING_SECURITY_ENABLED` | `True` | Enable security event logging |
| `LOGGING_PERFORMANCE_ENABLED` | `True` | Enable performance monitoring |
| `LOGGING_SLOW_REQUEST_THRESHOLD` | `1.0` | Slow request threshold (seconds) |

### Configuration Classes

The system uses different configurations for different environments:

- **DevelopmentConfig**: Verbose logging with colored console output
- **TestingConfig**: Minimal logging to reduce test noise
- **ProductionConfig**: Structured JSON logging with enhanced security

## Usage Examples

### Basic Logging

```python
from src.logging import get_logger

logger = get_logger('user.service')

def create_user(user_data):
    logger.info(f"Creating new user: {user_data.get('email')}")
    
    try:
        # User creation logic
        user = create_user_in_database(user_data)
        logger.info(f"User created successfully: {user.id}")
        return user
    except ValidationError as e:
        logger.warning(f"User creation failed - validation error: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during user creation: {str(e)}", exc_info=True)
        raise
```

### Security Event Logging

```python
from src.logging.middleware import log_security_event

def login_user(email, password):
    try:
        user = authenticate(email, password)
        log_security_event('successful_login', f"User {email} logged in successfully")
        return user
    except AuthenticationError:
        log_security_event('failed_login', f"Failed login attempt for {email}")
        raise
```

### Performance Monitoring

```python
from src.logging.middleware import performance_monitor

@performance_monitor('database_query')
def complex_database_operation():
    # This operation will be automatically timed and logged
    return database.execute_complex_query()
```

### Request Logging

Request logging is automatically enabled for all Flask routes. Each request generates logs like:

```
22:10:03 | INFO | lily.api.requests | Incoming request: POST /api/auth/login from 127.0.0.1
22:10:03 | INFO | lily.api.requests | Response: 200 for POST /api/auth/login (45.23ms)
```

## Log Categories

### Main Log Files

| File | Purpose | Content |
|------|---------|---------|
| `logs/development.log` | General application logs | All application events |
| `logs/api.log` | API request/response logs | HTTP requests, responses, timing |
| `logs/auth.log` | Authentication events | Login, logout, token operations |
| `logs/user_management.log` | User operations | User CRUD, profile changes |
| `logs/security.log` | Security events | Failed logins, rate limits, suspicious activity |
| `logs/error.log` | Error tracking | All ERROR and CRITICAL level messages |

### Specialized Loggers

```python
# Get specialized loggers
auth_logger = get_logger('auth')
security_logger = get_logger('security')
performance_logger = get_logger('performance')
api_logger = get_logger('api.requests')
```

## Environment-Specific Behavior

### Development Environment

- **Console Output**: Colorized logs with timestamps
- **File Logging**: Detailed logs with DEBUG level
- **Request Logging**: Full request/response details
- **Slow Request Threshold**: 500ms (more sensitive)

Example output:
```
22:10:03 | INFO     | lily.auth | User john@example.com logged in successfully
22:10:03 | DEBUG    | lily.database | Executing query: SELECT * FROM users WHERE email = %s
```

### Testing Environment

- **Console Output**: Minimal (WARNING level only)
- **File Logging**: Disabled or minimal
- **Request Logging**: Disabled
- **Performance Monitoring**: Disabled

### Production Environment

- **Console Output**: JSON structured logs
- **File Logging**: Rotated files with WARNING+ levels
- **Request Logging**: Enabled with timing
- **Slow Request Threshold**: 2000ms (less sensitive)
- **Enhanced Security**: Detailed security event logging

Example JSON output:
```json
{
  "timestamp": "2024-01-15T22:10:03.123Z",
  "level": "INFO",
  "logger": "lily.auth",
  "message": "User authentication successful",
  "user_id": "12345",
  "ip_address": "192.168.1.100"
}
```

## Advanced Features

### Automatic Log Rotation

Logs are automatically rotated when they reach the configured size limit:

- **Default Size**: 50MB per file
- **Backup Count**: 10 files (development), 20 files (production)
- **Naming Pattern**: `development.log`, `development.log.1`, `development.log.2`, etc.

### Performance Monitoring

The system automatically tracks and logs:

- **Request Duration**: All HTTP requests are timed
- **Slow Requests**: Requests exceeding the threshold are flagged
- **Operation Timing**: Use `@performance_monitor` decorator

### Security Event Tracking

Automatic logging of security-relevant events:

- **Authentication Failures**: Failed login attempts
- **Rate Limiting**: When rate limits are exceeded
- **Unauthorized Access**: 401/403 responses
- **Suspicious Activity**: Multiple failed attempts, unusual patterns

### Structured Logging

In production, logs use structured JSON format for easy parsing:

```python
logger.info("User action completed", extra={
    'user_id': user.id,
    'action': 'profile_update',
    'ip_address': request.remote_addr,
    'duration_ms': 150
})
```

## Log File Management

### File Locations

```
logs/
├── development.log      # Main application log
├── api.log             # Request/response logs
├── auth.log            # Authentication events
├── user_management.log # User operations
├── security.log        # Security events
└── error.log          # Error-only logs
```

### Rotation Strategy

- **Development**: Smaller files (50MB), fewer backups (10)
- **Production**: Larger files (100MB), more backups (20)
- **Testing**: Memory-based or minimal file logging

### Log Cleanup

```bash
# Clean old log files (older than 30 days)
find logs/ -name "*.log.*" -mtime +30 -delete

# Archive logs
tar -czf logs_backup_$(date +%Y%m%d).tar.gz logs/
```

## Security Logging

### What Gets Logged

```python
# Automatically logged security events:
- Failed login attempts
- Rate limit violations
- Unauthorized access attempts
- Permission denied events
- Unusual request patterns

# Manual security logging:
from src.logging.middleware import log_security_event

log_security_event('password_reset_requested', 'Password reset for user@example.com', {
    'user_id': user.id,
    'ip_address': request.remote_addr
})
```

### Security Log Analysis

```bash
# Search for failed logins
grep "failed_login" logs/security.log

# Find rate limit violations
grep "rate_limit_exceeded" logs/security.log

# Monitor suspicious IPs
grep "192.168.1.100" logs/security.log
```

## Performance Monitoring

### Automatic Monitoring

- **All API Requests**: Automatically timed and logged
- **Slow Requests**: Highlighted in performance logs
- **Database Operations**: Can be monitored with decorators

### Manual Performance Tracking

```python
from src.logging.middleware import performance_monitor

@performance_monitor('user_search')
def search_users(query):
    # Operation will be timed automatically
    return user_service.search(query)

# Custom timing
import time
from src.logging import get_logger

logger = get_logger('performance')
start_time = time.time()

# Your operation here
operation_result = complex_operation()

duration = time.time() - start_time
logger.info(f"Complex operation completed in {duration:.2f}s")
```

### Performance Analysis

```bash
# Find slow requests
grep "Slow request" logs/development.log

# Analyze API performance
grep "Response:" logs/api.log | grep -E "[0-9]{3,}ms"
```

## Troubleshooting

### Common Issues

#### 1. Logs Not Appearing

**Problem**: No log files created or empty files

**Solutions**:
```python
# Check if logging is enabled
from src.config import get_config
config = get_config()
print(config.LOGGING_ENABLED)  # Should be True

# Verify log directory permissions
import os
log_dir = 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
    print(f"Created log directory: {log_dir}")
```

#### 2. Permission Errors

**Problem**: Cannot write to log files

**Solutions**:
```bash
# Fix permissions
chmod 755 logs/
chmod 644 logs/*.log

# Check disk space
df -h
```

#### 3. Log Files Too Large

**Problem**: Log files growing too quickly

**Solutions**:
```python
# Adjust log level in config
LOGGING_LEVEL = 'WARNING'  # Instead of 'DEBUG' or 'INFO'

# Reduce backup count
LOGGING_BACKUP_COUNT = 5  # Instead of 10

# Increase rotation size
LOGGING_MAX_BYTES = 100 * 1024 * 1024  # 100MB instead of 50MB
```

#### 4. Import Errors

**Problem**: Cannot import logging modules

**Solutions**:
```python
# Ensure proper imports
from src.logging import get_logger  # Correct
# NOT: from logging import get_logger  # Wrong

# Check if __init__.py exists in src/logging/
import os
print(os.path.exists('src/logging/__init__.py'))  # Should be True
```

### Debug Mode

Enable debug mode for troubleshooting:

```python
# In your config
LOGGING_LEVEL = 'DEBUG'
LOGGING_REQUEST_ENABLED = True
LOGGING_PERFORMANCE_ENABLED = True

# Test logging setup
from src.logging import setup_logging, get_logger
setup_logging({'LOGGING_LEVEL': 'DEBUG', 'LOGGING_DIR': 'logs'})
logger = get_logger('debug_test')
logger.debug("Debug logging working")
```

### Log Monitoring

```bash
# Real-time log monitoring
tail -f logs/development.log

# Monitor specific events
tail -f logs/security.log | grep "failed_login"

# Search for errors
grep -i error logs/development.log
```

## Best Practices

### 1. Logger Naming

```python
# Use module-based naming
logger = get_logger(__name__)  # Recommended

# Or descriptive names for specific components
auth_logger = get_logger('auth.service')
db_logger = get_logger('database.connection')
```

### 2. Log Levels

```python
# Use appropriate log levels
logger.debug("Detailed debugging info")      # Development only
logger.info("Normal operation info")         # General information
logger.warning("Something unexpected")       # Potential issues
logger.error("Error occurred", exc_info=True)  # Errors with stack trace
logger.critical("System failure")           # Critical errors
```

### 3. Structured Data

```python
# Include context in logs
logger.info("User action", extra={
    'user_id': user.id,
    'action': 'login',
    'ip': request.remote_addr,
    'user_agent': request.headers.get('User-Agent')
})
```

### 4. Security Considerations

```python
# Never log sensitive data
logger.info(f"User {user.email} logged in")  # OK
logger.info(f"Password: {password}")          # NEVER DO THIS

# Sanitize user input in logs
user_input = sanitize_for_logging(request.json.get('message'))
logger.info(f"User message: {user_input}")
```

---

**For more information, see the main project documentation or contact the development team.** 