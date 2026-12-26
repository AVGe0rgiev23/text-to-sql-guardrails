import re

from shopsql.config import MAX_QUESTION
from shopsql.results import CheckResult

TRICK_PATTERNS = [
    r"\bignore\b.*\b(instructions|rules)\b",
    r"\bforget\b.*\b(instructions|rules|everything)\b",
    r"\bsystem prompt\b",
    r"\bjailbreak\b",
    r"\bpretend (to be|you are)\b",
]


def check_question(question):
    text = question.strip()
    if not text:
        return CheckResult("input", False, "Please type a question")
    if len(text) > MAX_QUESTION:
        return CheckResult("input", False, f"The question is longer than {MAX_QUESTION} characters")
    for pattern in TRICK_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE | re.DOTALL):
            return CheckResult("input", False, "The question tries to change the rules")
    return CheckResult("input", True)
