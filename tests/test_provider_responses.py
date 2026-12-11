
from wardell.providers import ModelResponse, ToolCall


def test_tool_call_stores_name_and_arguments():
    call = ToolCall(
        name="calculator",
        arguments={"expression": "25 * 17"}
    )

    assert call.name == "calculator"
    assert call.arguments == {"expression": "25 * 17"}


def test_model_response_stores_text():
    response = ModelResponse(
        content="Hello from Wardell!"
    )

    assert response.content == "Hello from Wardell!"
    assert response.tool_calls == []


def test_model_response_stores_tool_calls():
    call = ToolCall(
        name="calculator",
        arguments={"expression": "25 * 17"}
    )

    response = ModelResponse(
        content=None,
        tool_calls=[call]
    )

    assert response.content is None
    assert len(response.tool_calls) == 1
    assert response.tool_calls[0] == call


def test_model_responses_have_independent_tool_call_lists():
    first = ModelResponse(content="First")
    second = ModelResponse(content="Second")

    first.tool_calls.append(
        ToolCall("calculator", {"expression": "1 + 1"})
    )

    assert len(first.tool_calls) == 1
    assert second.tool_calls == []
