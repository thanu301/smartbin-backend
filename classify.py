from openai import OpenAI
from dotenv import load_dotenv
from prompt import PROMPT, INSTRUCTIONS
import json
import base64

load_dotenv()
client = OpenAI()

FALLBACK = {
    "item": "Unklar",
    "bin": "Restmüll",
    "steps": ["Bitte mach ein Foto mit nur EINEM Objekt, nah & gut beleuchtet."],
    "why": "Das Bild war zu unklar für eine sichere Entscheidung.",
    "cute_fact": "Schon kleine Sortier-Schritte helfen der Umwelt 🌍",
    "confidence": 0.0,
    "alternatives": []
}

def parse_response(response_text: str) -> dict:
    """Robustes JSON parsing + Fallback."""
    try:
        data = json.loads(response_text)
        # Minimal-Validierung: Pflichtfelder
        for key in ["item", "bin", "steps", "why", "cute_fact", "motivation", "confidence", "alternatives"]:
            if key not in data:
                raise ValueError(f"Missing key: {key}")
        return data
    except Exception:
        return {**FALLBACK, "motivation": "Nice! Jede richtige Trennung macht einen Unterschied. 💚",
}

def convert_image_bytes(img_bytes: bytes) -> str:
    """Bytes -> Base64 string."""
    return base64.b64encode(img_bytes).decode("utf-8")

def make_request(img_bytes: bytes, model: str = "gpt-5-nano") -> dict:
    """
    Core function:
    - converts image
    - calls OpenAI
    - parses response
    - returns JSON dict
    """
    base64_image = convert_image_bytes(img_bytes)

    response = client.responses.create(
    model=model,
    instructions=INSTRUCTIONS,
    input=[{
        "role": "user",
        "content": [
            {"type": "input_text", "text": PROMPT},
            {
                "type": "input_image",
                "image_url": f"data:image/jpeg;base64,{base64_image}"
            }
        ],
    }],
)

    return parse_response(response.output_text)

if __name__ == "__main__":
    # TEST: Prompt + Parsing ohne Backend / Frontend
    test_image_path = r"C:\Users\thanu\Pictures\test.jpg"

    with open(test_image_path, "rb") as f:
        img_bytes = f.read()

    result = make_request(img_bytes, model="gpt-5-nano")

    print("=== RAW RESULT ===")
    print(result)

