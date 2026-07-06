# AI Virtual Staging & Real Estate Assessment

This project is an AI-powered pipeline designed for the real estate industry. It enables intelligent **Virtual Staging** of property photos and automated **Design Assessment**. Using Google's Gemini multimodal models and a PostgreSQL database, the system allows you to effortlessly add or modify furniture in a room via natural language, evaluate the impact of the changes on the property's design score, and calculate real-world estimated costs based on a local furniture catalog.

CLI tool that virtually re-stages real-estate photos and scores before/after design quality with an estimated furniture cost breakdown.
Built to explore multimodal image generation and vision-language evaluation together in one pipeline, rather than either in isolation.
Stack: Python, Gemini (image-gen + vision-language), PostgreSQL, Docker.

*Study project from a self-directed AI-engineering period — grounding, not production.*

## 🚀 Features

1. **Instruction-Based Image Editing:** Uses Gemini's image generation capabilities to naturally edit a photo based on your text prompt (e.g., "replace the table with a white modern coffee table"), keeping the rest of the room untouched.
2. **Vision-Language Design Assessment:** Evaluates rooms on a scale of 1 to 10 based on cleanliness, modernity, repair condition, lighting, and clutter. It compares the "Before" and "After" photos to show how the staging improved the property.
3. **Automated Catalog Matching:** The AI extracts the category, style, and color of the newly added furniture from the image/prompt and queries a PostgreSQL database to find the closest matching real-world item.
4. **Automated Pricing Reports:** Generates a final staging report calculating the estimated KZT cost of the staged items to give tangible value to the edits.

## 🛠 Technology Stack & Models

- **Language:** Python 3
- **Google GenAI SDK (`google-genai`)**
- **AI Models:**
  - `gemini-2.5-flash-image` ("Nano Banana"): Used as a multimodal LLM to natively process image-to-image instruction editing.
  - `gemini-3-flash-preview`: Used for Vision-Language tasks (evaluating property design scores and extracting structured JSON data about the added furniture).
- **Database:** PostgreSQL 15 (hosted locally via Docker)
- **Database Connector:** `psycopg2-binary`
- **Image Processing:** `Pillow` (PIL)

## 📁 Codebase Structure

- **`edit_photo.py`**: The core application script. It orchestrates the entire workflow: prompting the user for an edit, calling Gemini to alter the image, evaluating both photos, querying the database, and printing the final Virtual Staging Report.
- **`evaluate_property.py`**: A standalone script that processes all images in the `photos/` directory and generates a structured JSON assessment of the property's condition based on 5 expert realtor criteria.
- **`docker-compose.yml`**: Docker configuration to easily spin up the local PostgreSQL database (`staging_db`) on port 5432.
- **`db_setup.py`**: Initializes the database by creating the `furniture_catalog` table and populating it with realistic mock data (styles like Neoclassic/Modern, with prices in KZT).
- **`.env`**: Configuration file containing your `GEMINI_API_KEY`.
- **`photos/`**: The directory where input images are stored and where `_edited.png` files are saved.

## ⚙️ Setup Instructions

### 1. Environment & Dependencies
Ensure you have Python and Docker installed. Install the required Python packages:
```bash
pip install google-genai pillow python-dotenv psycopg2-binary pydantic typing_extensions
```
Ensure your `.env` file contains your Google API key:
```env
GEMINI_API_KEY=your_api_key_here
```

### 2. Start the Database
Spin up the PostgreSQL database in the background using Docker Compose:
```bash
docker compose up -d
```

### 3. Initialize the Furniture Catalog
Populate the database with the mock furniture data:
```bash
python db_setup.py
```

## 🎮 How to Use

To run the full virtual staging pipeline:
```bash
python edit_photo.py
```
1. The script will list all images in the `photos/` folder. Enter the number corresponding to the photo you want to edit.
2. Provide a prompt (e.g., *"remove the table at the center of the room and add a new neo classic brown table"*).
3. The AI will contact Gemini to generate the new image.
4. The Vision-Language model will assess the before and after, match the new item against your PostgreSQL database, and print the final assessment report and cost.
5. The resulting image will be saved as `[original_name]_edited.png`.

*(Note: If you encounter a `429 RESOURCE_EXHAUSTED` error during generation, it means your current API key does not have the free-tier quota enabled for `gemini-2.5-flash-image`. The script will simulate the text assessment safely in this scenario to demonstrate the database integration pipeline).*
