"""Builds the portfolio database from data/*.csv and runs the queries in sql/queries."""

import csv
import json
import sqlite3
import threading
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent

# Parents come before children, so foreign keys hold while loading.
TABLES = [
    "roles", "achievements", "projects", "project_details", "education", "skills",
    "evidence", "target_roles", "target_requirements",
]


# All visitors share one connection, and SQLite cannot serve two threads on it at once.
_lock = threading.Lock()


def build_database() -> sqlite3.Connection:
    """Create an in-memory database. Any invalid CSV row raises an error."""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
    for table in TABLES:
        with open(ROOT / f"data/{table}.csv", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            columns = next(reader)
            rows = [[value or None for value in row] for row in reader if row]
        marks = ", ".join("?" * len(columns))
        conn.executemany(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})", rows)
    conn.executescript((ROOT / "sql/views.sql").read_text(encoding="utf-8"))
    conn.commit()
    return conn


def query_text(name: str) -> str:
    return (ROOT / f"sql/queries/{name}.sql").read_text(encoding="utf-8")


def read(conn: sqlite3.Connection, sql: str, params=None) -> pd.DataFrame:
    with _lock:
        return pd.read_sql_query(sql, conn, params=params)


def run_query(conn: sqlite3.Connection, name: str, **params) -> pd.DataFrame:
    return read(conn, query_text(name), params)


def fit(conn: sqlite3.Connection, requirements: list[dict]) -> pd.DataFrame:
    return run_query(conn, "fit", requirements=json.dumps(requirements))
