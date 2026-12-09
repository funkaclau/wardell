import logging
import requests
import time
import math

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
        timeout=120.0,
        max_retries=2,
        retry_delay=1.0
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        if (
            not isinstance(max_retries, int)
            or isinstance(max_retries, bool)
            or max_retries < 0
        ):
            raise ValueError("Maximum retries must be a non-negative integer.")

        if (
            not isinstance(retry_delay, (int, float))
            or isinstance(retry_delay, bool)
            or not math.isfinite(retry_delay)
            or retry_delay < 0
        ):
            raise ValueError("Retry delay must be a non-negative finite number.")

    def chat(self, messages):
        """Send a conversation to Ollama and return its response."""

        try:
            response = self._request_with_retries(messages)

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
        
    def _request_with_retries(self, messages):
        for attempt in range(self.max_retries + 1):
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
                return response

            except (
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
                requests.exceptions.HTTPError
            ) as error:

                if isinstance(error, requests.exceptions.HTTPError):
                    status_code = (
                        error.response.status_code
                        if error.response is not None
                        else None
                    )

                    if status_code is None or not 500 <= status_code < 600:
                        raise

                if attempt >= self.max_retries:
                    raise

                delay = self.retry_delay * (2 ** attempt)

                logger.warning(
                    "Ollama request failed. Retrying in %s seconds (%s/%s).",
                    delay,
                    attempt + 1,
                    self.max_retries
                )

                time.sleep(delay)