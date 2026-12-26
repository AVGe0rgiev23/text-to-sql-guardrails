from streamlit.testing.v1 import AppTest

from shopsql import factory
from shopsql.adapters.audit import JsonlAuditLog
from shopsql.adapters.database import SqliteDatabase
from shopsql.pipeline import Pipeline
from tests.fakes import FakeLLM


def test_app_shows_an_answer(database, tmp_path, monkeypatch):
    llm = FakeLLM("SELECT COUNT(*) FROM orders", "There are 200 orders.")
    fake = Pipeline(llm, SqliteDatabase(database), JsonlAuditLog(tmp_path / "history.jsonl"))
    monkeypatch.setattr(factory, "create_pipeline", lambda: fake)

    app = AppTest.from_file("../../app.py").run()
    app.text_input[0].input("How many orders?")
    app.button[0].click().run()

    assert not app.exception
    assert app.success[0].value == "There are 200 orders."
    assert "COUNT" in app.code[0].value
    assert app.dataframe[0].value.iloc[0, 0] == 200
