import sqlite3
from pathlib import Path


class ChatDatabase:
    """Manage chatbot conversation history using SQLite."""

    def __init__(self, database_path=None):
        self.project_dir = Path(__file__).resolve().parent.parent

        self.database_path = (
            Path(database_path)
            if database_path
            else self.project_dir / "database" / "chatbot.db"
        )

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    def _connect(self):
        """Create a database connection."""

        connection = sqlite3.connect(
            str(self.database_path),
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize(self):
        """Create the conversation table if it doesn't exist."""

        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL
                        CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    intent TEXT,
                    confidence REAL,
                    created_at TEXT NOT NULL DEFAULT
                        (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_messages_session
                ON messages(session_id, id)
            """)

    def save_message(
        self,
        session_id,
        role,
        content,
        intent=None,
        confidence=None
    ):
        """Save a user message or chatbot response."""

        session_id = str(session_id).strip()
        content = str(content).strip()

        if not session_id:
            raise ValueError("Session ID cannot be empty.")

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        if not content:
            raise ValueError("Message content cannot be empty.")

        if confidence is not None:
            confidence = float(confidence)

            if not 0.0 <= confidence <= 1.0:
                raise ValueError(
                    "Confidence must be between 0 and 1."
                )

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO messages
                (session_id, role, content, intent, confidence)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    role,
                    content,
                    intent,
                    confidence
                )
            )

            return cursor.lastrowid

    def get_history(self, session_id, limit=50):
        """Retrieve the latest messages for a session."""

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, session_id, role, content,
                       intent, confidence, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit)
            ).fetchall()

            return [
                dict(row)
                for row in reversed(rows)
            ]

    def delete_session(self, session_id):
        """Delete all messages belonging to a session."""

        with self._connect() as connection:
            cursor = connection.execute(
                """
                DELETE FROM messages
                WHERE session_id = ?
                """,
                (session_id,)
            )

            return cursor.rowcount

    def count_messages(self, session_id=None):
        """Count stored messages."""

        with self._connect() as connection:
            if session_id is None:
                result = connection.execute(
                    "SELECT COUNT(*) FROM messages"
                ).fetchone()
            else:
                result = connection.execute(
                    """
                    SELECT COUNT(*) FROM messages
                    WHERE session_id = ?
                    """,
                    (session_id,)
                ).fetchone()

            return result[0]