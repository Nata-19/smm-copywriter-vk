import pytest

from app.providers.base import AIProvider


def test_aiprovider_cannot_be_instantiated_directly():
    with pytest.raises(TypeError):
        AIProvider()


def test_subclass_must_implement_all_methods():
    class Incomplete(AIProvider):
        def generate(self, system_prompt, user_prompt):
            return "ok"

    # test_connection не реализован — экземпляр создать нельзя.
    with pytest.raises(TypeError):
        Incomplete()
