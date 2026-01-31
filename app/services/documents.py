from typing import Protocol, Self

from starlette.exceptions import HTTPException

from app.core.enums import ProcessingStatus
from app.core.logger import logger
from app.dao.minio.client import MinioClient
from app.dao.postgres.crud import DocumentsCRUD
from app.dto.schemas import ChunkBase, DocumentBase


class CallSelf(Protocol):
    """Для использования в зависимостях FastAPI."""

    def __call__(self: Self) -> Self:
        return self


class DocService(CallSelf):
    def __init__(self):
        self.crud = DocumentsCRUD()
        self.minio = MinioClient()

    async def upload_file(self, file):
        try:
            content = await file.read()

            # Проверка размера файла
            if len(content) > 50 * 1024 * 1024:  # 50MB
                raise HTTPException(400, "Файл слишком большой (макс. 50MB)")

            # Загружаем в MinIO
            self.minio.upload_file(content, file.filepath, "uploads/pdf")

            # Создаем запись в БД
            doc = DocumentBase(filename=file.filepath, file_size=len(content), status=ProcessingStatus.uploaded)
            # self.crud.add_document(doc)

            return {
                "message": "Файл загружен",
                # "document_id": doc.id,
                "filename": doc.filename,
            }

        except Exception as e:
            logger.error(f"Ошибка загрузки: {e}")
            raise HTTPException(500, f"Ошибка загрузки файла: {str(e)}")

    async def add_document(self, document: DocumentBase):
        await self.crud.add_document(document)

    async def get_doc_by_id(self, document_id) -> DocumentBase:
        doc = await self.crud.get_document_by_id(document_id)
        if not doc:
            raise HTTPException(404, "Документ не найден")
        return DocumentBase(**doc.__dict__)

    async def get_documents(self, skip: int, limit: int) -> list[DocumentBase]:
        docs = await self.crud.get_documents(skip=skip, limit=limit)
        return [DocumentBase(**doc.__dict__) for doc in docs]

    async def search_documents(self, query: str, skip: int, limit: int):
        docs = await self.crud.search_document(query, skip=skip, limit=limit)
        return [DocumentBase(**doc.__dict__) for doc in docs]

    async def get_chunks_by_document_id(self, document_id, skip: int, limit: int) -> list[ChunkBase]:
        chunks = await self.crud.get_doc_chunks_by_id(document_id, skip=skip, limit=limit)
        return [ChunkBase(**chunk.__dict__) for chunk in chunks]


def get_doc_service() -> DocService:
    raise NotImplementedError
