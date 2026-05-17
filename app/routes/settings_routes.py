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
