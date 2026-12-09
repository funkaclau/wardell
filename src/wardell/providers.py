from typing import Protocol


class ModelProvider(Protocol):
    def chat(self, messages: list[dict]) -> str:
        ...