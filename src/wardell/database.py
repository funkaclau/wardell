
import sqlite3


class Database:
    def __init__(self, db_path="wardell.db"):
        self.db_path = db_path
        self.initialize()

    def initialize(self):
        connection = sqlite3.connect(self.db_path)

        try:
            connection.execute("PRAGMA foreign_keys = ON")

            connection.executescript("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                    FOREIGN KEY (conversation_id)
                        REFERENCES conversations(id)
                        ON DELETE CASCADE
                );
            """)

            connection.commit()

        finally:
            connection.close()


    def create_conversation(self):
        connection = sqlite3.connect(self.db_path)

        try:
            cursor = connection.execute(
                "INSERT INTO conversations DEFAULT VALUES"
            )

            connection.commit()

            return cursor.lastrowid

        finally:
            connection.close()


    def save_message(self, conversation_id, role, content):
        connection = sqlite3.connect(self.db_path)

        try:
            connection.execute(
                """
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, ?, ?)
                """,
                (conversation_id, role, content)
            )

            connection.commit()

        finally:
            connection.close()


    def load_messages(self, conversation_id):
        connection = sqlite3.connect(self.db_path)

        try:
            cursor = connection.execute(
                """
                SELECT role, content
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id ASC
                """,
                (conversation_id,)
            )

            return [
                {
                    "role": row[0],
                    "content": row[1]
                }
                for row in cursor.fetchall()
            ]

        finally:
            connection.close()


    def list_conversations(self):
        connection = sqlite3.connect(self.db_path)

        try:
            cursor = connection.execute(
                """
                SELECT
                    conversations.id,
                    conversations.created_at,
                    (
                        SELECT content
                        FROM messages
                        WHERE messages.conversation_id = conversations.id
                        AND messages.role = 'user'
                        ORDER BY messages.id ASC
                        LIMIT 1
                    ) AS first_message
                FROM conversations
                ORDER BY conversations.id DESC
                """
            )

            return [
                {
                    "id": row[0],
                    "created_at": row[1],
                    "first_message": row[2]
                }
                for row in cursor.fetchall()
            ]

        finally:
            connection.close()

    def conversation_exists(self, conversation_id):
        connection = sqlite3.connect(self.db_path)

        try:
            cursor = connection.execute(
                "SELECT 1 FROM conversations WHERE id = ?",
                (conversation_id,)
            )

            return cursor.fetchone() is not None

        finally:
            connection.close()
