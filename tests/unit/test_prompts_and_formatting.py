from types import SimpleNamespace

import pytest

from shopsql.adapters.llm import GeminiClient
from shopsql.errors import LLMError
from shopsql.formatting import describe_result, parse_sql_reply
from shopsql.prompts import build_sql_prompt


def test_prompt_has_no_private_columns():
    prompt = build_sql_prompt("one?")
    assert "email" not in prompt
    assert "phone" not in prompt


def test_reply_is_parsed():
    assert parse_sql_reply("```sql\nSELECT 1\n```") == "SELECT 1"
    assert parse_sql_reply("CANNOT_ANSWER") is None


def test_plain_descriptions():
    assert describe_result(["n"], []) == "No matching data was found."
    assert describe_result(["n"], [(1,), (2,)]) == "Found 2 rows."


@pytest.mark.parametrize("text", ["", None])
def test_empty_reply_is_an_error(text):
    models = SimpleNamespace(generate_content=lambda **_: SimpleNamespace(text=text))
    with pytest.raises(LLMError):
        GeminiClient(SimpleNamespace(models=models), "test-model").complete("hi")
