import asyncio
import hashlib
import io
import traceback
from datetime import datetime

import pdfplumber
import pytesseract
from pdf2image import convert_from_bytes

from app.config import settings
from app.core.enums import ProcessingStatus
from app.core.logger import logger
from app.dao.json_storage import cache
from app.dto.schemas import ChunkBase, DocumentBase, FileBase, ProcessingResponce
from app.services.chunker import TextChunker
from app.services.documents import DocService


class PDFProcessor:
    def __init__(self):
        self.supported_extensions = [".pdf"]

    def extract_text_from_pdf(self, pdf_bytes: bytes, use_ocr: bool = False):
        try:
            text_content = ""
            metadata = {}

            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                # Извлекаем метаданные и конвертируем их в сериализуемый формат
                raw_metadata = pdf.metadata or {}
                for key, value in raw_metadata.items():
                    if value is not None:
                        metadata[key] = str(value)  # Конвертируем все в строки

                metadata["total_pages"] = len(pdf.pages)

                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text_content += f"\n--- Страница {page_num} ---\n{page_text}\n"
                    elif use_ocr:
                        ocr_text = self._ocr_page(pdf_bytes, page_num)
                        text_content += f"\n--- Страница {page_num} (OCR) ---\n{ocr_text}\n"

            return text_content.strip(), metadata

        except Exception as e:
            logger.error(f"Ошибка извлечения текста из PDF: {e}")
            return "", {}

    def _ocr_page(self, pdf_bytes: bytes, page_num: int):
        try:
            images = convert_from_bytes(pdf_bytes, first_page=page_num, last_page=page_num)
            if images:
                return pytesseract.image_to_string(images[0], lang="rus+eng")
        except Exception as e:
            logger.error(f"Ошибка OCR: {e}")
        return ""

    def get_file_info(self, pdf_bytes: bytes, filename: str):
        file_hash = hashlib.sha256(pdf_bytes).hexdigest()
        file_size = len(pdf_bytes)

        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                pages_count = len(pdf.pages)
        except Exception:
            pages_count = 0

        return {"file_hash": file_hash, "file_size": file_size, "pages_count": pages_count}

    def process_pdf(self, pdf_bytes: bytes, filename: str, use_ocr: bool = True) -> ProcessingResponce:
        """Основной метод обработки PDF"""
        start_time = datetime.now()

        file_info = self.get_file_info(pdf_bytes, filename)
        text_content, metadata = self.extract_text_from_pdf(pdf_bytes, use_ocr)

        processing_time = (datetime.now() - start_time).total_seconds()

        # Убедимся, что metadata это чистый словарь
        clean_metadata = {}
        if metadata:
            for key, value in metadata.items():
                if value is not None:
                    clean_metadata[key] = str(value)

        return ProcessingResponce(
            filename=filename,
            file_size=file_info["file_size"],
            pages_count=file_info["pages_count"],
            file_hash=file_info["file_hash"],
            text_content=text_content,
            clean_metadata=clean_metadata,
            ocr_applied=use_ocr,
            processing_time=processing_time,
            status=ProcessingStatus.processed,
        )


class MinIOWatcher:
    def __init__(self):
        self.processor = PDFProcessor()
        self.chunker = TextChunker()
        self.doc_service = DocService()

    async def watch_folder(self):
        """Мониторинг папки в MinIO"""
        logger.info(f"Начинаю мониторинг папки: {settings.WATCH_FOLDER}")

        await asyncio.sleep(5)

        while True:
            try:
                all_files = self.doc_service.minio.list_files(prefix=settings.WATCH_FOLDER, recursive=True)
                pdf_files = [f for f in all_files if f.filepath.lower().endswith(".pdf")]

                if pdf_files:
                    logger.info(f"Найдено {len(pdf_files)} новых файлов: {pdf_files}")

                for file in pdf_files:
                    await self.process_file(file)

                await asyncio.sleep(settings.POLL_INTERVAL)

            except Exception as e:
                logger.error(f"Ошибка в watcher: {e}", exc_info=True)
                await asyncio.sleep(settings.POLL_INTERVAL)

    async def process_file(self, file: FileBase):
        """Обработка одного файла"""
        try:
            logger.info(f"Начинаю обработку файла: {file.filepath}")

            pdf_bytes = self.doc_service.minio.download_file(file.filepath)

            filename = file.filepath.split("/")[-1]
            doc = DocumentBase(
                filename=filename, file_path=file.filepath, file_size=len(pdf_bytes), status="processing"
            )
            # await self.doc_service.upload_file(doc)

            result = self.processor.process_pdf(pdf_bytes, filename, use_ocr=True)

            # Сохраняем метаданные в правильное поле
            doc.pages_count = result.pages_count
            doc.processing_time = result.processing_time
            doc.status = result.status

            document_id = await self.doc_service.crud.add_document(doc)

            chunks = self.chunker.split_text(result.text_content)
            for chunk in chunks:
                data = ChunkBase(
                    chunk_number=chunks.index(chunk),
                    status=ProcessingStatus.uploaded,
                    content=chunk,
                    document_id=document_id,
                )
                await self.doc_service.crud.add_chunk(data)

            cache.set("after_date", str(file.last_modified))

            logger.info(f"Файл успешно обработан: {filename}, ID: {document_id}")

        except Exception as e:
            logger.error(f"Ошибка обработке файла {filename}: {e}", exc_info=True)
            logger.error(traceback.format_exc())
            doc.status = "error"
            doc.error = str(e)

            error_path = file.filepath.replace(settings.WATCH_FOLDER, settings.ERROR_FOLDER, 1)

            try:
                if self.doc_service.minio.move_file(file.filepath, error_path):
                    logger.info(f"Файл перемещен в errors: {error_path}")
            except Exception as move_error:
                logger.error(f"Не удалось переместить файл в errors: {move_error}")

        except Exception as e:
            logger.error(f"Ошибка при работе с БД для файла {file.filepath}: {e}", exc_info=True)
