
from wardell.tools.interfaces import Tool, ToolResult
import pytest
from wardell.tools.registry import ToolRegistry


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
