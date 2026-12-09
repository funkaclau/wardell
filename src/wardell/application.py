from wardell.providers import ModelProvider
from wardell.conversation import Conversation
from wardell.database import Database
from wardell.config import WardellConfig
from wardell.provider_factory import create_model_provider
from wardell.context import ContextStrategy, RecentMessageContext

class Wardell:
    def __init__(
        self,
        config=None,
        model_client: ModelProvider | None = None,
        database=None,
        context_strategy: ContextStrategy | None = None
    ):
        self.config = config if config is not None else WardellConfig.from_environment()
        self.context_strategy = (
            context_strategy
            if context_strategy is not None
            else RecentMessageContext(
                max_input_tokens=self.config.max_input_tokens
            )
        )
        self.model_client: ModelProvider = (
            model_client
            if model_client is not None
            else create_model_provider(self.config)
        )

        self.database = (
            database
            if database is not None
            else Database(db_path=self.config.database_path)
        )


    def new_conversation(self):
        return Conversation(
            system_prompt=self.config.system_prompt,
            database=self.database
        )

    def get_conversation(self, conversation_id):
        if not self.database.conversation_exists(conversation_id):
            raise ValueError(
                f"Conversation {conversation_id} does not exist."
            )

        return Conversation(
            conversation_id=conversation_id,
            database=self.database
        )

    def ask(self, conversation, message):
        if not message or not message.strip():
            raise ValueError("Message cannot be empty.")

        conversation.add_user_message(message)

        context_messages = self.context_strategy.build(
            conversation.get_messages()
        )

        answer = self.model_client.chat(context_messages)

        conversation.add_assistant_message(answer)

        return answer

    def list_conversations(self):
        return self.database.list_conversations()