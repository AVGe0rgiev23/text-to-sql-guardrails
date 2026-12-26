# Text-to-SQL with Guardrails

Ask a question about an online shop's data in plain English. An AI model writes the SQL, and Python checks it before it touches the database.

```
question -> input guard -> SQL writer (AI) -> SQL guard -> read-only runner -> output guard -> answer
```

## Setup

You need Python 3.11 or newer and a Gemini API key from [Google AI Studio](https://aistudio.google.com).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows activate with `.venv\Scripts\activate`.

Open `.env` and fill in `GEMINI_API_KEY` and `GEMINI_MODEL` (pick a current free Flash model from the Gemini models page).

## Run

```bash
python -m shopsql.seed
python cli.py "How many orders were placed in March 2025?"
streamlit run app.py
```

## Tests

```bash
pytest
python -m eval.run_eval
```

`pytest` uses a fake AI, so it needs no key. The evaluation calls the real model.

## Guardrails

| Layer | What it does |
|---|---|
| Input guard | Refuses empty, very long and obvious trick questions |
| SQL guard | Allows one SELECT on known tables, without private columns or `*` |
| Database | Read-only, permission check per column, 5 second limit, 100 rows |
| Output guard | Hides anything shaped like an email or phone number |

## Known limits

- A query can be safe and still answer the wrong question, so read the SQL.
- The input guard is easy to get around. The real protection is the SQL guard and the read-only database.
- Accuracy with the real model has not been measured yet.

Only made-up data is used. Never commit an API key.

## Project notes

- [Build plan](docs/BUILD_PLAN.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
