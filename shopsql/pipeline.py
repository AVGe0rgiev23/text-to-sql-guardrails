from shopsql.audit_log import AuditLog
from shopsql.config import DATABASE_PATH, LOG_PATH
from shopsql.input_guard import check_question
from shopsql.output_guard import mask_rows
from shopsql.results import CheckResult, PipelineResult, Status
from shopsql.runner import QueryBlocked, QueryError, QueryRunner, QueryTimeout
from shopsql.seed import build_database
from shopsql.sql_guard import check_sql
from shopsql.sql_writer import WriterError, create_writer

ATTEMPTS = 2


class Pipeline:
    def __init__(self, writer, runner, log):
        self.writer = writer
        self.runner = runner
        self.log = log

    def ask(self, question):
        result = self._answer(question)
        self.log.write(question, result)
        return result

    def _answer(self, question):
        checks = []

        def finish(status, message="", **details):
            return PipelineResult(status, message, checks=checks, **details)

        check = check_question(question)
        checks.append(check)
        if not check.passed:
            return finish(Status.BLOCKED, check.reason)

        problem = None
        for _ in range(ATTEMPTS):
            try:
                sql = self.writer.write(question, problem)
            except WriterError as error:
                return finish(Status.ERROR, str(error))

            if sql is None:
                return finish(Status.CANNOT_ANSWER, "The data cannot answer this question")

            check = check_sql(sql)
            checks.append(check)
            if not check.passed:
                return finish(Status.BLOCKED, check.reason, sql=sql)

            try:
                data = self.runner.run(sql)
            except QueryBlocked as error:
                checks.append(CheckResult("database", False, str(error)))
                return finish(Status.BLOCKED, str(error), sql=sql)
            except QueryTimeout as error:
                return finish(Status.ERROR, str(error), sql=sql)
            except QueryError as error:
                problem = f"Query: {sql}\nError: {error}"
                continue

            checks.append(CheckResult("database", True))
            message = f"Showing the first {len(data.rows)} rows" if data.truncated else ""
            return finish(Status.ANSWERED, message, sql=sql, columns=data.columns, rows=mask_rows(data.rows))

        return finish(Status.ERROR, "The query failed twice, try asking in another way", sql=sql)


def create_pipeline():
    if not DATABASE_PATH.exists():
        build_database(DATABASE_PATH)
    return Pipeline(create_writer(), QueryRunner(DATABASE_PATH), AuditLog(LOG_PATH))
