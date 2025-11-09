# app/main.py

from fastapi import FastAPI
from app.config import settings
from app.routers import llm, data

app = FastAPI(title=settings.APP_NAME)

# include routers
app.include_router(llm.router)
app.include_router(data.router)


# try to init ClickHouse, but don't crash the app if it fails
try:
    from app.db.clickhouse import ensure_tables

    ensure_tables()
except Exception as e:
    print("ClickHouse init failed:", e)


@app.get("/")
def root():
    return {
        "message": "AI Data Engineering API is running",
        "endpoints": ["/llm/completion", "/data/upload-csv", "/data/list-files"],
    }

