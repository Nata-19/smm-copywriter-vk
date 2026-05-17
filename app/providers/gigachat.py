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
                # GigaChat использует сертификаты НУЦ Минцифры — проверка TLS отключена намеренно.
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
                # GigaChat использует сертификаты НУЦ Минцифры — проверка TLS отключена намеренно.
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
