# app/config.py

from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "AI Data Engineering API"

    # LLM server (your llama.cpp / local endpoint)
    LLM_ENDPOINT: str = "http://127.0.0.1:9010/completion"

    # ClickHouse (HTTP)
    CLICKHOUSE_HOST: str = "localhost"
    CLICKHOUSE_PORT: int = 8123
    CLICKHOUSE_USER: str = "default"
    CLICKHOUSE_PASSWORD: str = "saqaw20"          # put your real password here or in .env
    CLICKHOUSE_DATABASE: str = "ai_data_engg"

    # DuckDB storage on HDD
    DUCKDB_PATH: Path = Path("/media/waqasm86/External2/seaweedfs/uploads/ai_data_engg.duckdb")

    class Config:
        env_file = ".env"


settings = Settings()

