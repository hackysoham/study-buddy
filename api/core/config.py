"""
Application configuration loaded from environment variables.
Uses pydantic-settings pattern for type safety and validation.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# ── Disable ChromaDB telemetry BEFORE any chromadb import ─────
# Fixes: "capture() takes 1 positional argument but 3 were given"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_IMPL"] = "none"

# Suppress the noisy chromadb telemetry logger entirely
logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)
logging.getLogger("chromadb.telemetry").setLevel(logging.CRITICAL)

# Load .env file
load_dotenv()

# ── Project Paths ──────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma"

# Ensure directories exist
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# ── Groq API ───────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_FAST_MODEL = os.getenv("GROQ_FAST_MODEL", "llama-3.1-8b-instant")

# ── Database ───────────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'study_buddy.db'}")

# ── Redis ──────────────────────────────────────────────────────
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# ── ChromaDB ───────────────────────────────────────────────────
CHROMA_PATH = os.getenv("CHROMA_PATH", str(CHROMA_DIR))

# ── App Settings ───────────────────────────────────────────────
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ── Validation ─────────────────────────────────────────────────
def validate_config():
    """Validate required configuration on startup."""
    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is required. Get one from https://console.groq.com/keys\n"
            "Set it in your .env file: GROQ_API_KEY=gsk_xxxxx"
        )
    return True
