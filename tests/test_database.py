import sqlite3
import pytest


def test_database_rejects_message_for_nonexistent_conversation(database):
    with pytest.raises(sqlite3.IntegrityError):
        database.save_message(
            conversation_id=999999,
            role="user",
            content="This conversation does not exist."
        )