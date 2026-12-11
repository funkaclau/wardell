
from wardell.tools.interfaces import Tool, ToolResult, ToolExecutionError
import pytest
from wardell.tools.registry import ToolRegistry
from wardell.tools.executor import ToolExecutor

def test_registry_registers_and_retrieves_tool():
    registry = ToolRegistry()
    tool = FakeTool()

    registry.register(tool)

    assert registry.get("fake_tool") is tool


def test_registry_rejects_duplicate_tool_names():
    registry = ToolRegistry()

    registry.register(FakeTool())

    with pytest.raises(ValueError, match="already registered"):
        registry.register(FakeTool())


def test_registry_raises_error_for_unknown_tool():
    registry = ToolRegistry()

    with pytest.raises(KeyError, match="not registered"):
        registry.get("unknown_tool")


def test_registry_can_register_multiple_tools():
    registry = ToolRegistry()

    first_tool = FakeTool()
    second_tool = FakeTool()
    second_tool.name = "another_tool"

    registry.register(first_tool)
    registry.register(second_tool)

    assert registry.get("fake_tool") is first_tool
    assert registry.get("another_tool") is second_tool


class FakeTool:
    name = "fake_tool"
    description = "A tool used for testing."
    input_schema = {
        "type": "object",
        "properties": {}
    }

    def execute(self, arguments: dict[str, object]) -> ToolResult:
        return ToolResult(
            success=True,
            data={"message": "Tool executed."}
        )


def test_fake_tool_satisfies_tool_interface():
    tool: Tool = FakeTool()

    result = tool.execute({})

    assert result.success is True
    assert result.data == {"message": "Tool executed."}
    assert result.error is None



def test_registry_lists_registered_tools():
    registry = ToolRegistry()

    first_tool = FakeTool()
    second_tool = FakeTool()
    second_tool.name = "another_tool"

    registry.register(first_tool)
    registry.register(second_tool)

    tools = registry.list_tools()

    assert tools == [first_tool, second_tool]


def test_registry_returns_empty_list_when_no_tools_registered():
    registry = ToolRegistry()

    assert registry.list_tools() == []


def test_executor_executes_registered_tool():
    registry = ToolRegistry()
    tool = FakeTool()
    registry.register(tool)

    executor = ToolExecutor(registry)

    result = executor.execute("fake_tool", {})

    assert result.success is True
    assert result.data == {"message": "Tool executed."}


def test_executor_rejects_invalid_arguments():
    registry = ToolRegistry()
    tool = FakeTool()
    tool.input_schema = {
        "type": "object",
        "properties": {
            "amount": {"type": "number"}
        },
        "required": ["amount"]
    }
    registry.register(tool)

    executor = ToolExecutor(registry)

    result = executor.execute("fake_tool", {})

    assert result.success is False
    assert result.error is not None


def test_executor_rejects_unknown_tool():
    registry = ToolRegistry()
    executor = ToolExecutor(registry)

    result = executor.execute("unknown_tool", {})

    assert result.success is False
    assert "not registered" in result.error



def test_executor_handles_expected_tool_execution_errors():
    class BrokenTool:
        name = "broken_tool"
        description = "A tool that encounters an operational failure."
        input_schema = {"type": "object"}

        def execute(self, arguments):
            raise ToolExecutionError("Service unavailable.")

    registry = ToolRegistry()
    registry.register(BrokenTool())

    executor = ToolExecutor(registry)

    result = executor.execute("broken_tool", {})

    assert result.success is False
    assert result.error == "Service unavailable."


def test_executor_rejects_invalid_tool_result():
    class InvalidResultTool:
        name = "invalid_result_tool"
        description = "A tool returning an invalid result."
        input_schema = {"type": "object"}

        def execute(self, arguments):
            return "This is not a ToolResult."

    registry = ToolRegistry()
    registry.register(InvalidResultTool())

    executor = ToolExecutor(registry)

    with pytest.raises(TypeError, match="ToolResult"):
        executor.execute("invalid_result_tool", {})


def test_executor_does_not_hide_unexpected_errors():
    class BuggyTool:
        name = "buggy_tool"
        description = "A tool containing a programming bug."
        input_schema = {"type": "object"}

        def execute(self, arguments):
            raise RuntimeError("Unexpected programming error.")

    registry = ToolRegistry()
    registry.register(BuggyTool())

    executor = ToolExecutor(registry)

    with pytest.raises(RuntimeError, match="Unexpected programming error"):
        executor.execute("buggy_tool", {})
