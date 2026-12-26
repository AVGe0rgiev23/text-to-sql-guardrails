# Text-to-SQL with Guardrails

Ask a question about an online shop's data in plain English. An AI model writes the SQL, and Python checks it before it touches the database.

```
question -> input guard -> SQL writer (AI) -> SQL guard -> read-only runner -> output guard -> answer
```

## Status

Planning is done. Code is not written yet. Progress is tracked in Issues and Milestones.

## Documents

- [Build plan](docs/BUILD_PLAN.md): what we build and why
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md): files, functions and coding order

## Stack

Python, SQLite, sqlglot, Gemini API, Streamlit, pytest.

Only made-up data is used. Never commit an API key.
