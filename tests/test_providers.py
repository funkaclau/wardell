from wardell.providers import ModelProvider
from wardell.ollama_client import OllamaClient


class FakeProvider:
    def chat(self, messages: list[dict]) -> str:
        return "Fake response"


def test_fake_provider_satisfies_model_provider():
    provider: ModelProvider = FakeProvider()

    response = provider.chat([
        {"role": "user", "content": "Hello"}
    ])

    assert response == "Fake response"


def test_ollama_client_has_required_chat_method():
    provider: ModelProvider = OllamaClient()

    assert callable(provider.chat)