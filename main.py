from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from classify import make_request

load_dotenv()

app = FastAPI(title="SmartBin Backend")

# CORS: fürs Prototyping offen
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Model config ---
DEFAULT_MODEL = "gpt-5-mini"  # <- hier stellst du das Default-Modell ein
ALLOWED_MODELS = {"gpt-5-nano", "gpt-5-mini", "gpt-5"}


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/classify")
async def classify(
    image: UploadFile = File(...),
    image_uri: str | None = Form(default=None),  # optional: URI/Pfad (nur Info)
    model: str | None = Form(default=None)       # optional: Modell überschreiben
):
    """
    Erwartet multipart/form-data:
      - image: Datei (Pflicht)
      - image_uri: string (optional, z.B. file://... oder "string" von Swagger)
      - model: string (optional; gpt-5-nano/gpt-5-mini/gpt-5 oder "string" von Swagger)

    Antwort: SmartBin JSON
    """

    # Bildbytes lesen
    img_bytes = await image.read()

    # Swagger füllt Form-Felder gern mit "string"
    if image_uri and image_uri.strip().lower() == "string":
        image_uri = None
    if model and model.strip().lower() == "string":
        model = None

    # Modell auswählen (robust)
    chosen_model = (model or DEFAULT_MODEL).strip()

    # Wenn User Quatsch eingibt: fallback statt Error
    if chosen_model not in ALLOWED_MODELS:
        chosen_model = DEFAULT_MODEL

    # Core-Logik aus classify.py
    result = make_request(img_bytes, model=chosen_model)

    # Optional: Debug-Felder mitschicken (kannst du später entfernen)
    if image_uri:
        result["image_uri"] = image_uri
    result["model_used"] = chosen_model

    return result
