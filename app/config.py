import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
DB_PATH = Path(os.getenv("DB_PATH", DATA_DIR / "jobboard.db"))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", DATA_DIR / "uploads"))

MAX_CV_BYTES = int(os.getenv("MAX_CV_BYTES", 5 * 1024 * 1024))  # 5 MB
SESSION_TTL_DAYS = int(os.getenv("SESSION_TTL_DAYS", 7))
