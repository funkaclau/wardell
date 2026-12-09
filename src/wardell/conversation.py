
from wardell.database import Database


class Conversation:
    def __init__(
        self,
        system_prompt="You are a helpful AI assistant. Answer clearly and accurately.",
        conversation_id=None,
        database=None
    ):
        self.database = database or Database()

        if conversation_id is None:
            self.conversation_id = self.database.create_conversation()

            self.messages = [
                {
                    "role": "system",
                    "content": system_prompt
                }
            ]

        else:
            self.conversation_id = conversation_id
            self.messages = [
                {
                    "role": "system",
                    "content": system_prompt
                }
            ]

            self.messages.extend(
                self.database.load_messages(conversation_id)
            )

    def add_user_message(self, content):
        message = {
            "role": "user",
            "content": content
        }

        self.messages.append(message)

        self.database.save_message(
            self.conversation_id,
            "user",
            content
        )

    def add_assistant_message(self, content):
        message = {
            "role": "assistant",
            "content": content
        }

        self.messages.append(message)

        self.database.save_message(
            self.conversation_id,
            "assistant",
            content
        )

    def get_messages(self):
        return self.messages.copy()
