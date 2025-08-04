"""
Unit tests for authentication routes.
Tests registration, login, logout, password reset, email verification, and token refresh.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from flask import Flask
from src.api.auth_routes import auth_bp
from src.config import TestingConfig


class TestAuthRoutes:
    """Test cases for authentication routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask application."""
        app = Flask(__name__)
        app.config.from_object(TestingConfig)
        
        # Mock services
        app.user_service = Mock()
        app.session_service = Mock()
        app.security_service = Mock()
        app.rbac_service = Mock()
        
        app.register_blueprint(auth_bp, url_prefix='/api/auth')
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    @pytest.fixture
    def mock_user_data(self):
        """Sample user registration data."""
        return {
            'email': 'test@example.com',
            'password': 'SecurePass123!',
            'first_name': 'John',
            'last_name': 'Doe',
            'phone': '+1234567890'
        }
    
    @pytest.fixture
    def mock_login_data(self):
        """Sample login data."""
        return {
            'email': 'test@example.com',
            'password': 'SecurePass123!'
        }
    
    def test_register_success(self, client, mock_user_data, app):
        """Test successful user registration."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.user_service.register_user.return_value = {
                    'success': True,
                    'user_id': 'test_user_123',
                    'message': 'User registered successfully'
                }
                mock_app.security_service.validate_input.return_value = (True, [])
                mock_app.security_service.validate_email.return_value = (True, [])
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                response = client.post('/api/auth/register', 
                                    data=json.dumps(mock_user_data),
                                    content_type='application/json')
                
                assert response.status_code == 201
                data = json.loads(response.data)
                assert data['success'] is True
                assert 'user_id' in data
                mock_app.user_service.register_user.assert_called_once()
    
    def test_register_validation_error(self, client, mock_user_data, app):
        """Test registration with validation errors."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.security_service.validate_input.return_value = (False, ['Invalid email format'])
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                response = client.post('/api/auth/register',
                                    data=json.dumps(mock_user_data),
                                    content_type='application/json')
                
                assert response.status_code == 400
                data = json.loads(response.data)
                assert data['success'] is False
                assert 'Invalid email format' in data['errors']
    
    def test_register_user_service_error(self, client, mock_user_data, app):
        """Test registration when user service fails."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.security_service.validate_input.return_value = (True, [])
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                mock_app.user_service.register_user.side_effect = Exception("Database error")
                
                response = client.post('/api/auth/register',
                                    data=json.dumps(mock_user_data),
                                    content_type='application/json')
                
                assert response.status_code == 500
                data = json.loads(response.data)
                assert data['success'] is False
    
    def test_login_success(self, client, mock_login_data, app):
        """Test successful user login."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_user = {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'email_verified': True,
                    'display_name': 'John Doe'
                }
                mock_app.user_service.authenticate_user.return_value = (True, mock_user)
                mock_app.session_service.create_session.return_value = {
                    'access_token': 'test_access_token',
                    'refresh_token': 'test_refresh_token',
                    'expires_in': 3600
                }
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                response = client.post('/api/auth/login',
                                    data=json.dumps(mock_login_data),
                                    content_type='application/json')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert 'access_token' in data
                assert 'refresh_token' in data
                mock_app.user_service.authenticate_user.assert_called_once()
    
    def test_login_invalid_credentials(self, client, mock_login_data, app):
        """Test login with invalid credentials."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.user_service.authenticate_user.return_value = (False, None)
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                response = client.post('/api/auth/login',
                                    data=json.dumps(mock_login_data),
                                    content_type='application/json')
                
                assert response.status_code == 401
                data = json.loads(response.data)
                assert data['success'] is False
                assert 'Invalid credentials' in data['message']
    
    def test_logout_success(self, client, app):
        """Test successful logout."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.session_service.revoke_session.return_value = True
                
                headers = {'Authorization': 'Bearer test_token'}
                response = client.post('/api/auth/logout', headers=headers)
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                mock_app.session_service.revoke_session.assert_called_once()
    
    def test_logout_no_token(self, client, app):
        """Test logout without authentication token."""
        with app.app_context():
            response = client.post('/api/auth/logout')
            
            assert response.status_code == 401
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_password_reset_request_success(self, client, app):
        """Test successful password reset request."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.user_service.request_password_reset.return_value = {
                    'success': True,
                    'message': 'Password reset email sent'
                }
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                data = {'email': 'test@example.com'}
                response = client.post('/api/auth/password-reset',
                                    data=json.dumps(data),
                                    content_type='application/json')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                mock_app.user_service.request_password_reset.assert_called_once()
    
    def test_password_reset_confirm_success(self, client, app):
        """Test successful password reset confirmation."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.user_service.confirm_password_reset.return_value = {
                    'success': True,
                    'message': 'Password reset successfully'
                }
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                data = {
                    'token': 'reset_token_123',
                    'new_password': 'NewSecurePass123!'
                }
                response = client.post('/api/auth/password-reset/confirm',
                                    data=json.dumps(data),
                                    content_type='application/json')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                mock_app.user_service.confirm_password_reset.assert_called_once()
    
    def test_email_verification_success(self, client, app):
        """Test successful email verification."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.user_service.verify_email.return_value = {
                    'success': True,
                    'message': 'Email verified successfully'
                }
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                data = {'token': 'verification_token_123'}
                response = client.post('/api/auth/verify-email',
                                    data=json.dumps(data),
                                    content_type='application/json')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                mock_app.user_service.verify_email.assert_called_once()
    
    def test_token_refresh_success(self, client, app):
        """Test successful token refresh."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.session_service.refresh_token.return_value = {
                    'access_token': 'new_access_token',
                    'refresh_token': 'new_refresh_token',
                    'expires_in': 3600
                }
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                data = {'refresh_token': 'old_refresh_token'}
                response = client.post('/api/auth/refresh',
                                    data=json.dumps(data),
                                    content_type='application/json')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert 'access_token' in data
                mock_app.session_service.refresh_token.assert_called_once()
    
    def test_change_password_success(self, client, app):
        """Test successful password change."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.user_service.change_password.return_value = {
                    'success': True,
                    'message': 'Password changed successfully'
                }
                mock_app.security_service.check_rate_limit.return_value = (True, {})
                
                data = {
                    'current_password': 'OldPass123!',
                    'new_password': 'NewSecurePass123!'
                }
                headers = {'Authorization': 'Bearer test_token'}
                response = client.post('/api/auth/change-password',
                                    data=json.dumps(data),
                                    content_type='application/json',
                                    headers=headers)
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                mock_app.user_service.change_password.assert_called_once()
    
    def test_missing_required_fields(self, client, app):
        """Test registration with missing required fields."""
        with app.app_context():
            incomplete_data = {
                'email': 'test@example.com'
                # Missing password, first_name, last_name
            }
            
            response = client.post('/api/auth/register',
                                data=json.dumps(incomplete_data),
                                content_type='application/json')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_invalid_json(self, client, app):
        """Test request with invalid JSON."""
        with app.app_context():
            response = client.post('/api/auth/register',
                                data='invalid json',
                                content_type='application/json')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_rate_limiting(self, client, mock_user_data, app):
        """Test rate limiting on registration endpoint."""
        with app.app_context():
            with patch('src.api.auth_routes.current_app') as mock_app:
                mock_app.security_service.check_rate_limit.return_value = (False, {
                    'retry_after': 60,
                    'limit_exceeded': True
                })
                
                response = client.post('/api/auth/register',
                                    data=json.dumps(mock_user_data),
                                    content_type='application/json')
                
                assert response.status_code == 429
                data = json.loads(response.data)
                assert data['success'] is False
                assert 'rate limit' in data['message'].lower()


if __name__ == "__main__":
    pytest.main([__file__]) 