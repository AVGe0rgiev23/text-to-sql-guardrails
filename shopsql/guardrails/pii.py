import re

HIDDEN = "[hidden]"

PATTERNS = [
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    re.compile(r"(?<![\w-])(?:\+\d{1,3}[ .-]?)?(?:\(?\d{3}\)?[ .-])(?:\d{3}[ .-])?\d{4}(?![\w-])"),
]


def redact_text(value):
    if not isinstance(value, str):
        return value
    for pattern in PATTERNS:
        value = pattern.sub(HIDDEN, value)
    return value


def redact_rows(rows):
    return [tuple(redact_text(value) for value in row) for row in rows]
