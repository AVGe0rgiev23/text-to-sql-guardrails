import sqlite3

from shopsql.seed import build_database


def fetch(path, sql):
    connection = sqlite3.connect(path)
    rows = connection.execute(sql).fetchall()
    connection.close()
    return rows


def test_row_counts(database):
    expected = {"customers": 50, "products": 30, "orders": 200, "order_items": 500}
    for table, count in expected.items():
        assert fetch(database, f"SELECT COUNT(*) FROM {table}") == [(count,)]


def test_links_between_tables(database):
    assert fetch(database, "PRAGMA foreign_key_check") == []


def test_same_seed_gives_same_data(database, tmp_path):
    other = tmp_path / "other.db"
    build_database(other)
    sql = "SELECT * FROM order_items ORDER BY order_id, product_id"
    assert fetch(database, sql) == fetch(other, sql)
