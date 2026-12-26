from streamlit.testing.v1 import AppTest

from shopsql import pipeline as pipeline_module
from shopsql.audit_log import AuditLog
from shopsql.pipeline import Pipeline
from shopsql.runner import QueryRunner
from shopsql.sql_writer import SqlWriter
from tests.fakes import FakeClient


def test_app_shows_an_answer(database, tmp_path, monkeypatch):
    writer = SqlWriter(FakeClient("SELECT COUNT(*) FROM orders"), "test-model")
    fake = Pipeline(writer, QueryRunner(database), AuditLog(tmp_path / "history.jsonl"))
    monkeypatch.setattr(pipeline_module, "create_pipeline", lambda: fake)

    app = AppTest.from_file("../app.py").run()
    app.text_input[0].input("How many orders?")
    app.button[0].click().run()

    assert not app.exception
    assert app.success
    assert "COUNT" in app.code[0].value
    assert app.dataframe[0].value.iloc[0, 0] == 200
