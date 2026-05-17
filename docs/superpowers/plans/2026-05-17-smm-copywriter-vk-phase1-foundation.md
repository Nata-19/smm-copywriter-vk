# СММ-копирайтер для ВКонтакте — Этап 1, План 1 из 3: Фундамент

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Построить запускаемый фундамент приложения — локальный веб-сервер, хранилище SQLite, экран настроек с ключами API и выбором провайдера, а также AI-провайдер GigaChat с проверкой подключения.

**Architecture:** Бэкенд на Python/FastAPI отдаёт JSON-API и статический фронтенд (HTML/CSS/JS без сборки). Данные хранятся в SQLite, доступ к ним — через классы-репозитории. AI-провайдеры скрыты за абстрактным интерфейсом, поэтому GigaChat (сейчас) и Grok (позже) взаимозаменяемы.

**Tech Stack:** Python 3.11+, FastAPI, uvicorn, httpx, pytest, SQLite (встроен в Python), нативные HTML/CSS/JS.

---

## Границы плана

**Входит в План 1:** структура проекта, схема SQLite, репозиторий настроек, абстракция AI-провайдера, провайдер GigaChat, фабрика провайдеров, JSON-API настроек, веб-экран настроек, скрипт запуска.

**НЕ входит (Планы 2 и 3):** профиль бренда, контент-план, генерация постов, публикация в ВК, резервная копия. Таблицы `brand_profile`, `content_plans`, `posts` создаются уже в Плане 1 (Задача 2), но используются в следующих планах.

## Структура файлов

| Файл | Ответственность |
|---|---|
| `requirements.txt` | Список зависимостей Python |
| `pytest.ini` | Настройка pytest (путь импорта, папка тестов) |
| `README.md` | Инструкция по установке и запуску |
| `run.py` | Точка входа: инициализация БД и запуск веб-сервера |
| `app/__init__.py` | Делает `app` пакетом (пустой) |
| `app/config.py` | Пути и константы (путь к БД, порт) |
| `app/db.py` | Подключение к SQLite и создание схемы |
| `app/repositories/__init__.py` | Пакет репозиториев (пустой) |
| `app/repositories/settings_repo.py` | Чтение/запись настроек (ключ-значение) |
| `app/providers/__init__.py` | Пакет провайдеров (пустой) |
| `app/providers/base.py` | Абстрактный интерфейс `AIProvider` |
| `app/providers/gigachat.py` | Провайдер GigaChat (авторизация + генерация) |
| `app/providers/factory.py` | Выбор провайдера по настройкам |
| `app/routes/__init__.py` | Пакет маршрутов (пустой) |
| `app/routes/settings_routes.py` | JSON-API настроек |
| `app/main.py` | Сборка приложения FastAPI |
| `static/index.html` | Веб-страница (экран настроек) |
| `static/app.js` | Логика фронтенда |
| `static/style.css` | Стили |
| `tests/conftest.py` | Общая фикстура временной БД |
| `tests/test_*.py` | Тесты |

---

## Задача 1: Каркас проекта и зависимости

**Files:**
- Create: `requirements.txt`
- Create: `pytest.ini`
- Create: `app/__init__.py`
- Create: `app/config.py`
- Create: `tests/test_config.py`

- [ ] **Шаг 1: Создать `requirements.txt`**

```
fastapi==0.115.6
uvicorn==0.34.0
httpx==0.28.1
pytest==8.3.4
```

- [ ] **Шаг 2: Создать `pytest.ini`**

```ini
[pytest]
pythonpath = .
testpaths = tests
```

- [ ] **Шаг 3: Создать пустой файл `app/__init__.py`**

Файл пустой — он лишь делает папку `app` пакетом Python.

- [ ] **Шаг 4: Создать виртуальное окружение и установить зависимости**

Run (Windows PowerShell):
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Expected: установка завершается строкой `Successfully installed fastapi ... pytest ...`.

- [ ] **Шаг 5: Написать падающий тест для `app/config.py`**

Создать `tests/test_config.py`:
```python
from app.config import get_db_path


def test_get_db_path_uses_env_override(monkeypatch, tmp_path):
    target = tmp_path / "custom.db"
    monkeypatch.setenv("SMM_DB_PATH", str(target))
    assert get_db_path() == target


def test_get_db_path_default(monkeypatch):
    monkeypatch.delenv("SMM_DB_PATH", raising=False)
    assert get_db_path().name == "smm_data.db"
```

- [ ] **Шаг 6: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_config.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.config'`.

- [ ] **Шаг 7: Создать `app/config.py`**

```python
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
```

- [ ] **Шаг 8: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_config.py -q`
Expected: PASS, 2 passed.

- [ ] **Шаг 9: Коммит**

```
git add -A
git commit -m "feat: каркас проекта, зависимости и конфигурация"
```

---

## Задача 2: Схема базы данных и подключение

**Files:**
- Create: `app/db.py`
- Create: `tests/conftest.py`
- Create: `tests/test_db.py`

- [ ] **Шаг 1: Создать фикстуру временной БД `tests/conftest.py`**

```python
import pytest

from app.db import init_db


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Каждый тест получает свежую базу во временном файле."""
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("SMM_DB_PATH", str(db_file))
    init_db()
    yield db_file
```

- [ ] **Шаг 2: Написать падающий тест `tests/test_db.py`**

```python
from app.db import get_connection


def test_init_db_creates_all_tables():
    conn = get_connection()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    conn.close()
    names = {row["name"] for row in rows}
    assert {"settings", "brand_profile", "content_plans", "posts"} <= names


def test_get_connection_returns_rows_as_mappings():
    conn = get_connection()
    conn.execute("INSERT INTO settings (key, value) VALUES ('x', 'y')")
    conn.commit()
    row = conn.execute("SELECT key, value FROM settings").fetchone()
    conn.close()
    assert row["key"] == "x"
    assert row["value"] == "y"
```

- [ ] **Шаг 3: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_db.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.db'`.

- [ ] **Шаг 4: Создать `app/db.py`**

```python
import sqlite3

from app.config import get_db_path

# Схема создаётся целиком сразу. Таблицы brand_profile, content_plans и posts
# используются в Планах 2 и 3, но создаются здесь, чтобы избежать миграций.
SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS brand_profile (
    id          INTEGER PRIMARY KEY CHECK (id = 1),
    niche       TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    audience    TEXT NOT NULL DEFAULT '',
    product     TEXT NOT NULL DEFAULT '',
    tone        TEXT NOT NULL DEFAULT '',
    stop_topics TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS content_plans (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end   TEXT NOT NULL,
    created_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS posts (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id        INTEGER REFERENCES content_plans(id) ON DELETE CASCADE,
    topic          TEXT NOT NULL,
    post_type      TEXT NOT NULL,
    scheduled_date TEXT,
    body           TEXT NOT NULL DEFAULT '',
    status         TEXT NOT NULL DEFAULT 'planned',
    vk_post_id     TEXT,
    image_path     TEXT,
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL
);
"""


def get_connection(db_path=None) -> sqlite3.Connection:
    """Открыть подключение к SQLite. Строки возвращаются как sqlite3.Row."""
    path = db_path or get_db_path()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=None) -> None:
    """Создать все таблицы, если их ещё нет."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()
```

- [ ] **Шаг 5: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_db.py -q`
Expected: PASS, 2 passed.

- [ ] **Шаг 6: Коммит**

```
git add -A
git commit -m "feat: схема SQLite и подключение к базе"
```

---

## Задача 3: Репозиторий настроек

**Files:**
- Create: `app/repositories/__init__.py`
- Create: `app/repositories/settings_repo.py`
- Create: `tests/test_settings_repo.py`

- [ ] **Шаг 1: Создать пустой файл `app/repositories/__init__.py`**

Файл пустой — делает папку пакетом.

- [ ] **Шаг 2: Написать падающий тест `tests/test_settings_repo.py`**

```python
from app.repositories.settings_repo import SettingsRepository


def test_set_and_get():
    repo = SettingsRepository()
    repo.set("gigachat_auth_key", "abc123")
    assert repo.get("gigachat_auth_key") == "abc123"


def test_get_missing_returns_default():
    repo = SettingsRepository()
    assert repo.get("missing_key", "fallback") == "fallback"


def test_get_missing_without_default_returns_none():
    repo = SettingsRepository()
    assert repo.get("missing_key") is None


def test_set_overwrites_existing_value():
    repo = SettingsRepository()
    repo.set("ai_provider", "gigachat")
    repo.set("ai_provider", "grok")
    assert repo.get("ai_provider") == "grok"


def test_get_all_returns_every_pair():
    repo = SettingsRepository()
    repo.set("a", "1")
    repo.set("b", "2")
    assert repo.get_all() == {"a": "1", "b": "2"}
```

- [ ] **Шаг 3: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_settings_repo.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.repositories.settings_repo'`.

- [ ] **Шаг 4: Создать `app/repositories/settings_repo.py`**

```python
from app.db import get_connection


class SettingsRepository:
    """Чтение и запись настроек приложения (хранилище ключ-значение)."""

    def get(self, key: str, default=None):
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT value FROM settings WHERE key = ?", (key,)
            ).fetchone()
            return row["value"] if row else default
        finally:
            conn.close()

    def set(self, key: str, value: str) -> None:
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )
            conn.commit()
        finally:
            conn.close()

    def get_all(self) -> dict:
        conn = get_connection()
        try:
            rows = conn.execute("SELECT key, value FROM settings").fetchall()
            return {row["key"]: row["value"] for row in rows}
        finally:
            conn.close()
```

- [ ] **Шаг 5: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_settings_repo.py -q`
Expected: PASS, 5 passed.

- [ ] **Шаг 6: Коммит**

```
git add -A
git commit -m "feat: репозиторий настроек"
```

---

## Задача 4: Абстрактный интерфейс AI-провайдера

**Files:**
- Create: `app/providers/__init__.py`
- Create: `app/providers/base.py`
- Create: `tests/test_provider_base.py`

- [ ] **Шаг 1: Создать пустой файл `app/providers/__init__.py`**

Файл пустой — делает папку пакетом.

- [ ] **Шаг 2: Написать падающий тест `tests/test_provider_base.py`**

```python
import pytest

from app.providers.base import AIProvider


def test_aiprovider_cannot_be_instantiated_directly():
    with pytest.raises(TypeError):
        AIProvider()


def test_subclass_must_implement_all_methods():
    class Incomplete(AIProvider):
        def generate(self, system_prompt, user_prompt):
            return "ok"

    # test_connection не реализован — экземпляр создать нельзя.
    with pytest.raises(TypeError):
        Incomplete()
```

- [ ] **Шаг 3: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_provider_base.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.providers.base'`.

- [ ] **Шаг 4: Создать `app/providers/base.py`**

```python
from abc import ABC, abstractmethod


class AIProvider(ABC):
    """Единый интерфейс для AI-провайдеров (GigaChat, Grok и т.д.)."""

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Сгенерировать текст. Возвращает ответ модели одной строкой."""
        raise NotImplementedError

    @abstractmethod
    def test_connection(self) -> None:
        """Проверить доступность провайдера.

        Ничего не возвращает при успехе, бросает исключение при ошибке.
        """
        raise NotImplementedError
```

- [ ] **Шаг 5: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_provider_base.py -q`
Expected: PASS, 2 passed.

- [ ] **Шаг 6: Коммит**

```
git add -A
git commit -m "feat: абстрактный интерфейс AI-провайдера"
```

---

## Задача 5: Провайдер GigaChat

GigaChat работает в два шага: сначала по ключу авторизации (`Authorization key`) запрашивается временный токен доступа (OAuth), затем с этим токеном вызывается генерация. GigaChat использует TLS-сертификаты «НУЦ Минцифры», поэтому проверка SSL по умолчанию отключена (`verify=False`).

**Files:**
- Create: `app/providers/gigachat.py`
- Create: `tests/test_gigachat_provider.py`

- [ ] **Шаг 1: Написать падающий тест `tests/test_gigachat_provider.py`**

```python
import pytest

from app.providers.gigachat import GigaChatProvider, GigaChatError


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


def test_generate_returns_model_text(monkeypatch):
    def fake_post(url, **kwargs):
        if "oauth" in url:
            return FakeResponse(200, {"access_token": "token-123"})
        return FakeResponse(
            200, {"choices": [{"message": {"content": "Готовый пост"}}]}
        )

    monkeypatch.setattr("app.providers.gigachat.httpx.post", fake_post)
    provider = GigaChatProvider(auth_key="dummy-key")
    assert provider.generate("системный", "пользовательский") == "Готовый пост"


def test_generate_raises_on_auth_failure(monkeypatch):
    monkeypatch.setattr(
        "app.providers.gigachat.httpx.post",
        lambda url, **kwargs: FakeResponse(401, {}),
    )
    provider = GigaChatProvider(auth_key="bad-key")
    with pytest.raises(GigaChatError):
        provider.generate("s", "u")


def test_generate_raises_on_chat_error(monkeypatch):
    def fake_post(url, **kwargs):
        if "oauth" in url:
            return FakeResponse(200, {"access_token": "token-123"})
        return FakeResponse(500, {})

    monkeypatch.setattr("app.providers.gigachat.httpx.post", fake_post)
    provider = GigaChatProvider(auth_key="dummy-key")
    with pytest.raises(GigaChatError):
        provider.generate("s", "u")


def test_test_connection_succeeds_when_token_received(monkeypatch):
    monkeypatch.setattr(
        "app.providers.gigachat.httpx.post",
        lambda url, **kwargs: FakeResponse(200, {"access_token": "ok"}),
    )
    provider = GigaChatProvider(auth_key="dummy-key")
    provider.test_connection()  # не должно бросить исключение


def test_test_connection_raises_on_bad_key(monkeypatch):
    monkeypatch.setattr(
        "app.providers.gigachat.httpx.post",
        lambda url, **kwargs: FakeResponse(401, {}),
    )
    provider = GigaChatProvider(auth_key="bad-key")
    with pytest.raises(GigaChatError):
        provider.test_connection()
```

- [ ] **Шаг 2: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_gigachat_provider.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.providers.gigachat'`.

- [ ] **Шаг 3: Создать `app/providers/gigachat.py`**

```python
import uuid

import httpx

from app.providers.base import AIProvider

OAUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
CHAT_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"


class GigaChatError(Exception):
    """Ошибка при работе с GigaChat API."""


class GigaChatProvider(AIProvider):
    """AI-провайдер GigaChat от Сбера."""

    def __init__(self, auth_key: str, scope: str = "GIGACHAT_API_PERS"):
        self._auth_key = auth_key
        self._scope = scope

    def _get_token(self) -> str:
        headers = {
            "Authorization": f"Basic {self._auth_key}",
            "RqUID": str(uuid.uuid4()),
            "Content-Type": "application/x-www-form-urlencoded",
        }
        try:
            resp = httpx.post(
                OAUTH_URL,
                headers=headers,
                data={"scope": self._scope},
                verify=False,
                timeout=30,
            )
        except httpx.HTTPError as exc:
            raise GigaChatError(f"Не удалось подключиться к GigaChat: {exc}")
        if resp.status_code != 200:
            raise GigaChatError(
                f"GigaChat отклонил ключ авторизации (код {resp.status_code}). "
                "Проверьте ключ в Настройках."
            )
        return resp.json()["access_token"]

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        token = self._get_token()
        payload = {
            "model": "GigaChat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            resp = httpx.post(
                CHAT_URL,
                headers={"Authorization": f"Bearer {token}"},
                json=payload,
                verify=False,
                timeout=60,
            )
        except httpx.HTTPError as exc:
            raise GigaChatError(f"Не удалось обратиться к GigaChat: {exc}")
        if resp.status_code != 200:
            raise GigaChatError(
                f"GigaChat вернул ошибку (код {resp.status_code})."
            )
        return resp.json()["choices"][0]["message"]["content"]

    def test_connection(self) -> None:
        # Успешное получение токена означает, что ключ рабочий.
        self._get_token()
```

- [ ] **Шаг 4: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_gigachat_provider.py -q`
Expected: PASS, 5 passed.

- [ ] **Шаг 5: Коммит**

```
git add -A
git commit -m "feat: провайдер GigaChat"
```

---

## Задача 6: Фабрика провайдеров

**Files:**
- Create: `app/providers/factory.py`
- Create: `tests/test_provider_factory.py`

- [ ] **Шаг 1: Написать падающий тест `tests/test_provider_factory.py`**

```python
import pytest

from app.providers.factory import get_provider, ProviderError
from app.providers.gigachat import GigaChatProvider
from app.repositories.settings_repo import SettingsRepository


def test_returns_gigachat_when_configured():
    repo = SettingsRepository()
    repo.set("ai_provider", "gigachat")
    repo.set("gigachat_auth_key", "some-key")
    assert isinstance(get_provider(repo), GigaChatProvider)


def test_defaults_to_gigachat_when_provider_not_set():
    repo = SettingsRepository()
    repo.set("gigachat_auth_key", "some-key")
    assert isinstance(get_provider(repo), GigaChatProvider)


def test_raises_when_gigachat_key_missing():
    repo = SettingsRepository()
    repo.set("ai_provider", "gigachat")
    with pytest.raises(ProviderError):
        get_provider(repo)


def test_raises_on_unknown_provider():
    repo = SettingsRepository()
    repo.set("ai_provider", "something-else")
    with pytest.raises(ProviderError):
        get_provider(repo)
```

- [ ] **Шаг 2: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_provider_factory.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.providers.factory'`.

- [ ] **Шаг 3: Создать `app/providers/factory.py`**

```python
from app.providers.base import AIProvider
from app.providers.gigachat import GigaChatProvider
from app.repositories.settings_repo import SettingsRepository


class ProviderError(Exception):
    """Ошибка выбора или настройки AI-провайдера."""


def get_provider(settings: SettingsRepository) -> AIProvider:
    """Создать активный AI-провайдер по настройкам приложения.

    Grok будет добавлен в следующем плане — здесь поддержан только GigaChat.
    """
    provider_name = settings.get("ai_provider") or "gigachat"

    if provider_name == "gigachat":
        auth_key = settings.get("gigachat_auth_key") or ""
        if not auth_key:
            raise ProviderError(
                "Не указан ключ авторизации GigaChat. "
                "Заполните его в Настройках."
            )
        return GigaChatProvider(auth_key=auth_key)

    raise ProviderError(f"Неизвестный AI-провайдер: {provider_name}")
```

- [ ] **Шаг 4: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_provider_factory.py -q`
Expected: PASS, 4 passed.

- [ ] **Шаг 5: Коммит**

```
git add -A
git commit -m "feat: фабрика выбора AI-провайдера"
```

---

## Задача 7: Приложение FastAPI и JSON-API настроек

**Files:**
- Create: `app/routes/__init__.py`
- Create: `app/routes/settings_routes.py`
- Create: `app/main.py`
- Create: `static/index.html` (временная заглушка; полноценный экран — в Задаче 8)
- Create: `tests/test_settings_routes.py`

- [ ] **Шаг 1: Создать пустой файл `app/routes/__init__.py`**

Файл пустой — делает папку пакетом.

- [ ] **Шаг 2: Создать заглушку `static/index.html`**

Папка `static/` должна существовать до монтирования статики в FastAPI. Полноценная страница появится в Задаче 8.
```html
<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><title>Загрузка…</title></head>
<body>Загрузка…</body></html>
```

- [ ] **Шаг 3: Написать падающий тест `tests/test_settings_routes.py`**

```python
from fastapi.testclient import TestClient

from app.main import create_app


def test_get_settings_returns_gigachat_as_default_provider():
    client = TestClient(create_app())
    resp = client.get("/api/settings")
    assert resp.status_code == 200
    assert resp.json()["ai_provider"] == "gigachat"


def test_put_then_get_settings_roundtrip():
    client = TestClient(create_app())
    client.put(
        "/api/settings",
        json={"ai_provider": "gigachat", "gigachat_auth_key": "KEY-1"},
    )
    data = client.get("/api/settings").json()
    assert data["ai_provider"] == "gigachat"
    assert data["gigachat_auth_key"] == "KEY-1"


def test_get_settings_includes_all_known_keys():
    client = TestClient(create_app())
    data = client.get("/api/settings").json()
    for key in ("ai_provider", "gigachat_auth_key", "grok_api_key",
                "proxy_url", "vk_token", "vk_group_id"):
        assert key in data


def test_test_connection_reports_error_without_key():
    client = TestClient(create_app())
    resp = client.post("/api/settings/test")
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is False
    assert "GigaChat" in body["error"]
```

- [ ] **Шаг 4: Запустить тест — убедиться, что падает**

Run: `python -m pytest tests/test_settings_routes.py -q`
Expected: FAIL с `ModuleNotFoundError: No module named 'app.main'`.

- [ ] **Шаг 5: Создать `app/routes/settings_routes.py`**

```python
from fastapi import APIRouter
from pydantic import BaseModel

from app.providers.factory import get_provider, ProviderError
from app.repositories.settings_repo import SettingsRepository

router = APIRouter(prefix="/api/settings", tags=["settings"])

# Ключи настроек, которыми управляет приложение.
SETTING_KEYS = [
    "ai_provider",
    "gigachat_auth_key",
    "grok_api_key",
    "proxy_url",
    "vk_token",
    "vk_group_id",
]


class SettingsPayload(BaseModel):
    ai_provider: str = "gigachat"
    gigachat_auth_key: str = ""
    grok_api_key: str = ""
    proxy_url: str = ""
    vk_token: str = ""
    vk_group_id: str = ""


@router.get("")
def read_settings() -> dict:
    stored = SettingsRepository().get_all()
    result = {key: stored.get(key, "") for key in SETTING_KEYS}
    if not result["ai_provider"]:
        result["ai_provider"] = "gigachat"
    return result


@router.put("")
def update_settings(payload: SettingsPayload) -> dict:
    repo = SettingsRepository()
    for key, value in payload.model_dump().items():
        repo.set(key, value)
    return {"status": "saved"}


@router.post("/test")
def test_connection() -> dict:
    repo = SettingsRepository()
    try:
        provider = get_provider(repo)
        provider.test_connection()
    except ProviderError as exc:
        return {"ok": False, "error": str(exc)}
    except Exception as exc:  # сетевые и прочие ошибки провайдера
        return {"ok": False, "error": str(exc)}
    return {"ok": True}
```

- [ ] **Шаг 6: Создать `app/main.py`**

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.routes import settings_routes


def create_app() -> FastAPI:
    """Собрать приложение FastAPI: сначала API, затем статический фронтенд."""
    app = FastAPI(title="СММ-копирайтер для ВКонтакте")
    app.include_router(settings_routes.router)
    app.mount(
        "/", StaticFiles(directory=STATIC_DIR, html=True), name="static"
    )
    return app


app = create_app()
```

- [ ] **Шаг 7: Запустить тест — убедиться, что проходит**

Run: `python -m pytest tests/test_settings_routes.py -q`
Expected: PASS, 4 passed.

- [ ] **Шаг 8: Запустить весь набор тестов**

Run: `python -m pytest -q`
Expected: PASS, все тесты зелёные (24 passed).

- [ ] **Шаг 9: Коммит**

```
git add -A
git commit -m "feat: приложение FastAPI и JSON-API настроек"
```

---

## Задача 8: Веб-экран настроек

Фронтенд — это статические файлы без сборки. Проверяется вручную в браузере (Задача 9), автотестов для него нет.

**Files:**
- Modify: `static/index.html` (заменить заглушку из Задачи 7 целиком)
- Create: `static/style.css`
- Create: `static/app.js`

- [ ] **Шаг 1: Заменить `static/index.html` целиком**

```html
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>СММ-копирайтер для ВКонтакте</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <header><h1>СММ-копирайтер для ВКонтакте</h1></header>
  <main>
    <section class="card">
      <h2>Настройки</h2>
      <form id="settings-form">
        <label>AI-провайдер
          <select name="ai_provider">
            <option value="gigachat">GigaChat</option>
            <option value="grok">Grok</option>
          </select>
        </label>
        <label>Ключ авторизации GigaChat
          <input type="text" name="gigachat_auth_key"
                 placeholder="Authorization key из личного кабинета GigaChat">
        </label>
        <label>Ключ API Grok (опционально, понадобится позже)
          <input type="text" name="grok_api_key">
        </label>
        <label>Адрес прокси для Grok (опционально)
          <input type="text" name="proxy_url" placeholder="http://...">
        </label>
        <label>Токен сообщества ВКонтакте (понадобится позже)
          <input type="text" name="vk_token">
        </label>
        <label>ID сообщества ВКонтакте (понадобится позже)
          <input type="text" name="vk_group_id">
        </label>
        <div class="buttons">
          <button type="submit">Сохранить</button>
          <button type="button" id="test-btn">Проверить подключение</button>
        </div>
      </form>
      <p id="status" class="status"></p>
    </section>
  </main>
  <script src="/app.js"></script>
</body>
</html>
```

- [ ] **Шаг 2: Создать `static/style.css`**

```css
* { box-sizing: border-box; }
body {
  font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
  margin: 0; background: #f0f2f5; color: #1a1a1a;
}
header { background: #4c75a3; color: #fff; padding: 16px 24px; }
header h1 { margin: 0; font-size: 20px; }
main { max-width: 640px; margin: 24px auto; padding: 0 16px; }
.card {
  background: #fff; border-radius: 8px; padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, .1);
}
.card h2 { margin-top: 0; }
form label { display: block; margin-bottom: 14px; font-size: 14px; }
form input, form select {
  display: block; width: 100%; margin-top: 4px; padding: 8px;
  border: 1px solid #ccc; border-radius: 4px; font-size: 14px;
}
.buttons { display: flex; gap: 12px; margin-top: 8px; }
button {
  padding: 9px 18px; border: 0; border-radius: 4px;
  cursor: pointer; font-size: 14px;
}
button[type=submit] { background: #4c75a3; color: #fff; }
#test-btn { background: #e5ebf1; color: #1a1a1a; }
.status { margin-top: 12px; font-size: 14px; min-height: 18px; }
.status.ok { color: #4a7d2c; }
.status.error { color: #c0392b; }
```

- [ ] **Шаг 3: Создать `static/app.js`**

```javascript
const form = document.getElementById("settings-form");
const statusEl = document.getElementById("status");
const testBtn = document.getElementById("test-btn");

function showStatus(message, ok) {
  statusEl.textContent = message;
  statusEl.className = "status " + (ok ? "ok" : "error");
}

async function loadSettings() {
  const resp = await fetch("/api/settings");
  const data = await resp.json();
  for (const [key, value] of Object.entries(data)) {
    const field = form.elements[key];
    if (field) field.value = value;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(form).entries());
  const resp = await fetch("/api/settings", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  showStatus(resp.ok ? "Настройки сохранены." : "Ошибка сохранения.", resp.ok);
});

testBtn.addEventListener("click", async () => {
  showStatus("Проверяем подключение…", true);
  const resp = await fetch("/api/settings/test", { method: "POST" });
  const data = await resp.json();
  if (data.ok) {
    showStatus("Подключение успешно.", true);
  } else {
    showStatus("Ошибка подключения: " + data.error, false);
  }
});

loadSettings();
```

- [ ] **Шаг 4: Коммит**

```
git add -A
git commit -m "feat: веб-экран настроек"
```

---

## Задача 9: Скрипт запуска и ручная проверка

**Files:**
- Create: `run.py`
- Create: `README.md`

- [ ] **Шаг 1: Создать `run.py`**

```python
import uvicorn

from app.config import APP_PORT
from app.db import init_db
from app.main import app

if __name__ == "__main__":
    init_db()
    print(f"Приложение запущено. Откройте в браузере: http://localhost:{APP_PORT}")
    uvicorn.run(app, host="127.0.0.1", port=APP_PORT)
```

- [ ] **Шаг 2: Создать `README.md`**

```markdown
# СММ-копирайтер для ВКонтакте

Локальное веб-приложение для ведения сообщества ВКонтакте: контент-план,
генерация постов и публикация. Этот репозиторий — Этап 1, План 1 (фундамент).

## Установка

1. Установите Python 3.11 или новее.
2. В папке проекта создайте окружение и установите зависимости:

   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

## Запуск

```
python run.py
```

Откройте в браузере http://localhost:8000

## Настройка

На экране настроек укажите ключ авторизации GigaChat и нажмите
«Проверить подключение». Ключ берётся в личном кабинете GigaChat API
на developers.sber.ru. GigaChat использует сертификаты «НУЦ Минцифры»,
поэтому проверка SSL в приложении отключена — это ожидаемо.

## Тесты

```
python -m pytest -q
```
```

- [ ] **Шаг 3: Запустить весь набор тестов**

Run: `python -m pytest -q`
Expected: PASS, все тесты зелёные.

- [ ] **Шаг 4: Ручная проверка приложения**

Run: `python run.py`
Затем в браузере открыть http://localhost:8000 и проверить:
1. Открывается экран «Настройки» с формой.
2. Ввести значение в поле «Ключ авторизации GigaChat», нажать «Сохранить» — появляется «Настройки сохранены.».
3. Обновить страницу — введённое значение подгрузилось обратно (значит, сохранилось в БД).
4. Нажать «Проверить подключение»:
   - с настоящим рабочим ключом — «Подключение успешно.»;
   - с пустым или неверным ключом — сообщение об ошибке (красным).

Остановить сервер: Ctrl+C.

- [ ] **Шаг 5: Коммит**

```
git add -A
git commit -m "feat: скрипт запуска и README"
```

---

## Итог Плана 1

После выполнения всех задач есть запускаемое веб-приложение: открывается в браузере,
показывает экран настроек, сохраняет ключи API в локальную базу SQLite и проверяет
подключение к GigaChat. Это фундамент для Плана 2 (профиль бренда и контент-план).
