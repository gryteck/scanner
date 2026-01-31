class TextChunker:
    def __init__(
        self, chunk_size: int = 1000, chunk_overlap: int = 200, separators: list[str] = None, min_chunk_size: int = 100
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

        if separators is None:
            self.separators = ["\n\n", "\n", ". ", "! ", "? ", "; ", ", ", " ", ""]
        else:
            self.separators = separators

    def _find_split_position1(self, text: str, start: int, end: int) -> int:
        """
        Ищет оптимальную позицию для разбиения текста
        """
        chunk = text[start:end]
        split_pos = -1

        for separator in self.separators:
            if separator:
                # Ищем разделитель с конца чанка
                pos = chunk.rfind(separator)
                if pos != -1:
                    # Корректируем позицию для абсолютных координат
                    candidate = start + pos + len(separator)
                    # Убедимся, что не выходим за границы end
                    if (candidate <= end) and (candidate > start):
                        split_pos = max(split_pos, candidate)
            else:
                # Для пустого разделителя - разбиваем по границе end
                split_pos = end

        return split_pos

    def split_text(self, text: str) -> list[str]:
        """
        Разбивает текст на чанки
        """
        if not text:
            return []

        chunks: list[str] = []
        start = 0  # левый указатель
        text_length = len(text)
        last_start = -1  # для отслеживания зацикливания

        while start < text_length:
            # Защита от бесконечного цикла
            if start <= last_start:
                # Если позиция не меняется, принудительно двигаемся вперед
                start = min(start + self.min_chunk_size, text_length - 1)
                if start == last_start:  # Если все еще на той же позиции
                    break

            last_start = start
            end = min(start + self.chunk_size, text_length)

            if end >= text_length:  # последний чанк
                chunk_text = text[start:].strip()
                if chunk_text and len(chunk_text) >= self.min_chunk_size:
                    chunks.append(chunk_text)
                break

            split_pos = self._find_split_position(text, start, end)

            # Если не нашли подходящее место для разбиения
            if split_pos == -1 or split_pos <= start:
                split_pos = min(end, text_length)

            # Если split_pos слишком близко к start
            if split_pos - start < self.min_chunk_size:
                split_pos = min(start + self.min_chunk_size, text_length)

            chunk_text = text[start:split_pos].strip()

            if chunk_text and len(chunk_text) >= self.min_chunk_size:
                chunks.append(chunk_text)

            # Обновляем start с учетом перекрытия
            new_start = split_pos - self.chunk_overlap

            # Проверяем, что не застряли на месте
            if new_start <= start:
                # Принудительно двигаемся вперед хотя бы на минимальный размер
                new_start = min(start + self.min_chunk_size, text_length)

            # Проверяем, что не выходим за границы
            if new_start >= text_length:
                break

            start = new_start

        return chunks

    def _find_split_position(self, text: str, start: int, end: int) -> int:
        """
        Находит лучшее место для разделения текста
        """
        if end >= len(text):
            return len(text)

        for separator in self.separators:
            if separator:
                pos = text.rfind(separator, start, end)
                if pos != -1 and pos > start:
                    return pos + len(separator)
            else:
                return end

        return -1
