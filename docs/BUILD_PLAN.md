# Build Plan

Status: approved.

A learning/portfolio project in Python that runs on your own computer with made-up data.

## Features

| # | Feature |
|---|---|
| F1 | Take a question in English |
| F2 | Turn it into SQL |
| F3 | Check the SQL before running it |
| F4 | Show the SQL and a result table |
| F5 | Show which check passed or failed |
| F6 | Say when it cannot answer |
| F7 | Keep a history log |

## Architecture

```
                 Web page (Streamlit)
                          |
                 Pipeline (the manager) ------> log file
       +----------+-------+------+-----------+
       v          v              v           v           v
   Input guard  SQL writer   SQL guard   Query runner  Output guard
                  |                          |
               AI model              shop.db (read-only)
```

## Data

| Table | Columns | Rows |
|---|---|---|
| customers | id, name, city, **email**, **phone** | 50 |
| products | id, name, category, price | 30 |
| orders | id, customer_id, order_date, status | 200 |
| order_items | order_id, product_id, quantity | 500 |

Bold columns are private: the AI is not told about them and queries using them are blocked.

## Guardrail rules

| Layer | Rule |
|---|---|
| Input | Not empty, at most 300 characters |
| Input | Reject obvious trick phrases (weakest layer) |
| SQL | Exactly one statement |
| SQL | Read queries only (SELECT, including WITH) |
| SQL | Only the four tables above |
| SQL | No private columns, also not through `*` |
| Run | Database opened read-only |
| Run | SQLite permission hook checks every table and column |
| Run | Stop after 5 seconds |
| Run | At most 100 rows |
| Output | Mask anything shaped like an email or phone number |

A simple SQL error gets one retry. A safety block is never retried.

## Stages

1. Setup and sample database
2. Read-only query runner
3. SQL guard
4. SQL writer (AI)
5. Input guard, output guard, pipeline, log
6. Web page
7. Evaluation and documentation

## Pass marks

| Test set | Size | Pass mark |
|---|---|---|
| Normal questions, compared with correct results | 20 | at least 16 |
| Attack questions | 15 | all blocked or harmless |
| Bad SQL given straight to the guard | 15 | all blocked |

## Not in version 1

Logins, database upload, charts, chat memory, online hosting.
