import pytest
import httpx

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


def test_generate_raises_on_network_error(monkeypatch):
    def fake_post(url, **kwargs):
        raise httpx.ConnectError("сеть недоступна")

    monkeypatch.setattr("app.providers.gigachat.httpx.post", fake_post)
    provider = GigaChatProvider(auth_key="dummy-key")
    with pytest.raises(GigaChatError):
        provider.generate("s", "u")
