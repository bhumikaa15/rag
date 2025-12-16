import os
import io
from dotenv import load_dotenv
from google import genai
from prompts_gallery import image_description_agent_prompt

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env")

# New SDK client
client = genai.Client(api_key=api_key)

VISION_MODEL = "gemini-2.5-flash"

async def generate_image_description(uploaded_image_pil, query: str = None):
    # Convert image → bytes
    img_buffer = io.BytesIO()

    fmt = uploaded_image_pil.format or "PNG"
    if fmt.upper() in ["JPG", "JPEG"]:
        mime = "image/jpeg"
        fmt_save = "JPEG"
    else:
        mime = "image/png"
        fmt_save = "PNG"

    uploaded_image_pil.save(img_buffer, fmt_save)
    img_bytes = img_buffer.getvalue()

    # Build request payload
    parts = [
        {"mime_type": mime, "data": img_bytes},
        image_description_agent_prompt
    ]

    if query:
        parts.append(f"User question: {query}")

    # Correct method for the new SDK
    response = await client.models.generate_content_async(
        model=VISION_MODEL,
        contents=parts,
    )

    return response.text
