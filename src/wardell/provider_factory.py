from wardell.config import WardellConfig
from wardell.providers import ModelProvider
from wardell.ollama_client import OllamaClient


def create_model_provider(config: WardellConfig) -> ModelProvider:
    if config.provider == "ollama":
        return OllamaClient(
            model=config.model,
            base_url=config.ollama_url,
            timeout=config.request_timeout
        )

    raise ValueError(
        f"Unsupported model provider: {config.provider}"
    )