
from wardell.application import Wardell


class FakeModel:
    def chat(self, messages):
        return "Hello from the fake model!"


def test_wardell_creates_conversation(database):
    wardell = Wardell(model_client=FakeModel(), database=database)

    conversation = wardell.new_conversation()

    assert conversation.conversation_id is not None


def test_wardell_can_answer_messages(database):
    wardell = Wardell(model_client=FakeModel(), database=database)

    conversation = wardell.new_conversation()

    answer = wardell.ask(conversation, "Hello!")

    assert answer == "Hello from the fake model!"

    messages = conversation.get_messages()

    assert messages[-2]["role"] == "user"
    assert messages[-2]["content"] == "Hello!"
    assert messages[-1]["role"] == "assistant"
    assert messages[-1]["content"] == answer


def test_wardell_rejects_empty_messages(database):
    wardell = Wardell(model_client=FakeModel(), database=database)

    conversation = wardell.new_conversation()

    try:
        wardell.ask(conversation, "   ")
    except ValueError:
        pass
    else:
        assert False, "Expected ValueError"


def test_wardell_can_load_existing_conversation(database):
    wardell = Wardell(model_client=FakeModel(), database=database)

    original = wardell.new_conversation()
    conversation_id = original.conversation_id

    original.add_user_message("Remember this")

    loaded = wardell.get_conversation(conversation_id)

    assert loaded.conversation_id == conversation_id
    assert loaded.get_messages()[-1]["content"] == "Remember this"