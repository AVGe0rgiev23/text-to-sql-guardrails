import sys

from shopsql.errors import ConfigError
from shopsql.factory import create_pipeline


def format_result(result):
    lines = [f"Status: {result.status.value}"]
    if result.answer:
        lines.append(result.answer)
    if result.message:
        lines.append(result.message)
    if result.sql:
        lines.append(f"\nSQL:\n{result.sql}")
    if result.checks:
        lines.append("\nChecks:")
        lines += [f"  [{'pass' if check.passed else 'FAIL'}] {check.name} {check.reason}" for check in result.checks]
    if result.columns:
        lines.append("\n" + " | ".join(result.columns))
        lines += [" | ".join(str(value) for value in row) for row in result.rows]
    return "\n".join(lines)


def main():
    question = " ".join(sys.argv[1:]) or input("Question: ")
    try:
        pipeline = create_pipeline()
    except ConfigError as error:
        sys.exit(str(error))
    print(format_result(pipeline.ask(question)))


if __name__ == "__main__":
    main()
