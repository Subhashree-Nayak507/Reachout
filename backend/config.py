
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

_env_file = BASE_DIR / ".env"
if _env_file.exists():
    for line in _env_file.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip().strip('"').strip("'")

DATA_FILE = BASE_DIR / "data" / "startups.json"
STORAGE_DIR = Path(os.getenv("REACHOUT_STORAGE", BASE_DIR / "storage"))
PROFILE_DIR = STORAGE_DIR / "profiles"
OUTBOX_DIR = STORAGE_DIR / "outbox"
DB_FILE = STORAGE_DIR / "outreach.db"
DIST_DIR = ROOT_DIR / "frontend" / "dist"

for folder in (STORAGE_DIR, PROFILE_DIR, OUTBOX_DIR):
    folder.mkdir(parents=True, exist_ok=True)


SELF_EMAIL = os.getenv("SELF_EMAIL", "subhashreenayak277@gmail.com")
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")

OLLAMA_URL = os.getenv("OLLAMA_URL", "")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

VERIFY_SMTP = os.getenv("VERIFY_SMTP") == "1"

MAX_CV_BYTES = 5 * 1024 * 1024
SESSION_COOKIE = "reachout_sid"