from uuid import UUID

from sqlalchemy import select, update

from app.dao.postgres.connection import async_session_maker
from app.dao.postgres.models import ChunkModel, DocumentModel
from app.dto.schemas import ChunkBase, DocumentBase


class DocumentsCRUD:
    def __init__(self):
        self.session_maker = async_session_maker

    async def add_document(self, document: DocumentBase) -> UUID:
        async with self.session_maker() as session:
            document_model = DocumentModel(**document.model_dump())
            session.add(document_model)
            await session.commit()
            await session.refresh(document_model)
            return document_model.id

    async def update_document(self, document_id: UUID, document: DocumentBase) -> None:
        async with self.session_maker() as session:
            # Используем update правильно
            update_data = document.model_dump()
            query = update(DocumentModel).where(DocumentModel.id == document_id).values(**update_data)
            await session.execute(query)
            await session.commit()

    async def get_document_by_id(self, document_id: UUID) -> DocumentModel | None:
        async with self.session_maker() as session:
            query = select(DocumentModel).where(DocumentModel.id == document_id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def get_documents(self, skip: int, limit: int) -> list[DocumentModel]:
        async with self.session_maker() as session:
            query = select(DocumentModel).order_by(DocumentModel.created_at.desc()).offset(skip).limit(limit)
            result = await session.execute(query)
            return result.scalars().all()

    async def search_document(self, query: str, skip: int, limit: int) -> list[DocumentModel]:
        async with self.session_maker() as session:
            search_query = (
                select(DocumentModel)
                .where(DocumentModel.filename.ilike(f"%{query}%"))
                .order_by(DocumentModel.created_at.desc())
                .offset(skip)
                .limit(limit)
            )
            result = await session.execute(search_query)
            return result.scalars().all()

    async def add_chunk(self, chunk: ChunkBase) -> ChunkModel:
        async with self.session_maker() as session:
            chunk_model = ChunkModel(**chunk.model_dump())
            session.add(chunk_model)
            await session.commit()
            await session.refresh(chunk_model)
            return chunk_model

    async def get_doc_chunks_by_id(self, document_id: UUID, skip: int, limit: int) -> list[ChunkModel]:
        async with self.session_maker() as session:
            query = (
                select(ChunkModel)
                .where(ChunkModel.document_id == document_id)
                .order_by(ChunkModel.chunk_number.asc())
                .offset(skip)
                .limit(limit)
            )
            result = await session.execute(query)
            return result.scalars().all()
