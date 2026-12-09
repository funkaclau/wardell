
from wardell.conversation import Conversation


def test_conversation_starts_with_system_prompt(database):
    conversation = Conversation(database=database)

    messages = conversation.get_messages()

    assert len(messages) == 1
    assert messages[0]["role"] == "system"


def test_add_user_message(database):
    conversation = Conversation(database=database)

    conversation.add_user_message("Hello Wardell")

    messages = conversation.get_messages()

    assert len(messages) == 2
    assert messages[1]["role"] == "user"
    assert messages[1]["content"] == "Hello Wardell"


def test_add_assistant_message(database):
    conversation = Conversation(database=database)

    conversation.add_assistant_message("Hello!")

    messages = conversation.get_messages()

    assert len(messages) == 2
    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "Hello!"


def test_messages_preserve_conversation_order(database):
    conversation = Conversation(database=database)

    conversation.add_user_message("Hello")
    conversation.add_assistant_message("Hi!")
    conversation.add_user_message("How are you?")

    messages = conversation.get_messages()

    assert [message["role"] for message in messages] == [
        "system",
        "user",
        "assistant",
        "user"
    ]

def test_conversation_uses_default_wardell_system_prompt(database):
    conversation = Conversation(database=database)

    assert conversation.get_messages()[0] == {
        "role": "system",
        "content": (
            "You are Wardell.\n\n"
            "You are a helpful AI assistant. Answer clearly and accurately."
        )
    }