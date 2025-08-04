from src.media_service.media_objects import VideoObject, ImageObject
import google.generativeai as genai
import os
import time
import random


class GeminiPrompter:
    def __init__(self, model_name="gemini-2.5-pro", api_key=None, max_retries=5):
        self.model_name = model_name
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        self.max_retries = max_retries
        print(f"Initializing Gemini with model: {self.model_name}, max retries: {self.max_retries}")
        
        # Configure the API key
        genai.configure(api_key=self.api_key)
        self.model = None

    def load_model(self):
        try:
            self.model = genai.GenerativeModel(self.model_name)
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
        finally:
            if self.model:
                print(f"Model loaded successfully")
            else:
                print(f"Model not loaded")

    
    def load_prompt(self, prompt, is_file=False):
        try:
            if is_file:
                with open(prompt, "r") as f:
                    self.prompt = f.read()
            else:
                self.prompt = prompt
        except Exception as e:
            print(f"Error loading prompt: {e}")
            self.prompt = None
        finally:
            if self.prompt:
                print(f"Prompt loaded successfully")
            else:
                print(f"Prompt not loaded")
    
    def _make_request_with_retry(self, content, request_type="video"):
        """
        Make a request to Gemini API with retry logic for handling traffic issues.
        
        Args:
            content: The content to send to Gemini
            request_type: Type of request ("video" or "image") for logging
            
        Returns:
            Response text if successful, None if all retries failed
        """
        for attempt in range(self.max_retries):
            try:
                print(f"Attempt {attempt + 1}/{self.max_retries} for {request_type} analysis...")
                
                response = self.model.generate_content(content)
                
                if response and hasattr(response, 'text'):
                    print(f"✅ {request_type.capitalize()} analysis successful on attempt {attempt + 1}")
                    return response.text
                else:
                    print(f"❌ Unexpected response format on attempt {attempt + 1}: {type(response)}")
                    
            except Exception as e:
                error_msg = str(e).lower()
                print(f"❌ Attempt {attempt + 1} failed: {e}")
                
                # Check if it's a traffic/rate limit error
                if any(keyword in error_msg for keyword in ['traffic', 'rate limit', 'quota', 'too many requests', 'busy']):
                    if attempt < self.max_retries - 1:
                        # Exponential backoff with jitter
                        wait_time = (2 ** attempt) + random.uniform(0, 1)
                        print(f"🔄 Traffic detected, waiting {wait_time:.2f} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                    else:
                        print(f"❌ All {self.max_retries} attempts failed due to traffic issues")
                        return None
                else:
                    # Non-traffic error, don't retry
                    print(f"❌ Non-traffic error, not retrying: {e}")
                    return None
        
        print(f"❌ All {self.max_retries} attempts failed")
        return None
    
    def prompt_video(self, video_object : VideoObject):
        try:
            print(f"Starting video analysis with {len(video_object.video_data)} bytes of video data")
            
            # Create the content parts for video analysis using the correct format
            content = [
                {
                    "inline_data": {
                        "mime_type": "video/mp4",
                        "data": video_object.video_data
                    }
                },
                {
                    "text": self.prompt
                }
            ]
            
            # Use retry logic for video analysis
            return self._make_request_with_retry(content, "video")
                
        except Exception as e:
            print(f"Error in prompt_video: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def prompt_image(self, image_object : ImageObject):
        try:
            # Create the content parts for image analysis using the correct format
            content = [
                {
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": image_object.image_data
                    }
                },
                {
                    "text": self.prompt
                }
            ]
            
            # Use retry logic for image analysis
            return self._make_request_with_retry(content, "image")
        except Exception as e:  
            print(f"Error in prompt_image: {e}")
            return None

    def prompt_text(self, text_prompt):
        """Send a text-only prompt to Gemini."""
        try:
            # Create the content parts for text analysis
            content = [
                {
                    "text": text_prompt
                }
            ]
            
            # Use retry logic for text analysis
            return self._make_request_with_retry(content, "text")
        except Exception as e:  
            print(f"Error in prompt_text: {e}")
            return None

if __name__ == "__main__":
    import os
    try:
        video_path = r"samples\vid3.mp4"
        # samples\video.MP4
        prompt = '''You are a creative assistant helping index personal videos for use in automated video remixing.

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
    },
    ...
  ]
  "Transcript": "The dog walks in a field with calm background music. The dog suddenly jumps into a pond and splashes water. The dog is joyful and playful."
}
'''
        video_object = VideoObject(video_path)
        video_object.load_video()

        gemini_prompter = GeminiPrompter()
        gemini_prompter.load_model()
        gemini_prompter.load_prompt(prompt)
        response = gemini_prompter.prompt_video(video_object)
        print(response)
    except Exception as e:
        print(f"Error: {e}")
    
    # try:
    #     image_path = r"samples\IMG_8938.HEIC"
    #     prompt = "This is my dog! I think its a miniture poodle! what do you think?"
    #     image_object = ImageObject(image_path)
    #     image_object.load_image()
    #     gemini_prompter = GeminiPrompter()
    #     gemini_prompter.load_model()
    #     gemini_prompter.load_prompt(prompt) 
    #     response = gemini_prompter.prompt_image(image_object)
    #     print(response)
    # except Exception as e:
    #     print(f"Error: {e}")

# prompt = 'descibe the image'

# # Instantiate the model
# model = GenerativeModel("gemini-2.5-pro")

# # Load video
# video_path = file
# with open(video_path, "rb") as f:
#     video_data = f.read()

# # Create a Part for the video
# video_part = Part.from_data(
#     data=video_data,
#     mime_type="video/mp4"
# )

# # Create a Part for the prompt
# prompt_part = Part.from_text(prompt)

# # Generate content
# response = model.generate_content([video_part, prompt_part])

# # Output the response
# print(response.text)


# root_dir = "C:/Users/ALI.NADIAN/Documents/datasets/OCR_assets"
# movie_name = "936d06bc-711d-444b-8501-c05d913be342.mp4"

# # root_dir = r"C:\Users\ALI.NADIAN\Documents\Datasets\PandGassets"
# # movie_name = "35be80ab-fcb7-428f-a616-59e1402b6d8e.mp4"

# file = os.path.join(root_dir, movie_name)

# # prompt = 'identify if product is present in the frames ! provide an output in json format that names the product, packaging and timestamps!'
# prompt = prompt 
# # Instantiate the model
# model = GenerativeModel("gemini-2.5-pro")

# # Load video
# video_path = file
# with open(video_path, "rb") as f:
#     video_data = f.read()

# # Create a Part for the video
# video_part = Part.from_data(
#     data=video_data,
#     mime_type="video/mp4"
# )

# # Create a Part for the prompt
# prompt_part = Part.from_text(prompt)

# # Generate content
# response = model.generate_content([video_part, prompt_part])
# print(response.text)
# # Save the response to a file
# output_file = os.path.basename(file).replace(".mp4", "_analysis.json")
# with open(output_file, "w") as f:
#     f.write(response.text)