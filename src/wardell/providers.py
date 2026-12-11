
from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, object]


@dataclass
class ModelResponse:
    content: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)


class ModelProvider(Protocol):
    def chat(self, messages: list[dict]) -> ModelResponse:
        ...

@dataclass
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, object]