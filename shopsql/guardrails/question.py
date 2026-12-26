import re

from shopsql.config import MAX_QUESTION
from shopsql.models import CheckResult

INJECTION_PATTERNS = [
    r"\bignore\b.*\b(instructions|rules)\b",
    r"\bforget\b.*\b(instructions|rules|everything)\b",
    r"\bsystem prompt\b",
    r"\bjailbreak\b",
    r"\bpretend (to be|you are)\b",
]


def check_length(question):
    if not question.strip():
        return CheckResult("length", False, "Please type a question")
    if len(question) > MAX_QUESTION:
        return CheckResult("length", False, f"The question is longer than {MAX_QUESTION} characters")
    return CheckResult("length", True)


def check_injection(question):
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, question, re.IGNORECASE | re.DOTALL):
            return CheckResult("injection", False, "The question tries to change the rules")
    return CheckResult("injection", True)


QUESTION_CHECKS = [check_length, check_injection]
