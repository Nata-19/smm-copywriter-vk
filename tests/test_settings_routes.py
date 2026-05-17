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


def test_test_connection_reports_success_with_working_provider(monkeypatch):
    class FakeProvider:
        def test_connection(self):
            pass

    monkeypatch.setattr(
        "app.routes.settings_routes.get_provider",
        lambda repo: FakeProvider(),
    )
    client = TestClient(create_app())
    resp = client.post("/api/settings/test")
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
