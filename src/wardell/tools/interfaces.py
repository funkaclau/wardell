
from dataclasses import dataclass
from typing import Protocol


@dataclass
class ToolResult:
    success: bool
    data: dict[str, object] | None = None
    error: str | None = None


class Tool(Protocol):
    name: str
    description: str
    input_schema: dict[str, object]

    def execute(self, arguments: dict[str, object]) -> ToolResult:
        ...
