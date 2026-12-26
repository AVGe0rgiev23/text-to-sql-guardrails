TABLES = {
    "customers": ["id", "name", "city", "email", "phone"],
    "products": ["id", "name", "category", "price"],
    "orders": ["id", "customer_id", "order_date", "status"],
    "order_items": ["order_id", "product_id", "quantity"],
}

PRIVATE_COLUMNS = {"email", "phone"}

CITIES = ["Sofia", "Plovdiv", "Varna", "Burgas", "Ruse"]
CATEGORIES = ["Electronics", "Books", "Kitchen", "Toys", "Sports"]
STATUSES = ["pending", "shipped", "delivered", "cancelled"]


def public_columns(table):
    return [column for column in TABLES[table] if column not in PRIVATE_COLUMNS]


def describe_public_schema():
    return "\n".join(f"{table}({', '.join(public_columns(table))})" for table in TABLES)


def describe_values():
    return "\n".join([
        "order_date is text in the format YYYY-MM-DD, all dates are in 2025",
        f"city is one of: {', '.join(CITIES)}",
        f"category is one of: {', '.join(CATEGORIES)}",
        f"status is one of: {', '.join(STATUSES)}",
        "the money spent on an order item is quantity * price",
    ])
