import re

HIDDEN = "[hidden]"

PATTERNS = [
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    re.compile(r"(?<![\w-])(?:\+\d{1,3}[ .-]?)?(?:\(?\d{3}\)?[ .-])(?:\d{3}[ .-])?\d{4}(?![\w-])"),
]


def mask_value(value):
    if not isinstance(value, str):
        return value
    for pattern in PATTERNS:
        value = pattern.sub(HIDDEN, value)
    return value


def mask_rows(rows):
    return [tuple(mask_value(value) for value in row) for row in rows]
