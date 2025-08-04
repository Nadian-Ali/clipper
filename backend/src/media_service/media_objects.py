
import os 
import cv2
import numpy as np
from PIL import Image
from pillow_heif import register_heif_opener
from pydantic import BaseModel  
from abc import ABC, abstractmethod
from enum import Enum
import uuid
from datetime import datetime

class MediaType(Enum):
    IMAGE = "image"
    VIDEO = "video"

class BaseMediaObject(ABC):
    def __init__(self, media_path):
        self.path = media_path
        self.type = None
        self.data = None
        self.info = None
        self.object_id = None
        self.assign_media_objectID()

    @abstractmethod
    def load_media(self):
        pass
    @abstractmethod
    def get_media_info(self):
        pass
    
    
    def assign_media_objectID(self):
        try:
            self.object_id = str(uuid.uuid4())
        except Exception as e:
            print(f"Error assigning media object ID: {e}")
            raise ValueError(f"Error assigning media object ID: {e}")
    
    def media_creation_date(self):
        try:
            self.creation_date = datetime.now()
        except Exception as e:
            print(f"Error assigning media creation date: {e}")
            raise ValueError(f"Error assigning media creation date: {e}")
        

class MediaObject():
    def __init__(self, media_path):
        self.check_file_exists(media_path)
        self.type = None
        self.type = self.detect_media_type(media_path)
        self.media_object = self.create_media_object(media_path)

    
    def check_file_exists(self, media_path):
        if not os.path.exists(media_path):
            raise FileNotFoundError(f"File does not exist: {media_path}")
        return True
    
    def detect_media_type(self, media_path):
        if media_path.endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp', '.HEIC', '.HEIF')):
            return MediaType.IMAGE
        elif media_path.endswith(('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm')):
            return MediaType.VIDEO
        else:
            raise ValueError(f"Unsupported media type: {media_path}")

    def create_media_object(self, media_path):
        media_type = self.detect_media_type(media_path)
        if media_type == MediaType.IMAGE:
            return ImageObject(media_path)
        elif media_type == MediaType.VIDEO:
            return VideoObject(media_path)
        else:
            raise ValueError(f"Unsupported media type: {media_path}")

class ImageObject(BaseMediaObject):
    def __init__(self, path):
        super().__init__(path)
        
    def load_media(self):
        if not os.path.exists(self.path):
            print(f"Image file does not exist: {self.path}")
            return None
        if self.path.endswith(('.HEIC', '.HEIF')):
            register_heif_opener()
            image = Image.open(self.path)
            # image = Image.open("image.heic")
            image_path = os.path.splitext(self.path)[0] + ".jpg"
            image.save(image_path)
            self.path = image_path
            print(f"Converted image to jpg: {self.path}")

        
        if not self.path.endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp')):
            print(f"Unsupported image file format: {self.path}")
            raise ValueError(f"Unsupported image file format: {self.path}")
        
        try:
            with open(self.path, "rb") as f:
                self.image_data = f.read()
            self.image_info = self.get_media_info()
        except Exception as e:
            print(f"Error loading image: {e}")
            self.image_info = None
        finally:
            if self.image_data:
                print(f"Image loaded successfully")
                print(f"Image info: {self.image_info}")
            else:
                print(f"Image not loaded")
                raise ValueError(f"Image not loaded")
                
    def get_media_info(self):
        try:
            image = cv2.imread(self.path)
            height, width, channels = np.shape(image)
            return {
                "height": height,
                "width": width,
                "channels": channels
                
            }
        except Exception as e:
            print(f"Error getting image info: {e}") 
            return None


class VideoObject(BaseMediaObject):
    def __init__(self, path):
        super().__init__(path)

    def load_media(self):
        try:
            with open(self.path, "rb") as f:
                self.video_data = f.read()
            self.video_info = self.get_media_info()
        except Exception as e:
            print(f"Error loading video: {e}")
            self.video_info = None
        finally:
            if self.video_data:
                print(f"Video loaded successfully")
            else:
                print(f"Video not loaded")
                
    def get_media_info(self):
        if not self.video_data:
            print(f"Video not loaded")
            return None
        
        cap = cv2.VideoCapture(self.path)
        
        if not cap.isOpened():
            print(f"Error opening video file: {self.path}")
            return None
        try:
            num_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = num_frames / fps
            height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            return {
                "num_frames": num_frames,
                "fps": fps,
                "duration": duration,
                "height": height,
                "width": width
            }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
        finally:
            cap.release()

if __name__ == "__main__":
    import numpy as np
    import os
    import cv2
    import shutil
    
    try:
        def generate_test_video(video_path):
            cap = cv2.VideoCapture(0)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(video_path, fourcc, 20.0, (640, 480))
            for i in range(20):
                ret, frame = cap.read()
                if not ret:
                    break
                out.write(frame)
            out.release()
            cap.release()
            
        print("Generating test image...")
        os.makedirs("test_images", exist_ok=True)
        
        # generate 1 random image
        image_path = os.path.join("test_images", "test_image.jpg")
        cv2.imwrite(image_path, np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        
        # load the image
        image_object = ImageObject(image_path)
        image_object.load_media()
        
        # print the image info
        print(image_object.image_info)
        print("Test image generated successfully")  
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if os.path.exists("test_images"):
            shutil.rmtree("test_images")
    
    try:
        print("Generating test video...")
        os.makedirs("test_videos", exist_ok=True)
        
        # generate 1 random video
        video_path = os.path.join("test_videos", "test_video.mp4")
        generate_test_video(video_path)
        
        # load the video
        video_object = VideoObject(video_path)
        video_object.load_media()
        
        # print the video info
        print(video_object.video_info)
        print("Test video generated successfully")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if os.path.exists("test_videos"):
            shutil.rmtree("test_videos")