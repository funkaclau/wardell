
from jsonschema import validate, ValidationError

from wardell.tools.interfaces import ToolResult, ToolExecutionError
from wardell.tools.registry import ToolRegistry


class ToolExecutor:
    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, object]
    ) -> ToolResult:

        try:
            tool = self.registry.get(tool_name)

            validate(
                instance=arguments,
                schema=tool.input_schema
            )

        except KeyError as error:
            return ToolResult(
                success=False,
                error=str(error)
            )

        except ValidationError as error:
            return ToolResult(
                success=False,
                error=f"Invalid tool arguments: {error.message}"
            )

        try:
            result = tool.execute(arguments)

        except ToolExecutionError as error:
            return ToolResult(
                success=False,
                error=str(error)
            )

        if not isinstance(result, ToolResult):
            raise TypeError(
                f"Tool '{tool_name}' must return a ToolResult."
            )

        return result
