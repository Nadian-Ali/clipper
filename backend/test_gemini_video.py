#!/usr/bin/env python3
"""
Test script to debug Gemini video processing.
"""

import os
import sys
import json
sys.path.append('src')

from src.media_service.Geimini_prompting import GeminiPrompter
from src.media_service.media_objects import VideoObject

def test_gemini_video_processing():
    """Test Gemini video processing with a real video file."""
    print("🧪 Testing Gemini Video Processing...")
    
    # Video file path
    video_path = r"C:\Users\ALI.NADIAN\Documents\Datasets\OCR_assets\0bea0f7d-4089-41dc-8ffd-442fed14cdb4.mp4"
    
    try:
        # Check if file exists
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return False
            
        print(f"✅ Video file found: {video_path}")
        
        # Initialize Gemini
        print("🔧 Initializing Gemini...")
        gemini = GeminiPrompter(api_key=os.environ.get('GEMINI_API_KEY'))
        gemini.load_model()
        print("✅ Gemini initialized")
        
        # Load video
        print("📹 Loading video...")
        video_object = VideoObject(video_path)
        video_object.load_media()
        print(f"✅ Video loaded: {len(video_object.video_data)} bytes")
        
        # Define prompt
        prompt = '''Analyze this video and describe what you see in JSON format:

```json
{
  "segments": [
    {
      "start": 0,
      "end": 10,
      "description": "Brief description of what happens",
      "tags": ["tag1", "tag2"],
      "emotion": ["emotion1"],
      "highlight": false
    }
  ]
}
```'''
        
        gemini.load_prompt(prompt)
        print("✅ Prompt loaded")
        
        # Process video
        print("🤖 Processing video with Gemini...")
        result = gemini.prompt_video(video_object)
        
        if result:
            print(f"✅ Got result: {len(result)} characters")
            print(f"📄 Result preview: {result[:200]}...")
            
            # Try to parse JSON
            try:
                parsed = json.loads(result)
                print("✅ Successfully parsed JSON response")
                print(f"📊 Segments found: {len(parsed.get('segments', []))}")
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing failed: {e}")
                print(f"📄 Raw response: {result}")
        else:
            print("❌ No result returned from Gemini")
            
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_gemini_video_processing()
    if success:
        print("\n🎉 Video processing test completed!")
    else:
        print("\n💥 Video processing test failed!")
        sys.exit(1) 