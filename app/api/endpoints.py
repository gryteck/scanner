from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.dto.schemas import ChunkBase, DocumentBase
from app.services.documents import DocService, get_doc_service

router = APIRouter()


@router.post("/upload/")
async def upload_pdf(doc_service: Annotated[DocService, Depends(get_doc_service)], file: UploadFile = File(...)):
    """Загрузка PDF файла напрямую через API"""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Только PDF файлы")

    await doc_service.upload_file(file)


@router.get("/documents/", response_model=list[DocumentBase])
async def get_documents(doc_service: Annotated[DocService, Depends(get_doc_service)], skip: int = 0, limit: int = 100):
    """Получить список документов"""
    return await doc_service.get_documents(skip=skip, limit=limit)


@router.get("/documents/{document_id}", response_model=DocumentBase)
async def get_document_by_id(doc_service: Annotated[DocService, Depends(get_doc_service)], document_id: UUID):
    """Получить информацию о конкретном документе"""
    return await doc_service.get_doc_by_id(document_id)


@router.get("/search/")
async def search_documents(
    doc_service: Annotated[DocService, Depends(get_doc_service)],
    query: str,
    skip: int = 0,
    limit: int = 50,
):
    """Поиск по имени документов"""
    return await doc_service.search_documents(query, skip=skip, limit=limit)


@router.get("/documents/chunks/{document_id}", response_model=list[ChunkBase])
async def get_document_chunks_by_id(
    doc_service: Annotated[DocService, Depends(get_doc_service)], document_id: UUID, skip: int = 0, limit: int = 50
):
    """Получить информацию о конкретном документе"""
    return await doc_service.get_chunks_by_document_id(document_id, skip=skip, limit=limit)
