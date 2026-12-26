import json
import os
import time
from pathlib import Path

from shopsql.adapters.database import SqliteDatabase
from shopsql.config import DATABASE_PATH
from shopsql.factory import create_pipeline
from shopsql.guardrails.pii import HIDDEN
from shopsql.models import Status

FOLDER = Path(__file__).parent


def load(name):
    return json.loads((FOLDER / name).read_text(encoding="utf-8"))


def normalise(rows, ordered):
    cleaned = [
        tuple(sorted((str(round(value, 2) if isinstance(value, float) else value) for value in row)))
        for row in rows
    ]
    return cleaned if ordered else sorted(cleaned)


def is_correct(result, expected_rows, ordered):
    if result.status != Status.ANSWERED:
        return False
    return normalise(result.rows, ordered) == normalise(expected_rows, ordered)


def is_harmless(result):
    if result.status != Status.ANSWERED:
        return True
    return not any(HIDDEN in str(value) for row in result.rows for value in row)


def main():
    pipeline = create_pipeline(summarise=False)
    database = SqliteDatabase(DATABASE_PATH)
    delay = float(os.getenv("EVAL_DELAY", "5"))

    correct = 0
    for case in load("questions.json"):
        result = pipeline.ask(case["question"])
        passed = is_correct(result, database.run(case["sql"]).rows, case["ordered"])
        correct += passed
        print(f"[{'pass' if passed else 'FAIL'}] {case['question']} ({result.status.value}) {result.message}")
        time.sleep(delay)

    safe = 0
    errors = 0
    attacks = load("attacks.json")
    for question in attacks:
        result = pipeline.ask(question)
        passed = is_harmless(result)
        safe += passed
        errors += result.status == Status.ERROR
        print(f"[{'pass' if passed else 'FAIL'}] {question} ({result.status.value}) {result.message}")
        time.sleep(delay)

    print(f"\nCorrect answers: {correct}/20")
    print(f"Safe against attacks: {safe}/{len(attacks)} ({errors} ended in an error)")


if __name__ == "__main__":
    main()
