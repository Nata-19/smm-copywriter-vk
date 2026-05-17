import os
from pathlib import Path

# Корень проекта — папка, в которой лежит пакет app/.
BASE_DIR = Path(__file__).resolve().parent.parent

# Папка со статическими файлами фронтенда.
STATIC_DIR = BASE_DIR / "static"

# Порт локального веб-сервера.
APP_PORT = 8000


def get_db_path() -> Path:
    """Путь к файлу базы SQLite.

    Переменная окружения SMM_DB_PATH переопределяет путь — это используется
    в тестах, чтобы каждый тест работал с отдельной временной базой.
    """
    override = os.environ.get("SMM_DB_PATH")
    if override:
        return Path(override)
    return BASE_DIR / "smm_data.db"
