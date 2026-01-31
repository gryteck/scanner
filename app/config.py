import pathlib

from dotenv import dotenv_values
from pydantic_settings import BaseSettings

env_path = pathlib.Path(__file__).cwd().parent.parent / ".env"
env_values = dotenv_values(env_path)


class Settings(BaseSettings):
    LOCAL: bool = False
    LOG_LEVEL: str = "DEBUG"

    TITTLE: str = "PDF-Processor"

    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_BUCKET: str = "documents"
    MINIO_REGION: str = "us-east-1"
    MINIO_SECURE: bool = False

    WATCH_FOLDER: str = "uploads/pdf"
    PROCESSED_FOLDER: str = "processed"
    ERROR_FOLDER: str = "errors"

    DATABASE_URL: str = "postgresql+asyncpg://user:password@db:5432/pdfdb"

    POLL_INTERVAL: int = 5
    MAX_FILE_SIZE: int = 50 * 1024 * 1024

    class Config:
        env_file = ".env"


settings = Settings()
