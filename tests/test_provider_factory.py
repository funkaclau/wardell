import pytest

from wardell.config import WardellConfig
from wardell.provider_factory import create_model_provider
from wardell.ollama_client import OllamaClient


def test_factory_creates_ollama_provider():
    config = WardellConfig(
        provider="ollama",
        model="qwen3:4b",
        ollama_url="http://localhost:11434"
    )

    provider = create_model_provider(config)

    assert isinstance(provider, OllamaClient)
    assert provider.model == "qwen3:4b"
    assert provider.base_url == "http://localhost:11434"
    assert provider.timeout == 120.0


def test_factory_rejects_unsupported_provider():
    config = WardellConfig(provider="unknown")

    with pytest.raises(ValueError, match="Unsupported model provider"):
        create_model_provider(config)

def test_factory_passes_custom_timeout_to_ollama():
    config = WardellConfig(request_timeout=45.0)

    provider = create_model_provider(config)

    assert provider.timeout == 45.0