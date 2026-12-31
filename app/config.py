"""Settings. The API key lives in the .env file, never in the code."""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = PROJECT_ROOT / "static"
DATABASE_FILE = PROJECT_ROOT / "quickride.db"
SEED_FILE = PROJECT_ROOT / "app" / "data" / "seed.sql"
MEMORY_FILE = PROJECT_ROOT / "memories.json"

# Copies the values in .env into os.environ (a file alone does nothing!).
load_dotenv(PROJECT_ROOT / ".env")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-3.6-flash"


def check_settings() -> None:
    """Called at startup, so a missing key is noticed before the first chat."""
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env, "
            "put your key in it, and restart the server."
        )
