
import pytest

from wardell.context import (
    ContextBudgetExceededError,
    RecentMessageContext,
    estimate_text_tokens,
    estimate_message_tokens,
    estimate_messages_tokens,
)


def test_estimate_empty_text():
    assert estimate_text_tokens("") == 0


def test_estimate_text_tokens():
    assert estimate_text_tokens("Hello world!") == 3


def test_estimate_message_tokens():
    message = {
        "role": "user",
        "content": "Hello world!"
    }

    assert estimate_message_tokens(message) == 7


def test_estimate_messages_tokens():
    messages = [
        {"role": "system", "content": "You are Wardell."},
        {"role": "user", "content": "Hello!"},
    ]

    expected = (
        estimate_message_tokens(messages[0])
        + estimate_message_tokens(messages[1])
    )

    assert estimate_messages_tokens(messages) == expected


def test_context_keeps_all_messages_when_they_fit():
    messages = [
        {"role": "system", "content": "You are Wardell."},
        {"role": "user", "content": "Hello!"},
        {"role": "assistant", "content": "Hi!"},
        {"role": "user", "content": "How are you?"},
    ]

    context = RecentMessageContext(max_input_tokens=100)

    assert context.build(messages) == messages


def test_context_preserves_system_and_current_message():
    messages = [
        {"role": "system", "content": "You are Wardell."},
        {"role": "user", "content": "Old question"},
        {"role": "assistant", "content": "Old answer"},
        {"role": "user", "content": "Current question"},
    ]

    context = RecentMessageContext(max_input_tokens=16)

    result = context.build(messages)

    assert result[0] == messages[0]
    assert result[-1] == messages[-1]


def test_context_keeps_recent_messages_in_order():
    messages = [
        {"role": "system", "content": "System"},
        {"role": "user", "content": "Old question"},
        {"role": "assistant", "content": "Old answer"},
        {"role": "user", "content": "Recent question"},
        {"role": "assistant", "content": "Recent answer"},
        {"role": "user", "content": "Current question"},
    ]

    context = RecentMessageContext(max_input_tokens=30)

    result = context.build(messages)

    assert result[0] == messages[0]
    assert result[-1] == messages[-1]
    assert result[1:-1] == messages[3:-1]


def test_context_raises_when_essential_messages_exceed_budget():
    messages = [
        {"role": "system", "content": "You are Wardell."},
        {"role": "user", "content": "A very long current message."},
    ]

    context = RecentMessageContext(max_input_tokens=5)

    with pytest.raises(ContextBudgetExceededError):
        context.build(messages)


def test_context_rejects_invalid_budget():
    with pytest.raises(ValueError):
        RecentMessageContext(max_input_tokens=0)

    with pytest.raises(ValueError):
        RecentMessageContext(max_input_tokens=-1)

    with pytest.raises(ValueError):
        RecentMessageContext(max_input_tokens=1.5)


def test_context_requires_at_least_two_messages():
    context = RecentMessageContext()

    with pytest.raises(ValueError):
        context.build([])
