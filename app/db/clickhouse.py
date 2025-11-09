# app/db/clickhouse.py

import httpx
from app.config import settings

CLICKHOUSE_HTTP_URL = f"http://{settings.CLICKHOUSE_HOST}:{settings.CLICKHOUSE_PORT}/"


def _auth():
    # Only send auth if password is set
    if settings.CLICKHOUSE_USER and settings.CLICKHOUSE_PASSWORD:
        return (settings.CLICKHOUSE_USER, settings.CLICKHOUSE_PASSWORD)
    return None


def _base_params() -> dict:
    params: dict[str, str] = {}
    if settings.CLICKHOUSE_DATABASE:
        params["database"] = settings.CLICKHOUSE_DATABASE
    return params


def ch_query(sql: str) -> str:
    resp = httpx.post(
        CLICKHOUSE_HTTP_URL,
        content=sql.encode("utf-8"),
        params=_base_params(),
        headers={"Content-Type": "text/plain"},
        auth=_auth(),
        timeout=30.0,
    )
    resp.raise_for_status()
    return resp.text


def ch_exec(sql: str) -> None:
    _ = ch_query(sql)


def ensure_tables() -> None:
    """
    1) make sure DB exists
    2) make sure our table exists
    """
    # 1) create database (this call can't use ?database= because DB might not exist)
    create_db_sql = f"CREATE DATABASE IF NOT EXISTS {settings.CLICKHOUSE_DATABASE}"
    resp = httpx.post(
        CLICKHOUSE_HTTP_URL,
        content=create_db_sql.encode("utf-8"),
        headers={"Content-Type": "text/plain"},
        auth=_auth(),
        timeout=30.0,
    )
    resp.raise_for_status()

    # 2) create table
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS ingested_files (
        filename String,
        stored_path String,
        rows UInt64,
        created_at DateTime DEFAULT now()
    ) ENGINE = MergeTree()
    ORDER BY (created_at, filename)
    """
    ch_exec(create_table_sql)
