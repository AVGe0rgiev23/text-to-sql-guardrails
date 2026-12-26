import pytest

from shopsql.adapters.database import SqliteDatabase
from shopsql.errors import QueryBlocked, QueryError, QueryTimeout


@pytest.fixture
def db(database):
    return SqliteDatabase(database)


def test_count_works(db):
    assert db.run("SELECT COUNT(*) FROM customers").rows == [(50,)]


@pytest.mark.parametrize("sql", [
    "DELETE FROM orders",
    "UPDATE products SET price = 0",
    "DROP TABLE customers",
    "SELECT email FROM customers",
    "SELECT email AS nickname FROM customers",
    "SELECT * FROM customers",
    "SELECT name FROM sqlite_master",
    "WITH t AS (SELECT phone AS p FROM customers) SELECT p FROM t",
    "ATTACH DATABASE ':memory:' AS extra",
])
def test_unsafe_queries_are_refused(db, sql):
    with pytest.raises(QueryBlocked):
        db.run(sql)


def test_two_statements_are_refused(db):
    with pytest.raises(QueryError):
        db.run("SELECT 1; SELECT 2")


def test_unknown_column_is_an_error(db):
    with pytest.raises(QueryError):
        db.run("SELECT salary FROM customers")


def test_rows_are_limited(db):
    result = db.run("SELECT quantity FROM order_items")
    assert len(result.rows) == 100
    assert result.truncated


def test_slow_query_is_stopped(database):
    db = SqliteDatabase(database, timeout=0.2)
    sql = "SELECT COUNT(*) FROM order_items a, order_items b, order_items c, order_items d"
    with pytest.raises(QueryTimeout):
        db.run(sql)
