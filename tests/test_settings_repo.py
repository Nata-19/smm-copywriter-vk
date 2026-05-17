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


def test_get_empty_string_value_is_not_default():
    repo = SettingsRepository()
    repo.set("blank", "")
    assert repo.get("blank", "fallback") == ""
