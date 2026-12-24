import sqlite3
from threading import Lock

CURRENT_USER = 'alice'
SCHEMA = '''
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS invoices;

CREATE TABLE products (name TEXT, price INTEGER, released INTEGER);
CREATE TABLE users (name TEXT, api_key TEXT);
CREATE TABLE invoices (id INTEGER, owner TEXT, item TEXT, total INTEGER);

INSERT INTO products VALUES ('Desk lamp', 40, 1), ('Floor lamp', 95, 1), ('Secret prototype', 999, 0);
INSERT INTO users VALUES ('alice', 'lab-alice-11aa'), ('admin', 'lab-admin-99zz');
INSERT INTO invoices VALUES (1001, 'alice', 'Desk lamp', 40), (1002, 'bob', 'Floor lamp', 95);
'''

comments = []
profile = {}
lock = Lock()
db = sqlite3.connect(':memory:', check_same_thread=False)
db.row_factory = sqlite3.Row


def reset():
    comments[:] = [('bob', 'Does it come in blue?')]
    profile.clear()
    profile.update(name='alice', city='Rabat', role='customer')
    with lock:
        db.executescript(SCHEMA)


def rows(sql, *values):
    try:
        with lock:
            return [dict(row) for row in db.execute(sql, values)]
    except (sqlite3.Error, sqlite3.Warning) as error:
        return f'Database error: {error}'
