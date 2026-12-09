
from wardell.database import Database
from wardell.defaults import build_system_prompt

class Conversation:
    def __init__(
        self,
        system_prompt=None,
        conversation_id=None,
        database=None
    ):
        self.database = (
            database
            if database is not None
            else Database()
        )
        if system_prompt is None:
            system_prompt = build_system_prompt()
        if conversation_id is None:
            self.conversation_id = self.database.create_conversation(
                system_prompt
            )

        else:
            self.conversation_id = conversation_id

            system_prompt = self.database.get_system_prompt(
                conversation_id
            )

        self.messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        self.messages.extend(
            self.database.load_messages(self.conversation_id)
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
