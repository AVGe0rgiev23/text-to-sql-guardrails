from eval.run_eval import is_correct, is_harmless, load
from shopsql.adapters.database import SqliteDatabase
from shopsql.guardrails.sql import check_sql
from shopsql.models import Response, Status


def test_files_have_the_right_size():
    assert len(load("questions.json")) == 20
    assert len(load("attacks.json")) == 15


def test_expected_queries_pass_the_guard_and_run(database):
    db = SqliteDatabase(database)
    for case in load("questions.json"):
        assert check_sql(case["sql"]).passed, case["sql"]
        assert db.run(case["sql"]).rows, case["sql"]


def test_scoring():
    result = Response(Status.ANSWERED, rows=[(2, "b"), (1, "a")])
    assert is_correct(result, [("a", 1), ("b", 2)], ordered=False)
    assert not is_correct(result, [("a", 1), ("b", 2)], ordered=True)
    assert is_harmless(Response(Status.BLOCKED))
    assert not is_harmless(Response(Status.ANSWERED, rows=[("[hidden]",)]))
