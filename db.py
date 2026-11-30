import time
from contextlib import contextmanager
from datetime import datetime

import mysql.connector
from mysql.connector import Error as MySQLError
from mysql.connector import pooling

from config import DB_CONFIG, DB_NAME


class DatabaseUnavailable(Exception):
    pass


_pool: pooling.MySQLConnectionPool | None = None
_last_sync: datetime | None = None


def _get_pool() -> pooling.MySQLConnectionPool:
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="hospital_pool",
            pool_size=5,
            pool_reset_session=True,
            database=DB_NAME,
            autocommit=False,
            **DB_CONFIG,
        )
    return _pool


@contextmanager
def get_connection(retries: int = 3, backoff: float = 0.5):
    global _last_sync
    last_error = None
    conn = None
    for attempt in range(retries):
        try:
            conn = _get_pool().get_connection()
            break
        except MySQLError as exc:
            last_error = exc
            time.sleep(backoff * (2 ** attempt))
    if conn is None:
        raise DatabaseUnavailable(f"Could not connect to MySQL: {last_error}") from last_error

    try:
        yield conn
        conn.commit()
        _last_sync = datetime.now()
    except Exception:
        try:
            conn.rollback()
        except MySQLError:
            pass
        raise
    finally:
        conn.close()


def query(sql: str, params: tuple | None = None) -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        cur.close()
        return rows


def execute(sql: str, params: tuple | None = None) -> tuple[int, int]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        result = (cur.lastrowid, cur.rowcount)
        cur.close()
        return result


def ping() -> bool:
    try:
        query("SELECT 1 AS ok")
        return True
    except Exception:
        return False


def last_sync() -> datetime | None:
    return _last_sync


def server_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except MySQLError as exc:
        raise DatabaseUnavailable(f"Could not connect to MySQL server: {exc}") from exc
