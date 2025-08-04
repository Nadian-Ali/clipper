"""
Integration tests for authentication middleware.

This module tests the authentication middleware functionality including:
- Route protection
- Token validation
- User session management
- Error handling
"""

import pytest
import jwt
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from flask import Flask, request, g

from src.auth_middleware import AuthMiddleware, init_auth_middleware


class TestAuthMiddleware:
    """Test cases for AuthMiddleware class."""
    
    @pytest.fixture
    def app(self):
        """Create a Flask app for testing."""
        app = Flask(__name__)
        app.config['TESTING'] = True
        return app
    
    @pytest.fixture
    def auth_middleware(self):
        """Create an AuthMiddleware instance for testing."""
        with patch('src.auth_middleware.AuthService') as mock_auth_service:
            middleware = AuthMiddleware()
            return middleware
    
    @pytest.fixture
    def mock_auth_service(self):
        """Create a mock AuthService for testing."""
        return Mock()
    
    @pytest.fixture
    def valid_token_payload(self):
        """Create a valid token payload for testing."""
        return {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'type': 'session',
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
    
    @pytest.fixture
    def mock_user_data(self):
        """Create mock user data for testing."""
        return {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'display_name': 'Test User',
            'email_verified': True,
            'status': 'active'
        }
    
    def test_initialization_success(self, auth_middleware):
        """Test successful AuthMiddleware initialization."""
        assert auth_middleware is not None
        assert auth_middleware.auth_service is not None
    
    def test_get_token_from_authorization_header(self, auth_middleware, app):
        """Test token extraction from Authorization header."""
        with app.test_request_context(
            headers={'Authorization': 'Bearer test-token-123'}
        ):
            token = auth_middleware._get_token_from_request()
            assert token == 'test-token-123'
    
    def test_get_token_from_query_param(self, auth_middleware, app):
        """Test token extraction from query parameter."""
        with app.test_request_context('/test?token=query-token-123'):
            token = auth_middleware._get_token_from_request()
            assert token == 'query-token-123'
    
    def test_get_token_from_form_data(self, auth_middleware, app):
        """Test token extraction from form data."""
        with app.test_request_context(
            method='POST',
            data={'token': 'form-token-123'}
        ):
            token = auth_middleware._get_token_from_request()
            assert token == 'form-token-123'
    
    def test_get_token_from_json_body(self, auth_middleware, app):
        """Test token extraction from JSON body."""
        with app.test_request_context(
            method='POST',
            json={'token': 'json-token-123'}
        ):
            token = auth_middleware._get_token_from_request()
            assert token == 'json-token-123'
    
    def test_get_token_no_token_provided(self, auth_middleware, app):
        """Test token extraction when no token is provided."""
        with app.test_request_context('/test'):
            token = auth_middleware._get_token_from_request()
            assert token is None
    
    def test_require_auth_success(self, auth_middleware, app, valid_token_payload, mock_user_data):
        """Test successful authentication requirement."""
        # Mock token verification
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            with patch.object(auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                mock_verify.return_value = valid_token_payload
                mock_get_user.return_value = mock_user_data
                
                @auth_middleware.require_auth
                def protected_route():
                    return {'message': 'success'}
                
                with app.test_request_context(
                    headers={'Authorization': 'Bearer valid-token'}
                ):
                    response = protected_route()
                    assert response['message'] == 'success'
    
    def test_require_auth_no_token(self, auth_middleware, app):
        """Test authentication requirement with no token."""
        @auth_middleware.require_auth
        def protected_route():
            return {'message': 'success'}
        
        with app.test_request_context('/test'):
            response = protected_route()
            assert response[1] == 401  # Unauthorized
            assert 'Authentication required' in response[0].json['error']
    
    def test_require_auth_invalid_token(self, auth_middleware, app):
        """Test authentication requirement with invalid token."""
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            mock_verify.return_value = None
            
            @auth_middleware.require_auth
            def protected_route():
                return {'message': 'success'}
            
            with app.test_request_context(
                headers={'Authorization': 'Bearer invalid-token'}
            ):
                response = protected_route()
                assert response[1] == 401  # Unauthorized
                assert 'Invalid token' in response[0].json['error']
    
    def test_require_auth_wrong_token_type(self, auth_middleware, app):
        """Test authentication requirement with wrong token type."""
        wrong_type_payload = {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'type': 'email_verification',  # Wrong type
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }
        
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            mock_verify.return_value = wrong_type_payload
            
            @auth_middleware.require_auth
            def protected_route():
                return {'message': 'success'}
            
            with app.test_request_context(
                headers={'Authorization': 'Bearer wrong-type-token'}
            ):
                response = protected_route()
                assert response[1] == 401  # Unauthorized
                assert 'Invalid token type' in response[0].json['error']
    
    def test_require_auth_user_not_found(self, auth_middleware, app, valid_token_payload):
        """Test authentication requirement when user not found."""
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            with patch.object(auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                mock_verify.return_value = valid_token_payload
                mock_get_user.return_value = None
                
                @auth_middleware.require_auth
                def protected_route():
                    return {'message': 'success'}
                
                with app.test_request_context(
                    headers={'Authorization': 'Bearer valid-token'}
                ):
                    response = protected_route()
                    assert response[1] == 401  # Unauthorized
                    assert 'User not found' in response[0].json['error']
    
    def test_require_auth_disabled_user(self, auth_middleware, app, valid_token_payload):
        """Test authentication requirement with disabled user."""
        disabled_user_data = {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'status': 'disabled'
        }
        
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            with patch.object(auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                mock_verify.return_value = valid_token_payload
                mock_get_user.return_value = disabled_user_data
                
                @auth_middleware.require_auth
                def protected_route():
                    return {'message': 'success'}
                
                with app.test_request_context(
                    headers={'Authorization': 'Bearer valid-token'}
                ):
                    response = protected_route()
                    assert response[1] == 403  # Forbidden
                    assert 'Account disabled' in response[0].json['error']
    
    def test_require_email_verified_success(self, auth_middleware, app, valid_token_payload, mock_user_data):
        """Test successful email verification requirement."""
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            with patch.object(auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                mock_verify.return_value = valid_token_payload
                mock_get_user.return_value = mock_user_data
                
                @auth_middleware.require_email_verified
                def protected_route():
                    return {'message': 'success'}
                
                with app.test_request_context(
                    headers={'Authorization': 'Bearer valid-token'}
                ):
                    response = protected_route()
                    assert response['message'] == 'success'
    
    def test_require_email_verified_unverified_email(self, auth_middleware, app, valid_token_payload):
        """Test email verification requirement with unverified email."""
        unverified_user_data = {
            'uid': 'test_uid_123',
            'email': 'test@example.com',
            'email_verified': False,
            'status': 'active'
        }
        
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            with patch.object(auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                mock_verify.return_value = valid_token_payload
                mock_get_user.return_value = unverified_user_data
                
                @auth_middleware.require_email_verified
                def protected_route():
                    return {'message': 'success'}
                
                with app.test_request_context(
                    headers={'Authorization': 'Bearer valid-token'}
                ):
                    response = protected_route()
                    assert response[1] == 403  # Forbidden
                    assert 'Email verification required' in response[0].json['error']
    
    def test_optional_auth_with_token(self, auth_middleware, app, valid_token_payload, mock_user_data):
        """Test optional authentication with valid token."""
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            with patch.object(auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                mock_verify.return_value = valid_token_payload
                mock_get_user.return_value = mock_user_data
                
                @auth_middleware.optional_auth
                def optional_route():
                    return {'message': 'success', 'user': g.current_user}
                
                with app.test_request_context(
                    headers={'Authorization': 'Bearer valid-token'}
                ):
                    response = optional_route()
                    assert response['message'] == 'success'
                    assert response['user'] == mock_user_data
                    assert g.current_user == mock_user_data
                    assert g.current_user_id == 'test_uid_123'
                    assert g.current_user_email == 'test@example.com'
    
    def test_optional_auth_without_token(self, auth_middleware, app):
        """Test optional authentication without token."""
        @auth_middleware.optional_auth
        def optional_route():
            return {'message': 'success', 'user': getattr(g, 'current_user', None)}
        
        with app.test_request_context('/test'):
            response = optional_route()
            assert response['message'] == 'success'
            assert response['user'] is None
            assert not hasattr(g, 'current_user')
    
    def test_optional_auth_invalid_token(self, auth_middleware, app):
        """Test optional authentication with invalid token."""
        with patch.object(auth_middleware.auth_service, 'verify_token') as mock_verify:
            mock_verify.return_value = None
            
            @auth_middleware.optional_auth
            def optional_route():
                return {'message': 'success', 'user': getattr(g, 'current_user', None)}
            
            with app.test_request_context(
                headers={'Authorization': 'Bearer invalid-token'}
            ):
                response = optional_route()
                assert response['message'] == 'success'
                assert response['user'] is None
                assert not hasattr(g, 'current_user')
    
    def test_get_current_user_authenticated(self, auth_middleware, app, mock_user_data):
        """Test getting current user when authenticated."""
        with app.test_request_context():
            g.current_user = mock_user_data
            user = auth_middleware.get_current_user()
            assert user == mock_user_data
    
    def test_get_current_user_not_authenticated(self, auth_middleware, app):
        """Test getting current user when not authenticated."""
        with app.test_request_context():
            user = auth_middleware.get_current_user()
            assert user is None
    
    def test_get_current_user_id_authenticated(self, auth_middleware, app):
        """Test getting current user ID when authenticated."""
        with app.test_request_context():
            g.current_user_id = 'test_uid_123'
            user_id = auth_middleware.get_current_user_id()
            assert user_id == 'test_uid_123'
    
    def test_get_current_user_email_authenticated(self, auth_middleware, app):
        """Test getting current user email when authenticated."""
        with app.test_request_context():
            g.current_user_email = 'test@example.com'
            user_email = auth_middleware.get_current_user_email()
            assert user_email == 'test@example.com'
    
    def test_is_authenticated_true(self, auth_middleware, app, mock_user_data):
        """Test is_authenticated when user is authenticated."""
        with app.test_request_context():
            g.current_user = mock_user_data
            assert auth_middleware.is_authenticated() is True
    
    def test_is_authenticated_false(self, auth_middleware, app):
        """Test is_authenticated when user is not authenticated."""
        with app.test_request_context():
            assert auth_middleware.is_authenticated() is False
    
    def test_is_email_verified_true(self, auth_middleware, app):
        """Test is_email_verified when email is verified."""
        with app.test_request_context():
            g.current_user = {'email_verified': True}
            assert auth_middleware.is_email_verified() is True
    
    def test_is_email_verified_false(self, auth_middleware, app):
        """Test is_email_verified when email is not verified."""
        with app.test_request_context():
            g.current_user = {'email_verified': False}
            assert auth_middleware.is_email_verified() is False
    
    def test_is_email_verified_no_user(self, auth_middleware, app):
        """Test is_email_verified when no user is authenticated."""
        with app.test_request_context():
            assert auth_middleware.is_email_verified() is False


class TestAuthMiddlewareIntegration:
    """Integration tests for AuthMiddleware with Flask app."""
    
    @pytest.fixture
    def app(self):
        """Create a Flask app with auth middleware for testing."""
        app = Flask(__name__)
        app.config['TESTING'] = True
        
        # Initialize auth middleware
        init_auth_middleware(app)
        
        return app
    
    def test_init_auth_middleware(self, app):
        """Test auth middleware initialization."""
        assert hasattr(app, 'auth_middleware')
        assert hasattr(app, 'require_auth')
        assert hasattr(app, 'require_email_verified')
        assert hasattr(app, 'optional_auth')
        assert hasattr(app, 'get_current_user')
        assert hasattr(app, 'get_current_user_id')
        assert hasattr(app, 'get_current_user_email')
        assert hasattr(app, 'is_authenticated')
        assert hasattr(app, 'is_email_verified')
    
    def test_protected_route_with_auth(self, app):
        """Test protected route with authentication."""
        @app.route('/protected')
        @app.require_auth
        def protected_route():
            return {'message': 'success', 'user_id': app.get_current_user_id()}
        
        with app.test_client() as client:
            # Mock the auth service to return a valid user
            with patch.object(app.auth_middleware.auth_service, 'verify_token') as mock_verify:
                with patch.object(app.auth_middleware.auth_service.user_service, 'get_user') as mock_get_user:
                    mock_verify.return_value = {
                        'uid': 'test_uid_123',
                        'email': 'test@example.com',
                        'type': 'session'
                    }
                    mock_get_user.return_value = {
                        'uid': 'test_uid_123',
                        'email': 'test@example.com',
                        'status': 'active'
                    }
                    
                    response = client.get('/protected', headers={'Authorization': 'Bearer valid-token'})
                    assert response.status_code == 200
                    data = response.get_json()
                    assert data['message'] == 'success'
                    assert data['user_id'] == 'test_uid_123'
    
    def test_protected_route_without_auth(self, app):
        """Test protected route without authentication."""
        @app.route('/protected')
        @app.require_auth
        def protected_route():
            return {'message': 'success'}
        
        with app.test_client() as client:
            response = client.get('/protected')
            assert response.status_code == 401
            data = response.get_json()
            assert 'Authentication required' in data['error']


if __name__ == "__main__":
    pytest.main([__file__]) 