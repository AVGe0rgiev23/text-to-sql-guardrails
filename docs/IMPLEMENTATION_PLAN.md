# Implementation Plan

Status: waiting for approval. See the [build plan](BUILD_PLAN.md).

## 1. Folder layout

```
.
|-- app.py                     web page
|-- cli.py                     ask questions in the terminal
|-- requirements.txt
|-- .env.example               GEMINI_API_KEY=  GEMINI_MODEL=
|-- shopsql/
|   |-- config.py              limits and paths
|   |-- schema.py              allowed tables and columns, private columns
|   |-- results.py             CheckResult, QueryResult, PipelineResult
|   |-- seed.py                builds the sample database
|   |-- runner.py              QueryRunner
|   |-- sql_guard.py
|   |-- sql_writer.py          SqlWriter (the only file that talks to the AI)
|   |-- input_guard.py
|   |-- output_guard.py
|   |-- pipeline.py            Pipeline
|   `-- audit_log.py
|-- tests/                     one test file per module
`-- eval/
    |-- questions.json         20 questions with correct SQL
    |-- attacks.json           15 attack questions
    `-- run_eval.py
```

## 2. How one question flows

```
Pipeline.ask(question)
  |
  |-- check_question(question) ------ fail --> blocked
  |-- writer.write(question) -------- None --> cannot_answer
  |-- check_sql(sql) ---------------- fail --> blocked        (no retry)
  |-- runner.run(sql) --------------- SQL error --> write again, once,
  |                                                 then check_sql again
  |-- mask_rows(rows)
  `-- log, return PipelineResult --> answered
```

## 3. Interfaces

| File | Function or class | Returns |
|---|---|---|
| results.py | `CheckResult(name, passed, reason)` | |
| results.py | `QueryResult(columns, rows, truncated)` | |
| results.py | `PipelineResult(status, message, sql, columns, rows, checks)` | status: answered, blocked, cannot_answer, error |
| seed.py | `build_database(path, seed=42)` | nothing |
| runner.py | `QueryRunner(path).run(sql)` | `QueryResult`, or raises `QueryBlocked`, `QueryTimeout`, `QueryError` |
| sql_guard.py | `check_sql(sql)` | `CheckResult` |
| sql_writer.py | `SqlWriter(client, model).write(question, previous_error=None)` | SQL text, or `None` |
| input_guard.py | `check_question(question)` | `CheckResult` |
| output_guard.py | `mask_rows(rows)` | cleaned rows |
| pipeline.py | `Pipeline(writer, runner, log).ask(question)` | `PipelineResult` |
| audit_log.py | `AuditLog(path).write(question, result)` | nothing |

## 4. Coding order

Each step ends with passing tests and one commit.

### Step 1: Setup
- `requirements.txt`: sqlglot, google-genai, streamlit, python-dotenv, pytest
- `.env.example`, `config.py` (MAX_QUESTION=300, MAX_ROWS=100, TIMEOUT_SECONDS=5)

### Step 2: Sample database
- `schema.py`, `seed.py` with a fixed random seed and fixed dates, fake emails on `example.com`
- Tests: row counts, links between tables, same seed gives same data

### Step 3: Query runner
- Open with `file:shop.db?mode=ro` (URI mode)
- `set_authorizer`: allow only select, functions, and reads of allowed columns. An empty column name (as in `COUNT(*)`) is allowed for allowed tables
- `set_progress_handler` for the time limit, `fetchmany(MAX_ROWS + 1)` for the row limit
- Tests: write is refused, private column is refused even with an alias, `COUNT(*)` works, slow query stops

### Step 4: SQL guard
- Parse with `sqlglot` using the SQLite dialect. Text that does not parse is blocked
- Exactly one statement, a read query, no write node anywhere inside it
- Tables must be allowed (names defined by `WITH` are fine)
- Block private columns and `*` in a select list. `COUNT(*)` stays allowed
- Block recursive queries
- Tests: 15 bad statements and several good ones

### Step 5: SQL writer
- Prompt holds the public schema, the rules and the question
- Model answers with one SQL query or `CANNOT_ANSWER`
- Strip Markdown code fences
- The client is passed in, so tests use a fake one and need no key
- API errors and usage limits become a clear `error` result

### Step 6: Guards, pipeline, log
- `input_guard.py`, `output_guard.py`, `pipeline.py`, `audit_log.py` (one JSON line per question, no result rows)
- `cli.py`
- Tests: every status, retry happens once, a block is never retried

### Step 7: Web page
- Question box, status message, SQL, result table, list of checks, history

### Step 8: Evaluation and documentation
- `run_eval.py` compares result values of generated and correct SQL (column names ignored, row order only matters when the question asks for it)
- Record the scores and how to run the app in `README.md`

## 5. Commands the finished project will support

```bash
pip install -r requirements.txt
python -m shopsql.seed
python cli.py "How many orders were placed in March?"
streamlit run app.py
pytest
python eval/run_eval.py
```
