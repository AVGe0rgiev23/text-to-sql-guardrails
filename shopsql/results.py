from dataclasses import dataclass, field
from enum import Enum


class Status(str, Enum):
    ANSWERED = "answered"
    BLOCKED = "blocked"
    CANNOT_ANSWER = "cannot_answer"
    ERROR = "error"


@dataclass
class CheckResult:
    name: str
    passed: bool
    reason: str = ""


@dataclass
class QueryResult:
    columns: list
    rows: list
    truncated: bool = False


@dataclass
class PipelineResult:
    status: Status
    message: str = ""
    sql: str = ""
    columns: list = field(default_factory=list)
    rows: list = field(default_factory=list)
    checks: list = field(default_factory=list)
