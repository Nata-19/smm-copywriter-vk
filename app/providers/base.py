from abc import ABC, abstractmethod


class AIProvider(ABC):
    """Единый интерфейс для AI-провайдеров (GigaChat, Grok и т.д.)."""

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Сгенерировать текст. Возвращает ответ модели одной строкой."""
        raise NotImplementedError

    @abstractmethod
    def test_connection(self) -> None:
        """Проверить доступность провайдера.

        Ничего не возвращает при успехе, бросает исключение при ошибке.
        """
        raise NotImplementedError
