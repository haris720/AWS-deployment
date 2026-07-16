"""
Database access layer.

The backend is the ONLY tier that talks to PostgreSQL. All DB connection
settings come from environment variables so the same code runs unchanged
whether the database is local or on a separate EC2 instance.
"""
import os
from contextlib import contextmanager

import psycopg2
import psycopg2.extras
from psycopg2 import pool

# Read connection settings from the environment (see .env.example).
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "change_me_strong_password")

# A small connection pool avoids opening a new TCP connection per request.
_pool = pool.SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    host=DB_HOST,
    port=DB_PORT,
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
)


@contextmanager
def get_cursor(commit: bool = False):
    """Borrow a connection from the pool and yield a dict cursor."""
    conn = _pool.getconn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        _pool.putconn(conn)


def add_name(name: str) -> dict:
    """Insert a new name and return the created row."""
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO names (name) VALUES (%s) RETURNING id, name, created_at;",
            (name,),
        )
        return cur.fetchone()


def list_names() -> list:
    """Return all names, newest first."""
    with get_cursor() as cur:
        cur.execute("SELECT id, name, created_at FROM names ORDER BY created_at DESC;")
        return cur.fetchall()


def ping() -> bool:
    """Simple connectivity check used by the /health endpoint."""
    with get_cursor() as cur:
        cur.execute("SELECT 1;")
        return cur.fetchone() is not None
