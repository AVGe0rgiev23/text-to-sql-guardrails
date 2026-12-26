import sqlite3
import time
from contextlib import closing
from pathlib import Path
from typing import Protocol

from shopsql.config import MAX_ROWS, TIMEOUT_SECONDS
from shopsql.errors import QueryBlocked, QueryError, QueryTimeout
from shopsql.models import QueryResult
from shopsql.schema import TABLES, public_columns

MAX_VALUE_BYTES = 1_000_000


class Database(Protocol):
    def run(self, sql: str) -> QueryResult: ...


def can_read(table, column):
    if table not in TABLES:
        return False
    return column == "" or column in public_columns(table)


class SqliteDatabase:
    def __init__(self, path, max_rows=MAX_ROWS, timeout=TIMEOUT_SECONDS):
        self.path = Path(path)
        self.max_rows = max_rows
        self.timeout = timeout

    def _connect(self):
        uri = f"{self.path.resolve().as_uri()}?mode=ro"
        connection = sqlite3.connect(uri, uri=True)
        connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, MAX_VALUE_BYTES)
        return connection

    def run(self, sql):
        denied = []

        def authorize(action, first, second, database_name, source):
            if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION):
                return sqlite3.SQLITE_OK
            if action == sqlite3.SQLITE_READ and can_read(first, second):
                return sqlite3.SQLITE_OK
            denied.append(f"{first}.{second}" if second else str(first))
            return sqlite3.SQLITE_DENY

        with closing(self._connect()) as connection:
            deadline = time.monotonic() + self.timeout
            connection.set_authorizer(authorize)
            connection.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
            try:
                cursor = connection.execute(sql)
                rows = cursor.fetchmany(self.max_rows + 1)
            except sqlite3.Error as error:
                if denied:
                    raise QueryBlocked(f"The database refused access to {denied[0]}") from error
                if time.monotonic() > deadline:
                    raise QueryTimeout(f"The query took more than {self.timeout} seconds") from error
                raise QueryError(str(error)) from error

        if cursor.description is None:
            raise QueryError("The query returned nothing to show")
        columns = [column[0] for column in cursor.description]
        return QueryResult(columns, rows[:self.max_rows], len(rows) > self.max_rows)
