import io
from datetime import datetime
from typing import Self

from minio.commonconfig import CopySource
from minio.error import S3Error

from app.config import settings
from app.core.logger import logger
from app.dao.json_storage import cache
from app.dto.schemas import FileBase
from minio import Minio


class MinioClient:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
            region=settings.MINIO_REGION,
        )

    def upload_file(self: Self, file_data: bytes, file_name: str, folder: str = None):
        """Загрузка файла в MinIO"""
        try:
            if folder:
                object_name = f"{folder}/{file_name}"
            else:
                object_name = file_name

            file_stream = io.BytesIO(file_data)
            file_size = len(file_data)

            self.client.put_object(
                settings.MINIO_BUCKET, object_name, file_stream, file_size, content_type="application/pdf"
            )

            logger.info(f"Файл {file_name} загружен в {object_name}")
            return object_name

        except S3Error as e:
            logger.error(f"Ошибка загрузки файла {file_name}: {e}")
            raise

    def download_file(self: Self, object_name: str) -> bytes:
        """Скачивание файла из MinIO"""
        try:
            response = self.client.get_object(settings.MINIO_BUCKET, object_name)
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            logger.error(f"Ошибка скачивания файла {object_name}: {e}")
            raise

    def list_files(self: Self, prefix: str = "", recursive: bool = True) -> list[FileBase]:
        """Список файлов в bucket с фильтрацией по дате"""
        try:
            after_date = cache.get("after_date")
            after_date = datetime.fromisoformat(after_date) if after_date else None

            objects = self.client.list_objects(settings.MINIO_BUCKET, prefix=prefix, recursive=recursive)

            filtered_objects = []

            for obj in objects:
                # Проверяем фильтры по дате
                if after_date and (obj.last_modified <= after_date):
                    continue
                filtered_objects.append(FileBase(filepath=obj.object_name, last_modified=obj.last_modified))

            return filtered_objects

        except S3Error as e:
            logger.error(f"Ошибка получения списка файлов: {e}")
            return []

    def copy_file(self: Self, source_path: str, destination_path: str):
        """Копирование файла в MinIO с использованием CopySource"""
        try:
            # Создаем объект CopySource
            copy_source = CopySource(settings.MINIO_BUCKET, source_path)

            # Копируем объект
            self.client.copy_object(settings.MINIO_BUCKET, destination_path, copy_source)

            logger.info(f"Файл скопирован: {source_path} -> {destination_path}")
            return True

        except S3Error as e:
            logger.error(f"Ошибка копирования файла {source_path}: {e}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при копировании {source_path}: {e}")
            return False

    def move_file(self: Self, source_path: str, destination_path: str):
        """Перемещение файла в MinIO (копирование + удаление оригинала)"""
        try:
            # Копируем файл
            if self.copy_file(source_path, destination_path):
                # Удаляем оригинал
                self.client.remove_object(settings.MINIO_BUCKET, source_path)
                logger.info(f"Файл перемещен: {source_path} -> {destination_path}")
                return True
            return False
        except S3Error as e:
            logger.error(f"Ошибка перемещения файла {source_path}: {e}")
            return False

    def ensure_folders_exist(
        self: Self,
    ):
        """Создание необходимых папок при запуске"""
        try:
            # Проверяем существование bucket
            if not self.client.bucket_exists(settings.MINIO_BUCKET):
                self.client.make_bucket(settings.MINIO_BUCKET)
                logger.info(f"Bucket '{settings.MINIO_BUCKET}' создан")

            # Создаем пустые объекты для папок (MinIO не имеет настоящих папок)
            folders = [f"{settings.WATCH_FOLDER}/", f"{settings.PROCESSED_FOLDER}/", f"{settings.ERROR_FOLDER}/"]

            for folder in folders:
                try:
                    # Создаем пустой объект для папки
                    self.client.put_object(settings.MINIO_BUCKET, folder, io.BytesIO(b""), 0)
                    logger.info(f"Папка создана: {folder}")
                except Exception as e:
                    logger.debug(f"Папка {folder} уже существует: {e}")

        except S3Error as e:
            logger.error(f"Ошибка при создании папок: {e}")

    def check_minio_connection(
        self: Self,
    ):
        """Проверка подключения к MinIO"""
        try:
            # Пытаемся получить список bucket'ов
            buckets = self.client.list_buckets()
            logger.info(f"Подключение к MinIO установлено. Buckets: {[b.name for b in buckets]}")
            return True
        except Exception as e:
            logger.error(f"Ошибка подключения к MinIO: {e}")
            return False
