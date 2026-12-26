import json
from dataclasses import asdict
from pathlib import Path
from typing import Protocol

from shopsql.models import AuditRecord


class AuditSink(Protocol):
    def write(self, record: AuditRecord) -> None: ...


class JsonlAuditLog:
    def __init__(self, path):
        self.path = Path(path)

    def write(self, record):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(asdict(record)) + "\n")

    def read(self, limit=10):
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in reversed(lines[-limit:])]
