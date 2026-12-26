import sqlite3
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol
from ...config import AGENT_SESSION_TABLE

class AgentType(StrEnum):
    VOCAB = "vocab"
    CONCEPT = "concept"

class AgentSessionProtocol(Protocol):
    def get_agent_session_id(self, agent_type: AgentType, agent_id: str) -> str | None: ...
    def save_agent_session_id(
        self, agent_type: AgentType, agent_id: str, session_id: str
    ) -> None: ...

@dataclass
class AgentSessionRepo:
    db_path: Path = Path("./agents_session.db")
    connection: sqlite3.Connection | None = None
    _cursor: sqlite3.Cursor | None = None

    def connect(self) -> "AgentSessionRepo":
        self.connection = sqlite3.connect(
            self.db_path,
            check_same_thread=False
        )
        self._cursor = self.connection.cursor()
        return self

    def create_table(self, query: str = AGENT_SESSION_TABLE) -> None:
        assert self._cursor is not None and self.connection is not None
        self._cursor.execute(query)
        self.connection.commit()

    def get_agent_session_id(self, agent_type: AgentType, agent_id: str) -> str | None:
        assert self._cursor is not None
        query = (
            "SELECT session_id FROM AgentSession "
            "WHERE agent_type = ? AND agent_id = ? ORDER BY id DESC LIMIT 1"
        )
        row = self._cursor.execute(query, (agent_type.value, agent_id)).fetchone()
        return row[0] if row else None

    def save_agent_session_id(
        self, agent_type: AgentType, agent_id: str, session_id: str
    ) -> None:
        assert self._cursor is not None and self.connection is not None
        query = (
            "INSERT INTO AgentSession (agent_id, agent_type, session_id) "
            "VALUES (?, ?, ?)"
        )
        self._cursor.execute(query, (agent_id, agent_type.value, session_id))
        self.connection.commit()

    def with_db_path(self, db_path: Path) -> "AgentSessionRepo":
        self.db_path = db_path
        return self

    @classmethod
    def build(cls, db_path: Path) -> "AgentSessionRepo":
        return cls(db_path=db_path).connect()

    def close_connection(self) -> None:
        if self.connection is not None:
            self.connection.close()
            self.connection = None
            self._cursor = None
