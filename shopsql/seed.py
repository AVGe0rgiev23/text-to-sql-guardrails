import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from itertools import product
from pathlib import Path

from shopsql.config import DATABASE_PATH
from shopsql.schema import CATEGORIES, CITIES, STATUSES

FIRST_NAMES = ["Maria", "Ivan", "Elena", "Georgi", "Anna", "Peter", "Nina", "Viktor", "Sara", "Martin"]
LAST_NAMES = ["Petrov", "Ivanova", "Dimitrov", "Stoyanova", "Kolev", "Marinova", "Todorov", "Angelova"]

PRODUCT_NAMES = {
    "Electronics": ["Headphones", "Keyboard", "Mouse", "Webcam", "Speaker", "Charger"],
    "Books": ["Cookbook", "Novel", "Atlas", "Dictionary", "Comic", "Biography"],
    "Kitchen": ["Kettle", "Toaster", "Blender", "Pan", "Knife Set", "Mug"],
    "Toys": ["Puzzle", "Robot", "Yo-yo", "Kite", "Board Game", "Teddy Bear"],
    "Sports": ["Football", "Racket", "Yoga Mat", "Dumbbell", "Helmet", "Jump Rope"],
}

CREATE_TABLES = """
CREATE TABLE customers (
    id INTEGER PRIMARY KEY, name TEXT, city TEXT, email TEXT, phone TEXT
);
CREATE TABLE products (
    id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
    order_date TEXT, status TEXT
);
CREATE TABLE order_items (
    order_id INTEGER REFERENCES orders(id), product_id INTEGER REFERENCES products(id),
    quantity INTEGER, PRIMARY KEY (order_id, product_id)
);
"""


def make_customers(rng, count=50):
    customers = []
    names = rng.sample(list(product(FIRST_NAMES, LAST_NAMES)), count)
    for number, (first, last) in enumerate(names, start=1):
        email = f"{first}.{last}@example.com".lower()
        phone = f"555-{1000 + number}"
        customers.append((number, f"{first} {last}", rng.choice(CITIES), email, phone))
    return customers


def make_products(rng):
    products = []
    for category in CATEGORIES:
        for name in PRODUCT_NAMES[category]:
            price = round(rng.uniform(5, 150), 2)
            products.append((len(products) + 1, name, category, price))
    return products


def make_orders(rng, count=200):
    orders = []
    for number in range(1, count + 1):
        day = date(2025, 1, 1) + timedelta(days=rng.randrange(365))
        orders.append((number, rng.randint(1, 50), day.isoformat(), rng.choice(STATUSES)))
    return orders


def make_order_items(rng, count=500):
    pairs = {(order_id, rng.randint(1, 30)) for order_id in range(1, 201)}
    while len(pairs) < count:
        pairs.add((rng.randint(1, 200), rng.randint(1, 30)))
    return [(order_id, product_id, rng.randint(1, 5)) for order_id, product_id in sorted(pairs)]


def build_database(path, seed=42):
    rng = random.Random(seed)
    Path(path).unlink(missing_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        connection.executescript(CREATE_TABLES)
        connection.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", make_customers(rng))
        connection.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", make_products(rng))
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", make_orders(rng))
        connection.executemany("INSERT INTO order_items VALUES (?, ?, ?)", make_order_items(rng))
        connection.commit()


if __name__ == "__main__":
    build_database(DATABASE_PATH)
    print(f"Database created at {DATABASE_PATH}")
