FROM python:3.12-slim

WORKDIR /app

# Установка зависимостей для обработки PDF
RUN apt-get update && apt-get install -y \
    curl \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-rus \
    tesseract-ocr-eng \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код приложения
COPY ./app /app/app

# Устанавливаем PYTHONPATH
ENV PYTHONPATH=/app

# Запускаем приложение - правильный путь к модулю
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
