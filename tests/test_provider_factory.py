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
