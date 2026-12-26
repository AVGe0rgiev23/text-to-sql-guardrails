import pytest

from shopsql.sql_writer import SqlWriter, WriterError
from tests.fakes import FakeClient


def make_writer(*replies):
    client = FakeClient(*replies)
    return SqlWriter(client, "test-model"), client


def test_code_fences_are_removed():
    writer, _ = make_writer("```sql\nSELECT 1\n```")
    assert writer.write("one?") == "SELECT 1"


def test_cannot_answer():
    writer, _ = make_writer("CANNOT_ANSWER")
    assert writer.write("What is the weather?") is None


def test_prompt_has_no_private_columns():
    writer, client = make_writer("SELECT 1")
    writer.write("one?")
    assert "email" not in client.prompts[0]
    assert "phone" not in client.prompts[0]


@pytest.mark.parametrize("reply", [RuntimeError("limit reached"), "", None])
def test_problems_become_writer_errors(reply):
    writer, _ = make_writer(reply)
    with pytest.raises(WriterError):
        writer.write("one?")
