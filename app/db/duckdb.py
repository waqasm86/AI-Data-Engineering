# app/db/duckdb.py

from pathlib import Path
import duckdb
from app.config import settings


def get_duckdb_conn():
    dbpath: Path = settings.DUCKDB_PATH
    dbpath.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(dbpath))
    return con

