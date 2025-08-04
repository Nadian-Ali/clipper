"""
Unit tests for video processing routes.
Tests video upload, processing status, and clip creation endpoints.
"""

import pytest
import json
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock, mock_open
from flask import Flask
from werkzeug.datastructures import FileStorage
from io import BytesIO
from src.api.video_routes import video_bp
from src.config import TestingConfig


class TestVideoRoutes:
    """Test cases for video processing routes."""
    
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
        
        app.register_blueprint(video_bp, url_prefix='/api/video')
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    @pytest.fixture
    def mock_video_file(self):
        """Create a mock video file for testing."""
        # Create a mock video file content
        video_content = b'fake video content for testing'
        file_storage = FileStorage(
            stream=BytesIO(video_content),
            filename='test_video.mp4',
            content_type='video/mp4'
        )
        return file_storage
    
    @pytest.fixture
    def mock_analysis_data(self):
        """Mock analysis data returned by video processing."""
        return {
            "segments": [
                {
                    "start": 0,
                    "end": 6,
                    "description": "A dog walking in a field with calm background music.",
                    "tags": ["dog", "walking", "nature", "peaceful"],
                    "emotion": ["calm", "content"],
                    "highlight": False
                },
                {
                    "start": 6,
                    "end": 12,
                    "description": "The dog suddenly jumps into a pond and splashes water.",
                    "tags": ["dog", "jump", "water", "fun"],
                    "emotion": ["joyful", "playful"],
                    "highlight": True
                }
            ]
        }
    
    def test_upload_video_success(self, client, mock_video_file, mock_analysis_data, app):
        """Test successful video upload and processing."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename', return_value='test_video.mp4'):
                
                # Mock file operations
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['message'] == 'Video processed successfully'
                assert 'analysis' in data
                assert 'video_info' in data
                
                # Verify analysis data structure
                analysis = json.loads(data['analysis'])
                assert 'segments' in analysis
                assert len(analysis['segments']) == 2
                
                # Verify video info
                video_info = data['video_info']
                assert 'num_frames' in video_info
                assert 'fps' in video_info
                assert 'duration' in video_info
                assert 'height' in video_info
                assert 'width' in video_info
    
    def test_upload_video_no_file(self, client, app):
        """Test video upload without file."""
        with app.app_context():
            response = client.post('/api/video/upload',
                                data={},
                                content_type='multipart/form-data')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['error'] == 'No video file provided'
    
    def test_upload_video_empty_filename(self, client, app):
        """Test video upload with empty filename."""
        with app.app_context():
            # Create file storage with empty filename
            empty_file = FileStorage(
                stream=BytesIO(b'content'),
                filename='',
                content_type='video/mp4'
            )
            
            response = client.post('/api/video/upload',
                                data={'video': empty_file},
                                content_type='multipart/form-data')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['error'] == 'No file selected'
    
    def test_upload_video_invalid_file_type(self, client, app):
        """Test video upload with invalid file type."""
        with app.app_context():
            # Create file storage with invalid extension
            invalid_file = FileStorage(
                stream=BytesIO(b'content'),
                filename='test.txt',
                content_type='text/plain'
            )
            
            response = client.post('/api/video/upload',
                                data={'video': invalid_file},
                                content_type='multipart/form-data')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['error'] == 'Invalid file type'
    
    def test_upload_video_processing_error(self, client, mock_video_file, app):
        """Test video upload when processing fails."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename', return_value='test_video.mp4'):
                
                # Mock file operations to raise an exception
                with patch('builtins.open', side_effect=Exception("Processing failed")):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 500
                data = json.loads(response.data)
                assert data['error'] == 'Video processing failed'
    
    def test_upload_video_supported_formats(self, client, app):
        """Test video upload with all supported formats."""
        supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.webm']
        
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'):
                
                for format_ext in supported_formats:
                    filename = f'test_video{format_ext}'
                    video_file = FileStorage(
                        stream=BytesIO(b'content'),
                        filename=filename,
                        content_type='video/mp4'
                    )
                    
                    with patch('src.api.video_routes.secure_filename', return_value=filename):
                        mock_file = mock_open()
                        with patch('builtins.open', mock_file):
                            response = client.post('/api/video/upload',
                                                data={'video': video_file},
                                                content_type='multipart/form-data')
                            
                            assert response.status_code == 200, f"Failed for format: {format_ext}"
    
    def test_upload_video_unsupported_formats(self, client, app):
        """Test video upload with unsupported formats."""
        unsupported_formats = ['.txt', '.jpg', '.pdf', '.doc', '.zip']
        
        with app.app_context():
            for format_ext in unsupported_formats:
                filename = f'test_file{format_ext}'
                file_storage = FileStorage(
                    stream=BytesIO(b'content'),
                    filename=filename,
                    content_type='application/octet-stream'
                )
                
                response = client.post('/api/video/upload',
                                    data={'video': file_storage},
                                    content_type='multipart/form-data')
                
                assert response.status_code == 400, f"Should fail for format: {format_ext}"
                data = json.loads(response.data)
                assert data['error'] == 'Invalid file type'
    
    def test_upload_video_large_file(self, client, app):
        """Test video upload with large file (simulated)."""
        with app.app_context():
            # Create a large mock file
            large_content = b'x' * (10 * 1024 * 1024)  # 10MB
            large_file = FileStorage(
                stream=BytesIO(large_content),
                filename='large_video.mp4',
                content_type='video/mp4'
            )
            
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename', return_value='large_video.mp4'):
                
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': large_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['message'] == 'Video processed successfully'
    
    def test_upload_video_temp_directory_creation(self, client, mock_video_file, app):
        """Test that temporary directory is created for uploads."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs') as mock_makedirs, \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename', return_value='test_video.mp4'):
                
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                # Verify that makedirs was called to create upload directory
                mock_makedirs.assert_called_once()
                call_args = mock_makedirs.call_args[0]
                assert 'uploads' in call_args[0]
                assert 'test_user' in call_args[0]
    
    def test_upload_video_file_cleanup(self, client, mock_video_file, app):
        """Test that temporary files are cleaned up after processing."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove') as mock_remove, \
                 patch('src.api.video_routes.secure_filename', return_value='test_video.mp4'):
                
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                # Verify that remove was called to clean up the file
                mock_remove.assert_called_once()
                call_args = mock_remove.call_args[0]
                assert 'test_video.mp4' in call_args[0]
    
    def test_upload_video_secure_filename(self, client, mock_video_file, app):
        """Test that secure_filename is used for file naming."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename') as mock_secure_filename:
                
                mock_secure_filename.return_value = 'secure_filename.mp4'
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                # Verify that secure_filename was called
                mock_secure_filename.assert_called_once_with('test_video.mp4')
    
    def test_upload_video_analysis_structure(self, client, mock_video_file, app):
        """Test that the analysis response has the correct structure."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename', return_value='test_video.mp4'):
                
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                
                # Parse the analysis JSON
                analysis = json.loads(data['analysis'])
                
                # Check segments structure
                assert 'segments' in analysis
                assert isinstance(analysis['segments'], list)
                
                for segment in analysis['segments']:
                    assert 'start' in segment
                    assert 'end' in segment
                    assert 'description' in segment
                    assert 'tags' in segment
                    assert 'emotion' in segment
                    assert 'highlight' in segment
                    
                    # Check data types
                    assert isinstance(segment['start'], (int, float))
                    assert isinstance(segment['end'], (int, float))
                    assert isinstance(segment['description'], str)
                    assert isinstance(segment['tags'], list)
                    assert isinstance(segment['emotion'], list)
                    assert isinstance(segment['highlight'], bool)
    
    def test_upload_video_info_structure(self, client, mock_video_file, app):
        """Test that the video info response has the correct structure."""
        with app.app_context():
            with patch('src.api.video_routes.os.makedirs'), \
                 patch('src.api.video_routes.os.remove'), \
                 patch('src.api.video_routes.secure_filename', return_value='test_video.mp4'):
                
                mock_file = mock_open()
                with patch('builtins.open', mock_file):
                    response = client.post('/api/video/upload',
                                        data={'video': mock_video_file},
                                        content_type='multipart/form-data')
                
                assert response.status_code == 200
                data = json.loads(response.data)
                
                # Check video_info structure
                video_info = data['video_info']
                required_fields = ['num_frames', 'fps', 'duration', 'height', 'width']
                
                for field in required_fields:
                    assert field in video_info
                    assert isinstance(video_info[field], (int, float))
                    assert video_info[field] > 0  # All values should be positive
    
    def test_upload_video_extension_validation(self, client, app):
        """Test video upload with different file extensions."""
        test_cases = [
            ('test.mp4', True),
            ('test.avi', True),
            ('test.mov', True),
            ('test.mkv', True),
            ('test.wmv', True),
            ('test.webm', True),
            ('test.txt', False),
            ('test.jpg', False),
            ('test.pdf', False),
            ('test.doc', False),
            ('test.zip', False),
        ]
        
        with app.app_context():
            for filename, should_accept in test_cases:
                file_storage = FileStorage(
                    stream=BytesIO(b'content'),
                    filename=filename,
                    content_type='video/mp4'
                )
                
                with patch('src.api.video_routes.os.makedirs'), \
                     patch('src.api.video_routes.os.remove'), \
                     patch('src.api.video_routes.secure_filename', return_value=filename):
                    
                    mock_file = mock_open()
                    with patch('builtins.open', mock_file):
                        response = client.post('/api/video/upload',
                                            data={'video': file_storage},
                                            content_type='multipart/form-data')
                
                if should_accept:
                    assert response.status_code == 200, f"Should accept {filename}"
                else:
                    assert response.status_code == 400, f"Should reject {filename}"
                    data = json.loads(response.data)
                    assert data['error'] == 'Invalid file type'


class TestVideoRoutesIntegration:
    """Integration tests for video processing routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask application with real services."""
        app = Flask(__name__)
        app.config.from_object(TestingConfig)
        
        # Register blueprint
        app.register_blueprint(video_bp, url_prefix='/api/video')
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()
    
    def test_video_upload_endpoint_exists(self, client):
        """Test that the video upload endpoint is accessible."""
        # Test with a minimal valid request
        video_content = b'fake video content'
        file_storage = FileStorage(
            stream=BytesIO(video_content),
            filename='test.mp4',
            content_type='video/mp4'
        )
        
        with patch('src.api.video_routes.os.makedirs'), \
             patch('src.api.video_routes.os.remove'), \
             patch('src.api.video_routes.secure_filename', return_value='test.mp4'):
            
            mock_file = mock_open()
            with patch('builtins.open', mock_file):
                response = client.post('/api/video/upload',
                                    data={'video': file_storage},
                                    content_type='multipart/form-data')
        
        # Should not return 404 (endpoint exists)
        assert response.status_code != 404
    
    def test_video_upload_response_format(self, client):
        """Test that the video upload response has the expected format."""
        video_content = b'fake video content'
        file_storage = FileStorage(
            stream=BytesIO(video_content),
            filename='test.mp4',
            content_type='video/mp4'
        )
        
        with patch('src.api.video_routes.os.makedirs'), \
             patch('src.api.video_routes.os.remove'), \
             patch('src.api.video_routes.secure_filename', return_value='test.mp4'):
            
            mock_file = mock_open()
            with patch('builtins.open', mock_file):
                response = client.post('/api/video/upload',
                                    data={'video': file_storage},
                                    content_type='multipart/form-data')
        
        if response.status_code == 200:
            data = json.loads(response.data)
            
            # Check required fields
            assert 'message' in data
            assert 'analysis' in data
            assert 'video_info' in data
            
            # Check that analysis is valid JSON
            try:
                analysis = json.loads(data['analysis'])
                assert isinstance(analysis, dict)
                assert 'segments' in analysis
            except json.JSONDecodeError:
                pytest.fail("Analysis field should contain valid JSON")
            
            # Check that video_info is a dict
            assert isinstance(data['video_info'], dict) 