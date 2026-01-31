from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    id: int
    filename: str
    original_name: Optional[str] = None
    file_size: int
    pages_count: Optional[int] = None
    status: str
    created_at: datetime
    processed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentDetail(DocumentResponse):
    text_content: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    ocr_applied: bool = False
    processing_time: Optional[float] = None
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentBase(BaseModel):
    filename: str = Field(max_length=500, description="Имя файла документа")
    status: str = Field(max_length=255, description="Статус обработки документа")
    pages_count: int | None = Field(None, ge=0, description="Количество страниц")
    chunks_count: int | None = Field(None, ge=0, description="Количество чанков")
    file_size: int | None = Field(None, ge=0, description="Размер файла в байтах")
    processing_quality: float | None = Field(None, ge=0, le=1, description="Качество обработки (0-1)")
    processing_time: float | None = Field(None, ge=0, description="Время обработки в секундах")
    error: str | None = Field(None, description="Сообщение об ошибке")


class ChunkBase(BaseModel):
    document_id: UUID = Field(description="id документа к которому относится чанк")
    chunk_number: int = Field(ge=0, description="Номер чанка")
    status: str | None = Field("created", max_length=255, description="Статус обработки чанка")
    content: str | None = Field(None, description="Содержимое чанка")
    vector: str | None = Field(None, description="Векторное представление")
    embedding_model: str | None = Field(None, max_length=255, description="Модель для эмбеддингов")
    processing_time: float = Field(0.0, ge=0, description="Время обработки в секундах")


class ProcessingResponce(BaseModel):
    filename: str
    file_size: int
    pages_count: int
    file_hash: str
    text_content: str
    clean_metadata: dict
    processing_time: float
    status: str


class FileBase(BaseModel):
    filepath: str
    last_modified: datetime
