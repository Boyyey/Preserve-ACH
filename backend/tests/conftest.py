import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

os.environ["DATABASE_URL"] = f"sqlite:///{BACKEND / 'test_api.db'}"
os.environ["REVIEWER_API_KEYS"] = "test-bootstrap-key"
os.environ["MEDIA_DIR"] = str(BACKEND / "test_media")

if (BACKEND / "test_api.db").exists():
    (BACKEND / "test_api.db").unlink()
