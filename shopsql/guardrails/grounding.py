import re

from shopsql.models import CheckResult

NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def numbers_in(value):
    return [match.replace(",", "") for match in NUMBER.findall(str(value))]


def check_grounding(answer, question, rows):
    sources = [question, len(rows), *(value for row in rows for value in row)]
    known = [float(number) for source in sources for number in numbers_in(source)]
    for number in numbers_in(answer):
        decimals = len(number.partition(".")[2])
        if not any(round(value, decimals) == float(number) for value in known):
            return CheckResult("grounding", False, f"The number {number} is not in the data")
    return CheckResult("grounding", True)
