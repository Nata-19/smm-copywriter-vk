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
