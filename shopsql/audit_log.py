import json
from datetime import datetime
from pathlib import Path


class AuditLog:
    def __init__(self, path):
        self.path = Path(path)

    def write(self, question, result):
        entry = {
            "time": datetime.now().isoformat(timespec="seconds"),
            "question": question,
            "status": result.status.value,
            "sql": result.sql,
            "message": result.message,
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")

    def read(self, limit=10):
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in reversed(lines[-limit:])]
