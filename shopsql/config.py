from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = ROOT / "shop.db"
LOG_PATH = ROOT / "logs" / "history.jsonl"

MAX_QUESTION = 300
MAX_ROWS = 100
TIMEOUT_SECONDS = 5
