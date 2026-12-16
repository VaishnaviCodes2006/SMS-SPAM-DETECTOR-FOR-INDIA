import os
import sqlite3
from contextlib import closing

DB_PATH = os.environ.get("USERS_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db"))


def query(sql, args=()):
    with closing(sqlite3.connect(DB_PATH)) as con, con:
        return con.execute(sql, args).fetchall()


query("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
         password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
query("""CREATE TABLE IF NOT EXISTS logins (id INTEGER PRIMARY KEY, username TEXT NOT NULL,
         logged_in_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
