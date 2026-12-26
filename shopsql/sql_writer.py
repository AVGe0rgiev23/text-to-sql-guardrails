import os

from dotenv import load_dotenv
from google import genai

from shopsql.schema import describe_public_schema, describe_values

CANNOT_ANSWER = "CANNOT_ANSWER"

PROMPT = """You turn a question about an online shop into one SQLite query.

Tables:
{schema}

Facts about the data:
{values}

Rules:
- Write exactly one SELECT query.
- Use only the tables and columns listed above.
- Name every column, never use *, except in COUNT(*).
- Select only the columns the question asks for.
- If the question cannot be answered from these tables, reply with {cannot}.
- Reply with the SQL only, without any explanation.

Question: {question}
"""


class WriterError(Exception):
    pass


def clean_reply(text):
    lines = [line for line in text.strip().splitlines() if not line.strip().startswith("```")]
    return "\n".join(lines).strip()


class SqlWriter:
    def __init__(self, client, model):
        self.client = client
        self.model = model

    def _build_prompt(self, question, previous_error):
        prompt = PROMPT.format(
            schema=describe_public_schema(),
            values=describe_values(),
            cannot=CANNOT_ANSWER,
            question=question,
        )
        if previous_error:
            prompt += f"\nYour last query did not work. Fix it.\n{previous_error}\n"
        return prompt

    def write(self, question, previous_error=None):
        prompt = self._build_prompt(question, previous_error)
        try:
            response = self.client.models.generate_content(model=self.model, contents=prompt)
        except Exception as error:
            raise WriterError(f"The AI service failed: {error}") from error

        sql = clean_reply(response.text or "")
        if not sql:
            raise WriterError("The AI service sent an empty reply")
        if CANNOT_ANSWER in sql:
            return None
        return sql


def create_writer():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")
    if not api_key or not model:
        raise WriterError("Set GEMINI_API_KEY and GEMINI_MODEL in the .env file")
    return SqlWriter(genai.Client(api_key=api_key), model)
