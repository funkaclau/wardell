from wardell.providers import ModelProvider
from wardell.conversation import Conversation
from wardell.database import Database
from wardell.config import WardellConfig
from wardell.provider_factory import create_model_provider

class Wardell:
    def __init__(
        self,
        config=None,
        model_client: ModelProvider | None = None,
        database=None
    ):
        self.config = config if config is not None else WardellConfig.from_environment()

        self.model_client: ModelProvider = (
            model_client
            if model_client is not None
            else create_model_provider(self.config)
        )

        self.database = database or Database(
            db_path=self.config.database_path
        )

    def new_conversation(self):
        return Conversation(
            system_prompt=self.config.default_system_prompt,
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

        answer = self.model_client.chat(
            conversation.get_messages()
        )

        conversation.add_assistant_message(answer)

        return answer

    def list_conversations(self):
        return self.database.list_conversations()