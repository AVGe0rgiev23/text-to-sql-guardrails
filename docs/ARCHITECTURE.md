# Architecture

Plain functions and typed data for the logic. Classes only where something outside the program is involved.

## Flow

```
question
  -> redact_text            function
  -> QUESTION_CHECKS        functions
  -> build_sql_prompt       function
  -> LLMClient.complete     adapter
  -> parse_sql_reply        function
  -> check_sql              functions
  -> Database.run           adapter
  -> redact_rows            function
  -> build_answer_prompt    function
  -> LLMClient.complete     adapter
  -> check_grounding        function
  -> build_audit_record     function
  -> AuditSink.write        adapter
```

## Folders

```
shopsql/
  models.py           typed data passed between stages
  errors.py
  schema.py           allowed and private columns
  prompts.py          text in, prompt out
  formatting.py       reply parsing, plain answers, audit records
  pipeline.py         the order of the steps
  factory.py          builds the real adapters
  adapters/
    llm.py            LLMClient, GeminiClient
    database.py       Database, SqliteDatabase
    audit.py          AuditSink, JsonlAuditLog
  guardrails/
    base.py           run_checks
    question.py       length, injection
    sql.py            read only, tables, columns
    pii.py            redaction
    grounding.py      numbers in the answer must come from the data
tests/
  unit/               fakes only, no database and no AI
  integration/        temporary SQLite database, fake AI
```

## Rules

- Guardrails take values and return values. They never read files or call services.
- `pipeline.py` knows the adapters only by their methods, so any object with the same methods works.
- An invented column can be retried once. Anything unsafe is never retried.
- There is no conversation memory: each question stands alone.
