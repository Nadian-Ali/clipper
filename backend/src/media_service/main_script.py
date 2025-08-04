from src.Geimini_prompting import GeminiPrompter
from src import media_objects
import argparse



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gemini Media Prompter")
    parser.add_argument(
        "--media_path",
        type=str,
        required=True,
        help="Path to the media file (image or video)"
    )

    args = parser.parse_args()
    gemini_prompter = GeminiPrompter()
    gemini_prompter.load_model()

    image_object = media_objects.ImageObject(image_path=r"C:\Users\ALI.NADIAN\Documents\Datasets\s3_image\09476317-003e-4269-a05e-a8e59fce8e20__1d5f4c28-ae13-4d71-be7a-f462e59ccbf5.jpg")
    gemini_prompter.prompt_image(image_object)





