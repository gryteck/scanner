#!/bin/bash
set -e

echo "Waiting for MinIO to start..."
sleep 10

echo "Configuring MinIO..."

# Устанавливаем alias для MinIO
mc alias set myminio http://localhost:9000 minioadmin minioadmin123 --insecure

# Создаем bucket если не существует
if ! mc ls myminio/documents --insecure > /dev/null 2>&1; then
    echo "Creating bucket: documents"
    mc mb myminio/documents --insecure
    mc anonymous set download myminio/documents --insecure
fi

echo "Creating folder structure..."
# Создаем папки (в MinIO это пустые объекты)
mc cp --recursive /dev/null myminio/documents/uploads/ --insecure
mc cp --recursive /dev/null myminio/documents/uploads/pdf/ --insecure
mc cp --recursive /dev/null myminio/documents/processed/ --insecure
mc cp --recursive /dev/null myminio/documents/errors/ --insecure

echo "MinIO initialization completed successfully!"