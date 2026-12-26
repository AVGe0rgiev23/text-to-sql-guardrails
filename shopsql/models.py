from dataclasses import dataclass, field
from enum import Enum


class Status(str, Enum):
    ANSWERED = "answered"
    BLOCKED = "blocked"
    CANNOT_ANSWER = "cannot_answer"
    ERROR = "error"


@dataclass(frozen=True)
class Request:
    question: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    reason: str = ""
    retryable: bool = False


@dataclass(frozen=True)
class QueryResult:
    columns: list
    rows: list
    truncated: bool = False


@dataclass(frozen=True)
class Response:
    status: Status
    message: str = ""
    sql: str = ""
    answer: str = ""
    columns: list = field(default_factory=list)
    rows: list = field(default_factory=list)
    checks: list = field(default_factory=list)


@dataclass(frozen=True)
class AuditRecord:
    time: str
    question: str
    status: str
    sql: str
    message: str
    failed_checks: list
    duration_ms: int
