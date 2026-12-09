import logging
import requests

from wardell.provider_errors import (
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderResponseError,
)

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(
        self,
        model="qwen3:4b",
        base_url="http://localhost:11434",
        timeout=120.0
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def chat(self, messages):
        """Send a conversation to Ollama and return its response."""

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False
                },
                timeout=self.timeout
            )

            response.raise_for_status()

        except requests.exceptions.Timeout as error:
            logger.warning("Ollama request timed out.")
            raise ProviderTimeoutError(
                "Ollama request timed out."
            ) from error

        except requests.exceptions.ConnectionError as error:
            logger.warning("Could not connect to Ollama.")
            raise ProviderConnectionError(
                "Could not connect to Ollama."
            ) from error

        except requests.exceptions.RequestException as error:
            logger.warning("Ollama request failed.")
            raise ProviderResponseError(
                "Ollama request failed."
            ) from error
        
        try:
            data = response.json()
            content = data["message"]["content"]

            if not isinstance(content, str):
                raise ValueError("Response content is not a string.")

            if not content.strip():
                raise ValueError("Response content is empty.")

            return content

        except (ValueError, KeyError, TypeError) as error:
            logger.warning("Ollama returned an invalid response.")
            raise ProviderResponseError(
                "Ollama returned an invalid response."
            ) from error