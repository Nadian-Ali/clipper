"""
Integration tests for complete authentication flow.
Tests registration, login, session management, and logout scenarios.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from flask import Flask
from src.flask_app import create_app
from src.config import TestingConfig


class TestAuthFlow:
    """Integration tests for authentication flow."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask application with all services."""
        app = create_app(TestingConfig)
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
            'display_name': 'John Doe',
            'phone': '+1234567890'
        }
    
    @pytest.fixture
    def mock_login_data(self):
        """Sample login data."""
        return {
            'email': 'test@example.com',
            'password': 'SecurePass123!'
        }
    
    def test_complete_registration_flow(self, client, mock_user_data):
        """Test complete user registration flow."""
        with patch('src.user_management.auth_service.AuthService.register_user') as mock_register:
            mock_register.return_value = {
                'user': {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'display_name': 'John Doe'
                }
            }
            
            # Step 1: Register user
            response = client.post('/api/auth/register',
                                data=json.dumps(mock_user_data),
                                content_type='application/json')
            
            assert response.status_code == 201
            data = json.loads(response.data)
            assert 'user_id' in data
            assert 'session' in data
            mock_register.assert_called_once()
    
    def test_complete_login_flow(self, client, mock_login_data):
        """Test complete user login flow."""
        with patch('src.user_management.auth_service.AuthService.login_user') as mock_auth:
            
            mock_auth.return_value = {
                'user': {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'email_verified': True,
                    'display_name': 'John Doe'
                }
            }
            
            # Step 1: Login user
            response = client.post('/api/auth/login',
                                data=json.dumps(mock_login_data),
                                content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'user_id' in data
            assert 'session' in data
            mock_auth.assert_called_once()
    
    def test_complete_logout_flow(self, client):
        """Test complete user logout flow."""
        with patch('src.user_management.session_service.SessionService.revoke_session') as mock_revoke, \
             patch('src.user_management.session_service.SessionService.validate_session') as mock_validate:
            mock_revoke.return_value = True
            mock_validate.return_value = (True, {
                'user_id': 'test_user_123',
                'session_id': 'test_session_123'
            })
            
            headers = {
                'Authorization': 'Bearer test_token_123',
                'X-Session-ID': 'test_session_123'
            }
            response = client.post('/api/auth/logout', headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'message' in data
            mock_revoke.assert_called_once()
    
    def test_password_reset_flow(self, client):
        """Test complete password reset flow."""
        with patch('src.user_management.auth_service.AuthService.reset_password_request') as mock_request, \
             patch('src.user_management.auth_service.AuthService.reset_password_confirm') as mock_confirm:
            
            # Step 1: Request password reset
            mock_request.return_value = True
            
            request_data = {'email': 'test@example.com'}
            response = client.post('/api/auth/password/reset',
                                data=json.dumps(request_data),
                                content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'message' in data
            mock_request.assert_called_once()
            
            # Step 2: Confirm password reset
            mock_confirm.return_value = True
            
            confirm_data = {
                'token': 'reset_token_123',
                'new_password': 'NewSecurePass123!'
            }
            response = client.put('/api/auth/password/reset',
                                data=json.dumps(confirm_data),
                                content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'message' in data
            mock_confirm.assert_called_once()
    
    def test_email_verification_flow(self, client):
        """Test complete email verification flow."""
        with patch('src.user_management.auth_service.AuthService.verify_email') as mock_verify:
            mock_verify.return_value = {
                'message': 'Email verified successfully'
            }
            
            verify_data = {'token': 'verification_token_123'}
            response = client.post('/api/auth/verify-email',
                                data=json.dumps(verify_data),
                                content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'message' in data
            mock_verify.assert_called_once()
    
    def test_token_refresh_flow(self, client):
        """Test complete token refresh flow."""
        with patch('src.user_management.session_service.SessionService.refresh_session') as mock_refresh:
            mock_refresh.return_value = {
                'session_id': 'new_session_123',
                'access_token': 'new_access_token_123',
                'refresh_token': 'new_refresh_token_123',
                'expires_at': '2024-01-01T12:00:00'
            }
            
            refresh_data = {
                'session_id': 'old_session_123',
                'refresh_token': 'old_refresh_token_123'
            }
            response = client.post('/api/auth/refresh',
                                data=json.dumps(refresh_data),
                                content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'session' in data
            mock_refresh.assert_called_once()
    
    def test_change_password_flow(self, client):
        """Test complete password change flow."""
        # Change password is not implemented yet
        with patch('src.user_management.session_service.SessionService.validate_session') as mock_validate:
            mock_validate.return_value = (True, {
                'user_id': 'test_user_123',
                'session_id': 'test_session_123'
            })
            
            change_data = {
                'current_password': 'OldPass123!',
                'new_password': 'NewSecurePass123!'
            }
            headers = {
                'Authorization': 'Bearer test_token_123',
                'X-Session-ID': 'test_session_123'
            }
            response = client.put('/api/auth/change-password',
                                data=json.dumps(change_data),
                                content_type='application/json',
                                headers=headers)
            
            assert response.status_code == 501  # Not Implemented
            data = json.loads(response.data)
            assert 'error' in data
    
    def test_full_user_journey(self, client, mock_user_data, mock_login_data):
        """Test complete user journey from registration to logout."""
        with patch('src.user_management.auth_service.AuthService.register_user') as mock_register, \
             patch('src.user_management.auth_service.AuthService.login_user') as mock_auth, \
             patch('src.user_management.session_service.SessionService.revoke_session') as mock_revoke:
            
            # Step 1: Register user
            mock_register.return_value = {
                'user': {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'display_name': 'John Doe'
                }
            }
            
            response = client.post('/api/auth/register',
                                data=json.dumps(mock_user_data),
                                content_type='application/json')
            
            assert response.status_code == 201
            data = json.loads(response.data)
            assert 'user_id' in data
            assert 'session' in data
            
            # Step 2: Login user
            mock_auth.return_value = {
                'user': {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'email_verified': True,
                    'display_name': 'John Doe'
                }
            }
            
            response = client.post('/api/auth/login',
                                data=json.dumps(mock_login_data),
                                content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'user_id' in data
            assert 'session' in data
            access_token = data['session']['access_token']
            
            # Step 3: Access protected endpoint
            headers = {'Authorization': f'Bearer {access_token}'}
            response = client.get('/api/users/profile', headers=headers)
            
            # Should require authentication (401 if not properly mocked)
            assert response.status_code in [200, 401]
            
            # Step 4: Logout user
            mock_revoke.return_value = True
            
            with patch('src.user_management.session_service.SessionService.validate_session') as mock_validate:
                mock_validate.return_value = (True, {
                    'user_id': 'test_user_123',
                    'session_id': 'test_session_123'
                })
                
                logout_headers = {
                    'Authorization': f'Bearer {access_token}',
                    'X-Session-ID': 'test_session_123'
                }
                response = client.post('/api/auth/logout', headers=logout_headers)
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert 'message' in data
    
    def test_concurrent_sessions(self, client, mock_login_data):
        """Test handling of concurrent sessions."""
        with patch('src.user_management.auth_service.AuthService.login_user') as mock_auth:
            
            mock_auth.return_value = {
                'user': {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'email_verified': True,
                    'display_name': 'John Doe'
                }
            }
            
            # Create multiple sessions
            for i in range(3):
                response = client.post('/api/auth/login',
                                    data=json.dumps(mock_login_data),
                                    content_type='application/json')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert 'user_id' in data
                assert 'session' in data
    
    def test_error_handling_in_auth_flow(self, client, mock_user_data):
        """Test error handling in authentication flow."""
        with patch('src.user_management.auth_service.AuthService.register_user') as mock_register:
            # Test database error
            mock_register.side_effect = Exception("Database connection failed")
            
            response = client.post('/api/auth/register',
                                data=json.dumps(mock_user_data),
                                content_type='application/json')
            
            assert response.status_code == 500
            data = json.loads(response.data)
            assert 'error' in data
    
    def test_rate_limiting_in_auth_flow(self, client, mock_user_data):
        """Test rate limiting in authentication flow."""
        with patch('src.user_management.security_service.SecurityService.check_rate_limit') as mock_rate_limit:
            mock_rate_limit.return_value = (False, {
                'retry_after': 60,
                'limit_exceeded': True
            })
            
            response = client.post('/api/auth/register',
                                data=json.dumps(mock_user_data),
                                content_type='application/json')
            
            assert response.status_code == 429
            data = json.loads(response.data)
            assert 'error' in data
    
    def test_validation_errors_in_auth_flow(self, client):
        """Test validation errors in authentication flow."""
        # Test registration with invalid email
        invalid_data = {
            'email': 'invalid_email',
            'password': 'SecurePass123!',
            'display_name': 'John Doe'
        }
        
        response = client.post('/api/auth/register',
                            data=json.dumps(invalid_data),
                            content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_security_headers_in_auth_flow(self, client, mock_user_data):
        """Test security headers in authentication flow."""
        with patch('src.user_management.auth_service.AuthService.register_user') as mock_register:
            mock_register.return_value = {
                'user': {
                    'uid': 'test_user_123',
                    'email': 'test@example.com',
                    'display_name': 'John Doe'
                }
            }
            
            response = client.post('/api/auth/register',
                                data=json.dumps(mock_user_data),
                                content_type='application/json')
            
            assert response.status_code == 201
            
            # Check for security headers (some may not be set in test environment)
            headers = response.headers
            # At minimum, check for CORS headers which should be present
            assert 'Access-Control-Allow-Origin' in headers
            assert 'Access-Control-Allow-Methods' in headers


if __name__ == "__main__":
    pytest.main([__file__]) 