# run_server.py
import os
import sys
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Now we can import from src
from src.flask_app import create_app
from src.config import DevelopmentConfig
from src.logging import get_logger

# Get logger for this module
logger = get_logger(__name__)

def main():
    """Start the Flask development server."""
    logger.info("🚀 Starting User Management System...")
    
    # Set environment variables for local development
    os.environ['FLASK_ENV'] = 'development'
    os.environ['FLASK_DEBUG'] = '1'
    
    # Create Flask app
    app = create_app(DevelopmentConfig)
    
    logger.info("✅ Flask app created successfully")
    logger.info("🌐 Server will be available at: http://localhost:5000")
    logger.info("🏥 Health Check: http://localhost:5000/health")
    
    # Log available endpoints
    logger.info("📋 Available endpoints:")
    endpoints = [
        ("POST", "/api/auth/register", "User registration"),
        ("POST", "/api/auth/login", "User login"),
        ("POST", "/api/auth/logout", "User logout"),
        ("GET", "/api/users/profile", "Get user profile"),
        ("PUT", "/api/users/profile", "Update user profile"),
        ("GET", "/api/admin/users", "Admin: list users"),
        ("GET", "/api/sessions/current", "Current session info"),
    ]
    
    for method, endpoint, description in endpoints:
        logger.info(f"  {method:6} {endpoint:<25} - {description}")
        
    logger.info("-" * 50)
    logger.info("Press Ctrl+C to stop the server")
    logger.info("-" * 50)
    
    # Run the development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True
    )

if __name__ == "__main__":
    main()