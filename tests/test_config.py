from app.config import get_db_path


def test_get_db_path_uses_env_override(monkeypatch, tmp_path):
    target = tmp_path / "custom.db"
    monkeypatch.setenv("SMM_DB_PATH", str(target))
    assert get_db_path() == target


def test_get_db_path_default(monkeypatch):
    monkeypatch.delenv("SMM_DB_PATH", raising=False)
    assert get_db_path().name == "smm_data.db"
