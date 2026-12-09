
from wardell.ollama_client import OllamaClient
from wardell.conversation import Conversation
from wardell.database import Database


class Wardell:
    def __init__(
        self,
        model_client=None,
        database=None
    ):
        self.model_client = model_client or OllamaClient()
        self.database = database or Database()

    def new_conversation(self):
        return Conversation(database=self.database)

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