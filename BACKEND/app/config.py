import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    PORT: int = 5000
    HOST: str = "0.0.0.0"
    GEMINI_API_KEY: str = ""
    
    DATA_DIR: Path = BASE_DIR / "data"
    NETCDF_DIR: Path = BASE_DIR / "data" / "netcdf"
    PARQUET_DIR: Path = BASE_DIR / "data" / "parquet"
    DB_PATH: Path = BASE_DIR / "data" / "db" / "oceana.duckdb"
    VECTOR_DIR: Path = BASE_DIR / "data" / "vectors"
    
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "*"
    ]

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Ensure directories exist
for p in [settings.DATA_DIR, settings.NETCDF_DIR, settings.PARQUET_DIR, settings.DB_PATH.parent, settings.VECTOR_DIR]:
    p.mkdir(parents=True, exist_ok=True)
