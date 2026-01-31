#!/bin/bash
echo "Waiting for MinIO to start..."
sleep 5

# Создание bucket для документов
mc alias set myminio http://localhost:9000 minioadmin minioadmin123
mc mb myminio/documents
mc anonymous set download myminio/documents

# Создание папок внутри bucket
mc cp myminio/documents myminio/documents/uploads/pdf/ --recursive
mc cp myminio/documents myminio/documents/processed/ --recursive
mc cp myminio/documents myminio/documents/errors/ --recursive

echo "MinIO initialization completed"