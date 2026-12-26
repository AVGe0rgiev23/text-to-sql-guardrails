import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from shopsql.models import CheckResult
from shopsql.schema import PRIVATE_COLUMNS, TABLES, public_columns

WRITE_NODES = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create,
               exp.Alter, exp.Command, exp.Pragma, exp.Into)


def find_writes(tree):
    if next(tree.find_all(*WRITE_NODES), None):
        return "The query tries to change the database"


def find_recursion(tree):
    for cte in tree.find_all(exp.CTE):
        name = cte.alias_or_name.lower()
        if any(table.name.lower() == name for table in cte.this.find_all(exp.Table)):
            return "Recursive queries are not allowed"


def find_unknown_tables(tree):
    temporary = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
    allowed = set(TABLES) | temporary
    for table in tree.find_all(exp.Table):
        if table.db or table.name.lower() not in allowed:
            return f"Table is not allowed: {table.sql(dialect='sqlite')}"


def find_private_columns(tree):
    for identifier in tree.find_all(exp.Identifier):
        if identifier.name.lower() in PRIVATE_COLUMNS:
            return f"Private column: {identifier.name}"


def find_star(tree):
    for select in tree.find_all(exp.Select):
        for item in select.expressions:
            if item.is_star:
                return "Name the columns instead of using *"


def find_unknown_columns(tree):
    known = {column for table in TABLES for column in public_columns(table)}
    known |= {alias.alias.lower() for alias in tree.find_all(exp.Alias)}
    for table_alias in tree.find_all(exp.TableAlias):
        known |= {column.name.lower() for column in table_alias.columns}
    for column in tree.find_all(exp.Column):
        if column.name.lower() not in known:
            return f"Column does not exist: {column.name}"


RULES = [find_writes, find_recursion, find_unknown_tables, find_private_columns, find_star]


def fail(reason, retryable=False):
    return CheckResult("sql", False, reason, retryable)


def check_sql(sql):
    try:
        parsed = sqlglot.parse(sql, read="sqlite")
    except SqlglotError:
        return fail("This is not valid SQL")

    statements = [item for item in parsed if item is not None and not isinstance(item, exp.Semicolon)]
    if len(statements) != 1:
        return fail("Exactly one statement is allowed")

    tree = statements[0]
    if not isinstance(tree, exp.Query):
        return fail("Only SELECT queries are allowed")

    for rule in RULES:
        reason = rule(tree)
        if reason:
            return fail(reason)

    reason = find_unknown_columns(tree)
    if reason:
        return fail(reason, retryable=True)

    return CheckResult("sql", True)
