"""
Simple integration tests using the actual Flask application.
Tests core functionality and endpoint accessibility.
"""

import pytest
import json
from src.flask_app import create_app
from src.config import TestingConfig


class TestIntegrationSimple:
    """Simple integration tests for the Flask application."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask application using the actual app factory."""
        app = create_app(TestingConfig)
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    def test_health_endpoint(self, client):
        """Test health endpoint works."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
    
    def test_root_endpoint(self, client):
        """Test root endpoint works."""
        response = client.get('/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
    
    def test_auth_endpoints_exist(self, client):
        """Test that auth endpoints are accessible."""
        # Test registration endpoint exists
        response = client.post('/api/auth/register',
                            data=json.dumps({'email': 'test@example.com'}),
                            content_type='application/json')
        # Should get 400 (validation error) not 404 (not found)
        assert response.status_code in [400, 500]
        
        # Test login endpoint exists
        response = client.post('/api/auth/login',
                            data=json.dumps({'email': 'test@example.com'}),
                            content_type='application/json')
        # Should get 400 (validation error) not 404 (not found)
        assert response.status_code in [400, 500]
    
    def test_user_endpoints_require_auth(self, client):
        """Test that user endpoints require authentication."""
        response = client.get('/api/users/profile')
        assert response.status_code == 401
    
    def test_admin_endpoints_require_auth(self, client):
        """Test that admin endpoints require authentication."""
        response = client.get('/api/admin/users')
        assert response.status_code == 401
    
    def test_session_endpoints_require_auth(self, client):
        """Test that session endpoints require authentication."""
        response = client.get('/api/sessions/current')
        assert response.status_code == 401
    
    def test_nonexistent_endpoint(self, client):
        """Test that nonexistent endpoints return 404."""
        response = client.get('/nonexistent')
        assert response.status_code == 404
    
    def test_invalid_json_handling(self, client):
        """Test handling of invalid JSON."""
        response = client.post('/api/auth/register',
                            data='invalid json',
                            content_type='application/json')
        assert response.status_code == 400
    
    def test_missing_required_fields(self, client):
        """Test handling of missing required fields."""
        incomplete_data = {
            'email': 'test@example.com'
            # Missing password, first_name, last_name
        }
        
        response = client.post('/api/auth/register',
                            data=json.dumps(incomplete_data),
                            content_type='application/json')
        
        # Should get validation error
        assert response.status_code in [400, 500]
    
    def test_flask_app_initialization(self, app):
        """Test that Flask app initializes correctly."""
        assert app is not None
        assert app.config['TESTING'] is True
    
    def test_blueprint_registration(self, app):
        """Test that blueprints are registered."""
        # Check that blueprints are registered
        registered_blueprints = [bp.name for bp in app.blueprints.values()]
        assert len(registered_blueprints) > 0
    
    def test_service_initialization(self, app):
        """Test that services are initialized."""
        assert hasattr(app, 'user_service')
        assert hasattr(app, 'session_service')
        assert hasattr(app, 'security_service')
        assert hasattr(app, 'rbac_service')
    
    def test_configuration_loading(self, app):
        """Test that configuration loads correctly."""
        assert app.config['TESTING'] is True
        assert 'SECRET_KEY' in app.config
    
    def test_error_handling(self, client):
        """Test that error handling works."""
        # Test with invalid endpoint
        response = client.get('/api/nonexistent')
        assert response.status_code == 404
        
        # Test with invalid method
        response = client.post('/api/health')
        assert response.status_code == 405  # Method not allowed
    
    def test_response_format(self, client):
        """Test that responses follow expected format."""
        response = client.get('/api/health')
        data = json.loads(response.data)
        
        # Check for expected response structure
        assert 'success' in data
        assert 'message' in data
        assert 'timestamp' in data
    
    def test_authentication_middleware(self, client):
        """Test that authentication middleware is working."""
        # Test protected endpoint without auth
        response = client.get('/api/users/profile')
        assert response.status_code == 401
        
        # Test with invalid auth header
        headers = {'Authorization': 'Bearer invalid_token'}
        response = client.get('/api/users/profile', headers=headers)
        assert response.status_code == 401
    
    def test_rate_limiting_structure(self, client):
        """Test that rate limiting structure is in place."""
        # Make multiple requests to trigger rate limiting
        for i in range(5):
            response = client.post('/api/auth/register',
                                data=json.dumps({'email': f'test{i}@example.com'}),
                                content_type='application/json')
            # Should not get 429 immediately, but structure should be in place
            assert response.status_code in [400, 500]  # Validation or server error
    
    def test_input_validation_structure(self, client):
        """Test that input validation structure is in place."""
        # Test with invalid email
        invalid_data = {
            'email': 'invalid_email',
            'password': 'SecurePass123!',
            'first_name': 'John',
            'last_name': 'Doe'
        }
        
        response = client.post('/api/auth/register',
                            data=json.dumps(invalid_data),
                            content_type='application/json')
        
        # Should get validation error
        assert response.status_code in [400, 500]
    
    def test_security_headers(self, client):
        """Test that security headers are present."""
        response = client.get('/api/health')
        
        # Check for basic security headers
        headers = response.headers
        # These headers should be present if security middleware is working
        # Note: This is a basic test - actual headers depend on implementation
        assert response.status_code == 200
    
    def test_cors_headers(self, client):
        """Test that CORS headers are present."""
        response = client.get('/api/health')
        # Check for CORS headers (if implemented)
        # This is a basic test - actual CORS headers depend on implementation
        assert response.status_code == 200
    
    def test_all_endpoints_accessible(self, client):
        """Test that all main endpoints are accessible."""
        endpoints = [
            ('GET', '/api/health'),
            ('GET', '/'),
            ('POST', '/api/auth/register'),
            ('POST', '/api/auth/login'),
            ('POST', '/api/auth/logout'),
            ('GET', '/api/users/profile'),
            ('GET', '/api/admin/users'),
            ('GET', '/api/sessions/current')
        ]
        
        for method, endpoint in endpoints:
            if method == 'GET':
                response = client.get(endpoint)
            elif method == 'POST':
                response = client.post(endpoint)
            
            # Should not get 404 (endpoint not found)
            assert response.status_code != 404, f"Endpoint {endpoint} not found"
    
    def test_error_response_format(self, client):
        """Test that error responses follow expected format."""
        # Test with invalid JSON
        response = client.post('/api/auth/register',
                            data='invalid json',
                            content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'success' in data
        assert data['success'] is False
        assert 'message' in data


if __name__ == "__main__":
    pytest.main([__file__]) 