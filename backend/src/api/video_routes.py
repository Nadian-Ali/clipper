from flask import Blueprint, request, jsonify, current_app, g
from werkzeug.utils import secure_filename
import os
import json
import tempfile
# from .middleware import require_auth, rate_limit, validate_input, log_request, handle_errors
from src.logging import get_logger
from src.media_service.Geimini_prompting import GeminiPrompter
from src.media_service.media_objects import VideoObject

logger = get_logger(__name__)
video_bp = Blueprint('video', __name__)

@video_bp.route('/test', methods=['GET'])
def test_video():
    """Test endpoint for video blueprint."""
    return jsonify({'message': 'Video blueprint is working!'}), 200

@video_bp.route('/upload', methods=['POST'])
def upload_video():
    """Upload and process video file."""
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
            
        file = request.files['video']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
            
        # Validate file type
        allowed_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.webm'}
        if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
            return jsonify({'error': 'Invalid file type'}), 400
            
        # Save file temporarily
        filename = secure_filename(file.filename)
        user_id = 'test_user'  # Use test user for now
        upload_dir = f"uploads/{user_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, filename)
        file.save(file_path)
        
        try:
            # Initialize Gemini AI processor with retry capability
            gemini_prompter = GeminiPrompter(max_retries=5)
            gemini_prompter.load_model()
            logger.info("Gemini processor initialized with 5 retries for traffic handling")
            
            # Load the video object
            video_object = VideoObject(file_path)
            video_object.load_media()
            
            # Define the analysis prompt
            analysis_prompt = '''You are a creative assistant helping index personal videos for use in automated video remixing.

I am providing a video file. Please analyze the **visual and audio content over time** and break the video into **logical segments** based on meaningful changes (scene, motion, action, emotion, dialogue, etc.).

Return your output as structured JSON with the following format:

```json
{
  "segments": [
    {
      "start": 0,
      "end": 6,
      "description": "A dog walking in a field with calm background music.",
      "tags": ["dog", "walking", "nature", "peaceful"],
      "emotion": ["calm", "content"],
      "highlight": false
    },
    {
      "start": 6,
      "end": 10,
      "description": "The dog suddenly jumps into a pond and splashes water.",
      "tags": ["dog", "jump", "water", "fun"],
      "emotion": ["joyful", "playful"],
      "highlight": true
    }
  ],
  "transcript": [
    {
      "timestamp": 0,
      "text": "The dog walks in a field with calm background music."
    },
    {
      "timestamp": 6,
      "text": "The dog suddenly jumps into a pond and splashes water."
    }
  ]
}
```'''
            
            # Load the prompt and process the video
            gemini_prompter.load_prompt(analysis_prompt)
            logger.info("Starting AI video analysis...")
            analysis_result = gemini_prompter.prompt_video(video_object)
            
            if analysis_result:
                logger.info(f"AI analysis completed. Result length: {len(analysis_result)}")
                # Parse the JSON response from Gemini
                try:
                    # Clean the response - remove markdown code blocks if present
                    cleaned_result = analysis_result.strip()
                    if cleaned_result.startswith('```json'):
                        cleaned_result = cleaned_result[7:]  # Remove ```json
                    if cleaned_result.endswith('```'):
                        cleaned_result = cleaned_result[:-3]  # Remove ```
                    
                    analysis_data = json.loads(cleaned_result)
                    logger.info("Successfully parsed AI analysis JSON")
                except json.JSONDecodeError as json_error:
                    logger.error(f"JSON parsing error: {json_error}")
                    logger.error(f"Raw AI response: {analysis_result[:500]}...")
                    # If parsing fails, return the raw text
                    analysis_data = {
                        "segments": [],
                        "raw_analysis": analysis_result
                    }
            else:
                logger.error("AI analysis returned None or empty result")
                # Fallback to mock data if AI processing fails
                analysis_data = {
                    "segments": [
                        {
                            "start": 0,
                            "end": 6,
                            "description": "Video analysis failed - using fallback data.",
                            "tags": ["fallback"],
                            "emotion": ["unknown"],
                            "highlight": False
                        }
                    ]
                }
            
            # Get video metadata
            video_info = video_object.video_info or {
                'num_frames': 300,
                'fps': 30,
                'duration': 10,
                'height': 720,
                'width': 1280
            }
            
        except Exception as ai_error:
            logger.error(f"AI processing error: {str(ai_error)}")
            # Fallback to mock data if AI processing fails
            analysis_data = {
                "segments": [
                    {
                        "start": 0,
                        "end": 6,
                        "description": "AI processing failed - using fallback data.",
                        "tags": ["fallback", "error"],
                        "emotion": ["unknown"],
                        "highlight": False
                    }
                ]
            }
            video_info = {
                'num_frames': 300,
                'fps': 30,
                'duration': 10,
                'height': 720,
                'width': 1280
            }
        
        # Clean up temporary file
        os.remove(file_path)
        
        # Transform the data to match frontend expectations
        processing_data = {
            'sceneDescriptions': analysis_data.get('segments', []),
            'transcript': analysis_data.get('transcript', []),
            'duration': video_info.get('duration', 0)
        }
        
        return jsonify({
            'message': 'Video processed successfully',
            'analysis': json.dumps(analysis_data),
            'processing_data': processing_data,  # Frontend-friendly format
            'video_info': video_info
        }), 200
        
    except Exception as e:
        logger.error(f"Video processing error: {str(e)}")
        return jsonify({'error': 'Video processing failed'}), 500


@video_bp.route('/status/<task_id>', methods=['GET'])
def get_processing_status(task_id):
    """Get video processing status."""
    return jsonify({'status': 'completed', 'task_id': task_id}), 200

@video_bp.route('/clips', methods=['POST'])
def create_clip():
    """Create video clip from segments."""
    try:
        data = request.get_json() or {}
        return jsonify({'message': 'Clip creation endpoint - not yet implemented'}), 200
    except Exception as e:
        logger.error(f"Clip creation error: {str(e)}")
        return jsonify({'error': 'Clip creation failed'}), 500

@video_bp.route('/search', methods=['POST'])
def search_video_content():
    """Use LLM to search for content in processed video segments and transcript."""
    try:
        data = request.get_json()
        if not data or 'query' not in data or 'videoData' not in data:
            return jsonify({'error': 'Missing query or video data'}), 400
        
        user_query = data['query']
        video_data = data['videoData']
        
        # Prepare the prompt for LLM
        search_prompt = f"""You are analyzing a video that has been broken down into segments with descriptions and transcript.

Video segments:
{json.dumps(video_data, indent=2)}

User query: "{user_query}"

Find the most relevant segment(s) that match the user's query. Consider:
- Scene descriptions
- Transcript content  
- Tags and emotions

If you find relevant content, respond with: "Segment X (start-end): description"
If no relevant content is found, respond with: "Content not found"

Be specific about which segment and include the time range. Only return the result, no additional text."""

        try:
            # Initialize Gemini AI processor
            gemini_prompter = GeminiPrompter(max_retries=3)
            gemini_prompter.load_model()
            
            # Send text prompt directly
            logger.info("Starting LLM search...")
            search_result = gemini_prompter.prompt_text(search_prompt)
            
            if search_result:
                logger.info(f"Search completed. Result: {search_result}")
                return jsonify({'result': search_result.strip()}), 200
            else:
                logger.error("LLM search returned None or empty result")
                return jsonify({'result': 'Content not found'}), 200
                
        except Exception as ai_error:
            logger.error(f"AI search error: {str(ai_error)}")
            return jsonify({'result': 'Content not found'}), 200
            
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return jsonify({'error': 'Search failed'}), 500