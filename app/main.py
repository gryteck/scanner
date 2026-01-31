import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.endpoints import router as api_router
from app.api.ping import router as ping_router
from app.config import settings
from app.core.logger import init_loggers
from app.dao.postgres.connection import init_db
from app.dao.worker.watcher import MinIOWatcher
from app.services.documents import DocService, get_doc_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Контекст жизненного циска приложения"""
    # Создание таблиц при старте
    await init_db()

    doc_service = DocService()

    app.dependency_overrides[get_doc_service] = doc_service

    logger = init_loggers(
        settings.TITTLE,
        settings.LOG_LEVEL,
        settings.LOCAL,
    )

    logger.info("Application `%s` is starting...", settings.TITTLE)

    # Проверка подключения к MinIO
    if not doc_service.minio.check_minio_connection():
        logger.warning("Не удалось подключиться к MinIO. Повторная попытка через 5 секунд...")
        await asyncio.sleep(5)
        if not doc_service.minio.check_minio_connection():
            logger.error("Не удалось подключиться к MinIO после повторной попытки")
        else:
            doc_service.minio.ensure_folders_exist()
    else:
        # Инициализация MinIO (создание bucket и папок)
        doc_service.minio.ensure_folders_exist()
        logger.info("Minio connected")

    # Запуск вотчера в фоновом режиме
    watcher = MinIOWatcher()
    watcher_task = asyncio.create_task(watcher.watch_folder())

    yield

    # Остановка вотчера при завершении
    watcher_task.cancel()
    try:
        await watcher_task
    except asyncio.CancelledError:
        pass


# Создаем экземпляр FastAPI
app = FastAPI(
    title="PDF Processor API",
    description="Сервис для обработки PDF файлов из MinIO",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_router, prefix="/api/v1")
app.include_router(ping_router)
