"""
config.py — Centralized application configuration.

All constants, thresholds, file paths, and environment variables live
here. Import from this module; never hardcode values in classifier.py
or main.py.

Usage:
    from app.config import LOW_CONFIDENCE_THRESHOLD, MODEL_PATH

Setup:
    Copy .env.example to .env and fill in your API keys.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env into os.environ
load_dotenv()

# ── Paths ─────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_PATH = PROJECT_ROOT / os.getenv("MODEL_PATH", "model/weights/best.pt")

# ── Classification confidence thresholds ──────────────────────────────────────

# Below this value the image quality is considered insufficient.
LOW_CONFIDENCE_THRESHOLD = 0.40

# Above this value the classification is considered high-confidence.
HIGH_CONFIDENCE_THRESHOLD = 0.80

# Above this value the classification is considered moderate-confidence.
MODERATE_CONFIDENCE_THRESHOLD = 0.60

# ── File upload ───────────────────────────────────────────────────────────────

SUPPORTED_IMAGE_FORMATS = ["jpg", "jpeg", "png"]
SUPPORTED_MIME_TYPES = ["image/jpeg", "image/png"]
MAX_UPLOAD_SIZE_MB = 10

# ── Language ──────────────────────────────────────────────────────────────────

SUPPORTED_LANGUAGES = ["English", "Urdu", "Roman Urdu"]

# ── n8n integration ───────────────────────────────────────────────────────────

N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL",
    "http://localhost:5678/webhook/skin-recommend",
)
N8N_TIMEOUT_SECONDS = 30

# ── External API keys (loaded from .env) ──────────────────────────────────────

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
