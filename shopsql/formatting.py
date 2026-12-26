from shopsql.models import AuditRecord
from shopsql.prompts import CANNOT_ANSWER


def parse_sql_reply(text):
    lines = [line for line in text.strip().splitlines() if not line.strip().startswith("```")]
    sql = "\n".join(lines).strip()
    if CANNOT_ANSWER in sql:
        return None
    return sql


def describe_result(columns, rows, truncated=False):
    if truncated:
        return f"Showing the first {len(rows)} rows."
    if not rows:
        return "No matching data was found."
    if len(rows) == 1 and len(columns) == 1:
        return f"{columns[0]}: {rows[0][0]}"
    return f"Found {len(rows)} row{'s' if len(rows) > 1 else ''}."


def build_audit_record(request, response, time, duration_ms):
    return AuditRecord(
        time=time,
        question=request.question,
        status=response.status.value,
        sql=response.sql,
        message=response.message,
        failed_checks=[check.name for check in response.checks if not check.passed],
        duration_ms=duration_ms,
    )
