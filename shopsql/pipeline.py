import time
from datetime import datetime

from shopsql.errors import LLMError, QueryBlocked, QueryError, QueryTimeout
from shopsql.formatting import build_audit_record, describe_result, parse_sql_reply
from shopsql.guardrails.base import run_checks
from shopsql.guardrails.grounding import check_grounding
from shopsql.guardrails.pii import redact_rows, redact_text
from shopsql.guardrails.question import QUESTION_CHECKS
from shopsql.guardrails.sql import check_sql
from shopsql.models import CheckResult, Request, Response, Status
from shopsql.prompts import build_answer_prompt, build_sql_prompt

ATTEMPTS = 2
MAX_ROWS_TO_SUMMARISE = 20


class Pipeline:
    def __init__(self, llm, database, audit, summarise=True, on_check=None):
        self.llm = llm
        self.database = database
        self.audit = audit
        self.summarise = summarise
        self.on_check = on_check

    def ask(self, question):
        started = time.perf_counter()
        request = Request(redact_text(question.strip()))
        response = self._respond(request)

        if self.on_check:
            for check in response.checks:
                self.on_check(check)

        duration_ms = round((time.perf_counter() - started) * 1000)
        now = datetime.now().isoformat(timespec="seconds")
        self.audit.write(build_audit_record(request, response, now, duration_ms))
        return response

    def _respond(self, request):
        checks = run_checks(request.question, QUESTION_CHECKS)

        def finish(status, message="", **details):
            return Response(status, message, checks=checks, **details)

        if not checks[-1].passed:
            return finish(Status.BLOCKED, checks[-1].reason)

        problem = None
        sql = ""
        for _ in range(ATTEMPTS):
            try:
                sql = parse_sql_reply(self.llm.complete(build_sql_prompt(request.question, problem)))
            except LLMError as error:
                return finish(Status.ERROR, str(error))

            if sql is None:
                return finish(Status.CANNOT_ANSWER, "The data cannot answer this question")

            check = check_sql(sql)
            checks.append(check)
            if not check.passed:
                if not check.retryable:
                    return finish(Status.BLOCKED, check.reason, sql=sql)
                problem = f"Query: {sql}\nError: {check.reason}"
                continue

            try:
                data = self.database.run(sql)
            except QueryBlocked as error:
                checks.append(CheckResult("database", False, str(error)))
                return finish(Status.BLOCKED, str(error), sql=sql)
            except QueryTimeout as error:
                return finish(Status.ERROR, str(error), sql=sql)
            except QueryError as error:
                problem = f"Query: {sql}\nError: {error}"
                continue

            checks.append(CheckResult("database", True))
            rows = redact_rows(data.rows)
            answer = self._write_answer(request, data.columns, rows, data.truncated, checks)
            return finish(Status.ANSWERED, sql=sql, answer=answer, columns=data.columns, rows=rows)

        return finish(Status.ERROR, "The query failed twice, try asking in another way", sql=sql)

    def _write_answer(self, request, columns, rows, truncated, checks):
        plain = describe_result(columns, rows, truncated)
        if not self.summarise or truncated or not rows or len(rows) > MAX_ROWS_TO_SUMMARISE:
            return plain

        try:
            answer = redact_text(self.llm.complete(build_answer_prompt(request.question, columns, rows)).strip())
        except LLMError:
            return plain

        check = check_grounding(answer, request.question, rows)
        checks.append(check)
        return answer if check.passed else plain
