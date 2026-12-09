
from dataclasses import dataclass
import os
import math

from wardell.defaults import (
    DEFAULT_SYSTEM_INSTRUCTIONS,
    build_system_prompt,
)


@dataclass
class WardellConfig:
    model: str = "qwen3:4b"
    ollama_url: str = "http://localhost:11434"
    database_path: str = "wardell.db"
    provider: str = "ollama"
    request_timeout: float = 120.0
    max_input_tokens: int = 4096
    system_instructions: str = DEFAULT_SYSTEM_INSTRUCTIONS

    @property
    def system_prompt(self):
        return build_system_prompt(self.system_instructions)

    def __post_init__(self):
        if not self.model.strip():
            raise ValueError("Model name cannot be empty.")

        if not self.ollama_url.startswith(("http://", "https://")):
            raise ValueError("Ollama URL must start with http:// or https://.")

        if not self.database_path.strip():
            raise ValueError("Database path cannot be empty.")

        if not self.system_instructions.strip():
            raise ValueError("System instructions cannot be empty.")

        if not self.provider.strip():
            raise ValueError("Provider name cannot be empty.")

        if (
            not isinstance(self.request_timeout, (int, float))
            or not math.isfinite(self.request_timeout)
            or self.request_timeout <= 0
        ):
            raise ValueError("Request timeout must be a positive finite number.")

        if (
            not isinstance(self.max_input_tokens, int)
            or isinstance(self.max_input_tokens, bool)
            or self.max_input_tokens <= 0
        ):
            raise ValueError("Maximum input tokens must be a positive integer.")

    @classmethod
    def from_environment(cls):
        try:
            request_timeout = float(os.getenv("WARDELL_TIMEOUT", "120"))
        except ValueError as error:
            raise ValueError(
                "WARDELL_TIMEOUT must be a valid number."
            ) from error

        try:
            max_input_tokens = int(
                os.getenv("WARDELL_MAX_INPUT_TOKENS", "4096")
            )
        except ValueError as error:
            raise ValueError(
                "WARDELL_MAX_INPUT_TOKENS must be a valid integer."
            ) from error

        return cls(
            model=os.getenv("WARDELL_MODEL", "qwen3:4b"),
            ollama_url=os.getenv(
                "WARDELL_OLLAMA_URL",
                "http://localhost:11434"
            ),
            database_path=os.getenv(
                "WARDELL_DATABASE_PATH",
                "wardell.db"
            ),
            system_instructions=os.getenv(
                "WARDELL_SYSTEM_INSTRUCTIONS",
                DEFAULT_SYSTEM_INSTRUCTIONS
            ),
            provider=os.getenv("WARDELL_PROVIDER", "ollama"),
            request_timeout=request_timeout,
            max_input_tokens=max_input_tokens,
        )
