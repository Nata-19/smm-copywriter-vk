import pytest

from app.db import init_db


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Каждый тест получает свежую базу во временном файле."""
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("SMM_DB_PATH", str(db_file))
    init_db()
    yield db_file
