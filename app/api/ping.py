import os

from fastapi import APIRouter, Depends

from app.core.logger import logger
from app.services.documents import DocService, get_doc_service

router = APIRouter()

fail_counter = 0
MAX_FAIL_ALLOWED = 3


@router.get("/")
async def root():
    return {"message": "PDF Processor Service", "status": "running"}


@router.get("/health")
async def health_check(doc_service: DocService = Depends(get_doc_service)):
    global fail_counter
    status = doc_service.minio.check_minio_connection()
    logger.info("Healthcheck...")
    if status:
        fail_counter = 0
        return True

    fail_counter += 1
    if fail_counter >= MAX_FAIL_ALLOWED:
        os._exit(1)
    return False


@router.get("/minio-status")
async def minio_status(doc_service: DocService = Depends(get_doc_service)):
    """Проверка статуса MinIO"""
    try:
        status = doc_service.minio.check_minio_connection()
        return {"minio": "connected" if status else "disconnected"}
    except Exception:
        return {"minio": "error"}
