import os
import json
from google import genai
from dotenv import load_dotenv
from pathlib import Path
import typing_extensions as typing

# Load environment variables
load_dotenv()

# Configure Gemini API
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Define structured output schema
class EvaluationResult(typing.TypedDict):
    cleanliness: int
    repair_condition: int
    modernity: int
    lighting: int
    clutter: int
    explanation: str

def evaluate_photos():
    prompt = """
You are an experienced realtor and real estate valuation expert. The evaluation directly affects the rental/sale price of the property. The evaluation is made on a scale from 1 to 10 according to the following criteria:
🧹 Cleanliness (Cleanliness): 1 — Severe mess/dirt, 10 — Perfect cleanliness ("like in a hotel").
🔨 Repair Condition (Repair Condition): 1 — Requires major repairs, 10 — Fresh high-quality European-style repair.
🛋 Modernity of design (Modernity): 1 — "Grandma's repair" / Outdated furniture, 10 — Modern stylish design (loft, minimalism, scandi).
☀ Lighting (Lighting): 1 — Dark, gloomy room, 10 — Bright room with large windows and good light.
📦 Clutter (Clutter): 1 — Many unnecessary personal items, 10 — The space is free.

Based on the results of the evaluation of the property shown in the provided images, form a structured JSON response with the scores for each criterion, and provide a brief explanation.
"""

    photos_dir = Path("photos")
    if not photos_dir.exists():
        print("Directory 'photos' not found.")
        return

    # Gather all images
    image_paths = []
    for ext in ['*.jpg', '*.jpeg', '*.png']:
        image_paths.extend(photos_dir.glob(ext))

    if not image_paths:
        print("No photos found in the 'photos' directory.")
        return

    print(f"Found {len(image_paths)} photos. Processing...")

    # Upload images using the File API (recommended for multimodal)
    uploaded_files = []
    for path in image_paths:
        print(f"Uploading {path.name}...")
        uploaded_file = client.files.upload(file=path)
        uploaded_files.append(uploaded_file)

    try:
        # Prepare content list (prompt + images)
        contents = [prompt] + uploaded_files

        print("Generating evaluation...")
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=contents,
            config={
                'response_mime_type': 'application/json',
                'response_schema': EvaluationResult,
            },
        )

        # Parse and print the JSON response
        result_json = json.loads(response.text)
        print("\n--- Evaluation Result ---")
        print(json.dumps(result_json, indent=4, ensure_ascii=False))

    finally:
        # Clean up uploaded files
        for uploaded_file in uploaded_files:
            print(f"Deleting uploaded file: {uploaded_file.name}")
            client.files.delete(name=uploaded_file.name)

if __name__ == "__main__":
    evaluate_photos()
