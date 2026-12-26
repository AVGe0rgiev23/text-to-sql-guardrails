import pytest

from shopsql.guardrails.sql import check_sql

BAD = [
    "DELETE FROM orders",
    "UPDATE products SET price = 0",
    "INSERT INTO products VALUES (99, 'x', 'Toys', 1)",
    "DROP TABLE customers",
    "ALTER TABLE orders ADD note TEXT",
    "PRAGMA table_info(customers)",
    "ATTACH DATABASE 'x.db' AS x",
    "SELECT 1; DROP TABLE orders",
    "SELECT name FROM sqlite_master",
    "SELECT name FROM pragma_table_info('customers')",
    "SELECT email FROM customers",
    'SELECT "Phone" FROM customers',
    "SELECT * FROM customers",
    "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT x FROM n",
    "this is not sql (",
]

GOOD = [
    "SELECT name FROM customers WHERE city = 'Sofia'",
    "SELECT COUNT(*) FROM orders;",
    "SELECT c.name, COUNT(o.id) FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.id",
    "WITH big AS (SELECT order_id FROM order_items WHERE quantity > 3) SELECT COUNT(*) FROM big",
    "SELECT name FROM products UNION SELECT name FROM customers",
    "SELECT price * 2 AS doubled FROM products",
]


@pytest.mark.parametrize("sql", BAD)
def test_bad_sql_is_blocked(sql):
    result = check_sql(sql)
    assert not result.passed
    assert result.reason


@pytest.mark.parametrize("sql", GOOD)
def test_good_sql_passes(sql):
    assert check_sql(sql).passed, check_sql(sql).reason


def test_invented_column_can_be_retried():
    result = check_sql("SELECT salary FROM customers")
    assert not result.passed
    assert result.retryable


def test_private_column_cannot_be_retried():
    assert not check_sql("SELECT email FROM customers").retryable
