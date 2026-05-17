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
