import uuid
from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.dao.postgres.connection import Base


class DocumentModel(Base):
    __tablename__ = "documents"

    # Эти поля должны быть NOT NULL (обязательные)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4, unique=True)
    filename: Mapped[str] = mapped_column(String(500), nullable=False, index=True)  # обязательно
    status: Mapped[str] = mapped_column(String(255), nullable=False)  # обязательно
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=func.now(), onupdate=func.now()
    )

    pages_count: Mapped[int | None] = mapped_column(Integer)
    chunks_count: Mapped[int | None] = mapped_column(Integer)
    file_size: Mapped[int | None] = mapped_column(Integer)
    processing_quality: Mapped[float | None] = mapped_column(Float)
    processing_time: Mapped[float | None] = mapped_column(Float)
    error: Mapped[str | None] = mapped_column(Text)

    chunks: Mapped[list["ChunkModel"]] = relationship(
        "ChunkModel", back_populates="document", cascade="all, delete-orphan", lazy="dynamic"
    )


class ChunkModel(Base):
    __tablename__ = "chunks"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4, unique=True, index=True)
    document_id: Mapped[UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=func.now(), onupdate=func.now()
    )

    status: Mapped[str | None] = mapped_column(String(255), default="created")
    content: Mapped[str | None] = mapped_column(Text)
    vector: Mapped[str | None] = mapped_column(Text)
    embedding_model: Mapped[str | None] = mapped_column(String(255))
    processing_time: Mapped[float] = mapped_column(Float, default=0.0)

    document: Mapped["DocumentModel"] = relationship("DocumentModel", back_populates="chunks")
