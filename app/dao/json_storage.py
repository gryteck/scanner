import json
import os


class MicroJSONStorage:
    """Сверхпростое хранилище, как Redis для маленьких данных"""

    def __init__(self, filename="data.json"):
        self.filename = filename
        self.data = {}
        self.load()

    def load(self):
        """Загрузить данные"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as f:
                    self.data = json.load(f)
            except Exception:
                self.data = {}
        return self

    def save(self):
        """Сохранить данные"""
        with open(self.filename, "w") as f:
            json.dump(self.data, f, indent=2)
        return self

    def set(self, key, value):
        """Установить значение"""
        self.data[key] = value
        self.save()
        return self

    def get(self, key, default=None):
        """Получить значение"""
        return self.data.get(key, default)

    def delete(self, key):
        """Удалить ключ"""
        if key in self.data:
            del self.data[key]
            self.save()
        return self

    def all(self):
        """Получить все данные"""
        return self.data.copy()

    def clear(self):
        """Очистить все"""
        self.data.clear()
        self.save()
        return self

    def update(self, new_data):
        """Обновить несколько значений"""
        self.data.update(new_data)
        self.save()
        return self


cache = MicroJSONStorage("cache.json")
