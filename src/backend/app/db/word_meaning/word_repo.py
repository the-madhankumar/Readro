import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from ...config import WORD_MEANING_TABLE


class WordProtocol(Protocol):
    def get_word(self, word: str) -> str | None: ...
    def save_word(self, word: str, meaning: str) -> None: ...
    def delete_word(self, word: str) -> bool: ...


@dataclass
class WordRepo:
    db_path: Path = Path("./words.db")
    connection: sqlite3.Connection | None = None
    _cursor: sqlite3.Cursor | None = None

    def connect(self):
        self.connection = sqlite3.connect(
            self.db_path,
            check_same_thread=False
        )
        self._cursor = self.connection.cursor()
        return self

    def create_table(self, query: str):
        assert self._cursor is not None and self.connection is not None
        self._cursor.execute(query)
        self.connection.commit()

    def get_word(self, word: str) -> str | None:
        assert self._cursor is not None

        query = """
            SELECT meaning FROM Word
            WHERE word = ?
            LIMIT 1
        """

        row = self._cursor.execute(query, (word,)).fetchone()
        return row[0] if row else None

    def get_words(self) -> list[dict[str, str]]:
        assert self._cursor is not None

        query = """
            SELECT word, meaning
            FROM vocabulary
        """

        rows = self._cursor.execute(query).fetchall()

        return [
            {"word": row[0], "meaning": row[1]}
            for row in rows
        ]

    def save_word(self, word: str, meaning: str):
        assert self._cursor is not None and self.connection is not None

        query = """
            INSERT INTO vocabulary (word, meaning)
            VALUES (?, ?)
        """

        try:
            self._cursor.execute(query, (word, meaning))
            self.connection.commit()
            print(f"[SAVED] '{word}' saved successfully.")

        except sqlite3.IntegrityError:
            print(f"[EXISTS] '{word}' already exists in the vocabulary.")

    def delete_word(self, word: str) -> bool:
        assert self._cursor is not None and self.connection is not None

        query = """
            DELETE FROM vocabulary
            WHERE word = ?
        """

        self._cursor.execute(query, (word,))
        self.connection.commit()
        deleted = self._cursor.rowcount > 0

        if deleted:
            print(f"[DELETED] '{word}' deleted successfully.")
        else:
            print(f"[MISSING] '{word}' not found in vocabulary.")

        return deleted

    def with_db_path(self, db_path: Path):
        self.db_path = db_path
        return self

    @classmethod
    def build(cls, db_path: Path = Path("./words.db")):
        repo = cls(db_path=db_path).connect()
        repo.create_table(WORD_MEANING_TABLE)
        return repo

    def close_connection(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None
            self._cursor = None
