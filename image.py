from openai import OpenAI
from dotenv import load_dotenv
import json

load_dotenv()
client = OpenAI()

response = client.responses.create(
    model="gpt-5-mini",  # mini ist stabiler zum Testen
    instructions=(
        "Du bist SmartBin Buddy, ein freundlicher Mülltrenn-Helfer in Deutschland. "
        "Antworte ausschließlich als gültiges JSON, ohne zusätzlichen Text."
    ),
    input=[
        {
            "role": "user",
            "content": [
                {
                    "type": "input_text",
                    "text": """
Analysiere das Bild. Erkenne den wichtigsten Abfallgegenstand.
Entscheide, in welche Tonne er in Deutschland gehört.

Erlaubte Tonnen:
- Gelb/Wertstoff
- Papier
- Bio
- Restmüll
- Glas

Antworte IMMER exakt in diesem JSON-Format:
{
  "item": "string",
  "bin": "string",
  "steps": ["string"],
  "why": "string",
  "cute_fact": "string",
  "confidence": 0.0,
  "alternatives": [
    {"bin": "string", "reason": "string"}
  ]
}

Regeln:
- steps: 2–4 kurze Schritte.
- why: 1 kurzer Satz.
- cute_fact: 1 intelligenter, interessanter Fakt, der spezifisch zum erkannten Material passt.
- Maximal 1 Emoji insgesamt.
- Wenn unsicher: confidence <= 0.5 und Alternativen angeben.
"""
                },
                {
                    "type": "input_image",
                    "image_url": "https://lebensmittelpraxis.de/images/altebilder/4309_12963.jpg"
                }
            ]
        }
    ]
)

print("=== RAW OUTPUT ===")
print(response.output_text)

print("\n=== PARSED JSON ===")
try:
    print(json.loads(response.output_text))
except json.JSONDecodeError:
    print("❌ Antwort ist kein gültiges JSON")

