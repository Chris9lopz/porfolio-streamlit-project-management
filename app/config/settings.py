from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    repository: str = os.getenv("APP_REPOSITORY", "csv").lower()
    data_dir: Path = Path(os.getenv("APP_DATA_DIR", BASE_DIR / "data"))
    sqlite_path: Path = Path(os.getenv("APP_SQLITE_PATH", BASE_DIR / "data" / "app.db"))
    default_user: str = os.getenv("APP_DEFAULT_USER", "local.dev")
    snowflake_account: str | None = os.getenv("SNOWFLAKE_ACCOUNT")
    snowflake_user: str | None = os.getenv("SNOWFLAKE_USER")
    snowflake_password: str | None = os.getenv("SNOWFLAKE_PASSWORD")
    snowflake_database: str | None = os.getenv("SNOWFLAKE_DATABASE")
    snowflake_schema: str | None = os.getenv("SNOWFLAKE_SCHEMA")
    snowflake_warehouse: str | None = os.getenv("SNOWFLAKE_WAREHOUSE")


settings = Settings()
