
from wardell.application import Wardell
from wardell.providers import ModelProvider
from wardell.ollama_client import OllamaClient
from wardell.config import WardellConfig
from wardell.provider_errors import ProviderConnectionError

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

def test_wardell_accepts_any_model_provider(database):
    fake_model = FakeModel()

    provider: ModelProvider = fake_model

    wardell = Wardell(
        model_client=provider,
        database=database
    )

    conversation = wardell.new_conversation()
    answer = wardell.ask(conversation, "Hello!")

    assert answer == "Hello from the fake model!"

def test_wardell_uses_configured_default_provider(database):
    config = WardellConfig(
        provider="ollama",
        model="qwen3:4b"
    )

    wardell = Wardell(
        config=config,
        database=database
    )

    assert isinstance(wardell.model_client, OllamaClient)
    assert wardell.model_client.model == "qwen3:4b"

def test_wardell_preserves_user_message_when_provider_fails(database):
    class FailingModel:
        def chat(self, messages):
            raise ProviderConnectionError("Provider unavailable.")

    wardell = Wardell(
        model_client=FailingModel(),
        database=database
    )

    conversation = wardell.new_conversation()

    try:
        wardell.ask(conversation, "Hello!")
    except ProviderConnectionError:
        pass
    else:
        assert False, "Expected ProviderConnectionError"

    messages = conversation.get_messages()

    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"] == "Hello!"

def test_wardell_creates_default_context_strategy(database):
    from wardell.context import RecentMessageContext

    wardell = Wardell(
        model_client=FakeModel(),
        database=database
    )

    assert isinstance(wardell.context_strategy, RecentMessageContext)


def test_wardell_accepts_custom_context_strategy(database):
    class FakeContextStrategy:
        def build(self, messages):
            return messages[:1] + messages[-1:]

    strategy = FakeContextStrategy()

    wardell = Wardell(
        model_client=FakeModel(),
        database=database,
        context_strategy=strategy
    )

    assert wardell.context_strategy is strategy


def test_wardell_sends_selected_context_to_provider(database):
    class InspectingModel:
        def __init__(self):
            self.received_messages = None

        def chat(self, messages):
            self.received_messages = messages
            return "Response"

    class FakeContextStrategy:
        def build(self, messages):
            return [messages[0], messages[-1]]

    model = InspectingModel()

    wardell = Wardell(
        model_client=model,
        database=database,
        context_strategy=FakeContextStrategy()
    )

    conversation = wardell.new_conversation()
    wardell.ask(conversation, "Hello!")

    assert len(model.received_messages) == 2
    assert model.received_messages[0]["role"] == "system"
    assert model.received_messages[1]["role"] == "user"
    assert model.received_messages[1]["content"] == "Hello!"


def test_context_budget_error_preserves_user_message(database):
    from wardell.context import ContextBudgetExceededError

    config = WardellConfig(max_input_tokens=5)

    wardell = Wardell(
        config=config,
        model_client=FakeModel(),
        database=database
    )

    conversation = wardell.new_conversation()

    try:
        wardell.ask(conversation, "This message is too long.")
    except ContextBudgetExceededError:
        pass
    else:
        assert False, "Expected ContextBudgetExceededError"

    messages = conversation.get_messages()

    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"] == "This message is too long."