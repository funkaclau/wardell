
import math
from typing import Protocol


class ContextBudgetExceededError(Exception):
    """Raised when essential messages exceed the context token budget."""


class ContextStrategy(Protocol):
    def build(self, messages: list[dict]) -> list[dict]:
        ...


def estimate_text_tokens(text: str) -> int:
    """
    Estimate the number of tokens in a text string.

    Uses approximately 4 characters per token.
    This is an estimate, not a model-specific tokenizer.
    """
    if not text:
        return 0

    return math.ceil(len(text) / 4)


def estimate_message_tokens(message: dict) -> int:
    """
    Estimate the token count of a conversation message.

    Includes a small overhead for message structure and role metadata.
    """
    content = message.get("content", "")

    return estimate_text_tokens(content) + 4


def estimate_messages_tokens(messages: list[dict]) -> int:
    """Estimate the total tokens in a list of messages."""
    return sum(
        estimate_message_tokens(message)
        for message in messages
    )


class RecentMessageContext:
    def __init__(self, max_input_tokens=4096):
        if (
            not isinstance(max_input_tokens, int)
            or isinstance(max_input_tokens, bool)
            or max_input_tokens <= 0
        ):
            raise ValueError("Context token budget must be a positive integer.")

        self.max_input_tokens = max_input_tokens

    def build(self, messages):
        if len(messages) < 2:
            raise ValueError(
                "Context must contain a system message and a current message."
            )

        system_message = messages[0]
        current_message = messages[-1]

        essential_messages = [system_message, current_message]

        essential_tokens = estimate_messages_tokens(essential_messages)

        if essential_tokens > self.max_input_tokens:
            raise ContextBudgetExceededError(
                "System prompt and current message exceed the context token budget."
            )

        selected_messages = []
        remaining_tokens = self.max_input_tokens - essential_tokens

        for message in reversed(messages[1:-1]):
            message_tokens = estimate_message_tokens(message)

            if message_tokens > remaining_tokens:
                break

            selected_messages.append(message)
            remaining_tokens -= message_tokens

        selected_messages.reverse()

        return [
            system_message,
            *selected_messages,
            current_message
        ]
