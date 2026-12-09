
import sqlite3


class Database:
    def __init__(self, db_path="wardell.db"):
        self.db_path = db_path
        self.initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection
    

    def initialize(self):
        connection = self._connect()

        try:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    system_prompt TEXT NOT NULL DEFAULT 'You are a helpful AI assistant. Answer clearly and accurately.',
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

            # Check whether the system_prompt column already exists.
            columns = [
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(conversations)"
                ).fetchall()
            ]

            # Migrate older databases if necessary.
            if "system_prompt" not in columns:
                connection.execute("""
                    ALTER TABLE conversations
                    ADD COLUMN system_prompt TEXT NOT NULL
                    DEFAULT 'You are a helpful AI assistant. Answer clearly and accurately.'
                """)

            connection.commit()

        finally:
            connection.close()


    def create_conversation(self, system_prompt):
        connection = self._connect()

        try:
            cursor = connection.execute(
                """
                INSERT INTO conversations (system_prompt)
                VALUES (?)
                """,
                (system_prompt,)
            )

            connection.commit()

            return cursor.lastrowid

        finally:
            connection.close()

    def get_system_prompt(self, conversation_id):
        connection = self._connect()

        try:
            cursor = connection.execute(
                """
                SELECT system_prompt
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,)
            )

            result = cursor.fetchone()

            if result is None:
                raise ValueError(
                    f"Conversation {conversation_id} does not exist."
                )

            return result[0]

        finally:
            connection.close()
            
    def save_message(self, conversation_id, role, content):
        connection = self._connect()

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
        connection = self._connect()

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
        connection = self._connect()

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
        connection = self._connect()

        try:
            cursor = connection.execute(
                "SELECT 1 FROM conversations WHERE id = ?",
                (conversation_id,)
            )

            return cursor.fetchone() is not None

        finally:
            connection.close()
