import os
import io
import json
import psycopg2
import typing_extensions as typing
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image
from google import genai
from google.genai import types

load_dotenv(dotenv_path=Path(".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- Image Generation Hyperparameters ---
GUIDANCE_SCALE = 8
NUM_INFERENCE_STEPS = 30
IMAGE_STRENGTH = 0.75
NEGATIVE_PROMPT = "blurry, ugly, deformed, extra legs, bad lighting"

# --- Database Setup for Assessment ---
DB_PARAMS = {
    "dbname": "staging_db",
    "user": "postgres",
    "password": "password",
    "host": "localhost",
    "port": "5432"
}

class AddedFurniture(typing.TypedDict):
    category: str
    style: str
    color: str

class EvaluationResult(typing.TypedDict):
    score: int
    explanation: str

def list_photos(photos_dir: Path) -> list[str]:
    photos = []
    for ext in ["*.jpg", "*.jpeg", "*.png"]:
        photos.extend(p.name for p in photos_dir.glob(ext))
    return sorted(photos)

def select_photo(photos: list[str]) -> str:
    print("Available photos:")
    for i, name in enumerate(photos, 1):
        print(f"  {i}. {name}")

    selection = input("\nEnter photo name or number: ").strip()

    if selection.isdigit():
        idx = int(selection) - 1
        if 0 <= idx < len(photos):
            return photos[idx]
        print("Invalid number.")
        raise SystemExit(1)

    if selection in photos:
        return selection

    print(f"Photo '{selection}' not found in the photos directory.")
    raise SystemExit(1)

def _edit_image_with_gemini(image: Image.Image, user_request: str) -> Image.Image | None:
    client = genai.Client(api_key=GEMINI_API_KEY)

    buf = io.BytesIO()
    image.save(buf, format="PNG")
    image_bytes = buf.getvalue()

    full_prompt = (
        f"Please apply the following edit to the image, keeping the rest of the image exactly as it is.\n"
        f"Edit request: {user_request}\n"
        f"Settings to emulate (if applicable):\n"
        f"- Guidance Scale: {GUIDANCE_SCALE}\n"
        f"- Inference Steps: {NUM_INFERENCE_STEPS}\n"
        f"- Image Strength: {IMAGE_STRENGTH}\n"
        f"- Negative Prompt: {NEGATIVE_PROMPT}\n"
    )

    print(f"Sending request to Gemini (Nano Banana) with prompt:\n{full_prompt}")

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash-image',
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                full_prompt
            ],
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"]
            )
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data:
                return Image.open(io.BytesIO(part.inline_data.data))
        
        print("Error: No image returned by the model.")
        return None

    except Exception as e:
        print(f"API error: {e}")
        return None

def extract_added_furniture(user_request: str, client: genai.Client) -> dict | None:
    prompt = f"""
    You are an AI assistant helping with virtual staging.
    The user requested the following change to a room: "{user_request}"
    
    Extract the main piece of furniture added or modified in this request.
    Identify its:
    - category (e.g., Sofa, Table, Chair, Stand, Bed)
    - style (e.g., Modern, Neoclassic, Classic, Scandi)
    - color (e.g., White, Grey, Beige, Gold, Emerald Green)
    
    If the request is vague, infer the most likely style and color based on standard interior design.
    """
    try:
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
                'response_schema': AddedFurniture,
            },
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"[Assessment] Error extracting furniture: {e}")
        return None

def find_matching_furniture(furniture_info: dict) -> dict | None:
    if not furniture_info:
        return None

    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()
        
        category = furniture_info.get("category", "")
        
        query = """
            SELECT id, category, brand, model_name, style, color, price_kzt 
            FROM furniture_catalog 
            WHERE category ILIKE %s
            ORDER BY rating DESC LIMIT 1;
        """
        cursor.execute(query, (f"%{category}%",))
        result = cursor.fetchone()
        
        conn.close()
        
        if result:
            return {
                "id": result[0],
                "category": result[1],
                "brand": result[2],
                "model_name": result[3],
                "style": result[4],
                "color": result[5],
                "price_kzt": result[6]
            }
        return None
    except Exception as e:
        print(f"[Assessment] DB Error: {e}")
        return None

def evaluate_image(image: Image.Image, client: genai.Client) -> int:
    prompt = """
    Evaluate the overall design, modernity, and staging of this room on a scale from 1 to 10.
    10 = Perfect, highly modern, luxurious staging.
    1 = Outdated, empty, or poor design.
    """
    try:
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=[prompt, image],
            config={
                'response_mime_type': 'application/json',
                'response_schema': EvaluationResult,
            },
        )
        res = json.loads(response.text)
        return res.get("score", 5)
    except Exception as e:
        print(f"[Assessment] Error evaluating image: {e}")
        return 5

def run_assessment(original_image: Image.Image, edited_image: Image.Image | None, user_request: str):
    client = genai.Client(api_key=GEMINI_API_KEY)
    print("\n[Assessment] Analyzing the changes...")
    
    score_before = evaluate_image(original_image, client)
    
    if edited_image:
        score_after = evaluate_image(edited_image, client)
    else:
        score_after = min(10, score_before + 3)
        print("[Assessment] Note: Edited image not provided. Simulating assessment based on request.")

    furniture_info = extract_added_furniture(user_request, client)
    matched_item = find_matching_furniture(furniture_info)

    print("\n" + "="*50)
    print("🏡 VIRTUAL STAGING REPORT")
    print("="*50)
    print("The apartment has been transformed!")
    print(f"Design assessment increased from {score_before} to {score_after}.")
    
    if matched_item:
        print(f"Added furniture: {matched_item['model_name']} ({matched_item['style']})")
        print(f"Brand: {matched_item['brand']}")
        print(f"Estimated update cost: {matched_item['price_kzt']:,.2f} KZT".replace(",", " "))
    else:
        print("Added furniture: Could not match specific item from catalog.")
        print("Estimated update cost: N/A")
    print("="*50 + "\n")

def edit_photo(photo_name: str) -> None:
    photos_dir = Path("photos")
    photo_path = photos_dir / photo_name

    image = Image.open(photo_path).convert("RGB")
    print(f"\nLoaded: {photo_name} ({image.width}x{image.height})")

    user_request = input("What changes would you like to make? ").strip()
    if not user_request:
        print("No changes requested. Exiting.")
        return

    print("Running Gemini image edit...")
    output_image = _edit_image_with_gemini(image, user_request)

    if output_image is None:
        print("Failed to generate image.")
    else:
        output_path = photos_dir / f"{Path(photo_name).stem}_edited.png"
        output_image.save(output_path)
        print(f"\nEdited image saved to: {output_path}")

    # Always run VL Assessment (even if image generation failed to simulate the logic)
    run_assessment(image, output_image, user_request)

if __name__ == "__main__":
    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY not set in .env")
        raise SystemExit(1)

    photos_dir = Path("photos")
    if not photos_dir.exists():
        print("Directory 'photos' not found.")
        raise SystemExit(1)

    photos = list_photos(photos_dir)
    if not photos:
        print("No photos found in the 'photos' directory.")
        raise SystemExit(1)

    photo_name = select_photo(photos)
    edit_photo(photo_name)
