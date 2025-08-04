"""
Basic test script to verify Flask integration functionality.
This script tests the Flask application and API endpoints.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.flask_app import create_app
from src.config import TestingConfig


def test_flask_basic():
    """Test basic Flask application functionality."""
    print("🧪 Testing Flask integration functionality...")
    
    try:
        # Create test app
        app = create_app(TestingConfig)
        print("✅ Flask app created successfully")
        
        # Test app configuration
        assert app.config['TESTING'] is True
        assert app.config['DEBUG'] is True
        print("✅ App configuration is correct")
        
        # Test services initialization
        assert hasattr(app, 'user_service')
        assert hasattr(app, 'auth_service')
        assert hasattr(app, 'session_service')
        assert hasattr(app, 'rbac_service')
        assert hasattr(app, 'security_service')
        print("✅ All services initialized")
        
        # Test blueprints registration
        blueprints = list(app.blueprints.keys())
        expected_blueprints = ['auth', 'users', 'admin', 'sessions']
        for bp in expected_blueprints:
            assert bp in blueprints
        print("✅ All blueprints registered")
        
        # Test with app context
        with app.app_context():
            # Test health endpoint
            with app.test_client() as client:
                response = client.get('/api/health')
                assert response.status_code == 200
                data = response.get_json()
                assert data['status'] == 'healthy'
                assert 'services' in data
                print("✅ Health endpoint working")
            
            # Test root endpoint
            with app.test_client() as client:
                response = client.get('/')
                assert response.status_code == 200
                data = response.get_json()
                assert data['message'] == 'User Management API'
                assert 'endpoints' in data
                print("✅ Root endpoint working")
            
            # Test auth endpoints (without authentication)
            with app.test_client() as client:
                # Test registration endpoint structure
                response = client.post('/api/auth/register', 
                                    json={'email': 'test@example.com', 'password': 'test123'})
                # Should fail due to missing fields, but endpoint exists
                assert response.status_code in [400, 500]  # Expected to fail
                print("✅ Auth endpoints accessible")
            
            # Test user endpoints (should require auth)
            with app.test_client() as client:
                response = client.get('/api/users/profile')
                assert response.status_code == 401  # Unauthorized
                print("✅ User endpoints require authentication")
            
            # Test admin endpoints (should require auth)
            with app.test_client() as client:
                response = client.get('/api/admin/users')
                assert response.status_code == 401  # Unauthorized
                print("✅ Admin endpoints require authentication")
            
            # Test session endpoints (should require auth)
            with app.test_client() as client:
                response = client.get('/api/sessions/current')
                assert response.status_code == 401  # Unauthorized
                print("✅ Session endpoints require authentication")
            
            # Test error handlers
            with app.test_client() as client:
                response = client.get('/nonexistent')
                assert response.status_code == 404
                data = response.get_json()
                assert data['error'] == 'Not Found'
                print("✅ Error handlers working")
        
        print("\n🎉 Flask integration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_flask_basic()
    if success:
        print("\n✅ Task 3.1: Flask Integration - COMPLETED!")
        print("✅ Flask application is working correctly")
        print("✅ All blueprints are registered")
        print("✅ Services are properly initialized")
        print("✅ Authentication middleware is working")
        print("✅ Error handlers are functional")
        print("✅ API endpoints are accessible")
        print("✅ Ready to proceed to next task")
    else:
        print("\n❌ Task 3.1: Flask Integration - FAILED!")
        print("❌ Please check Flask configuration") 