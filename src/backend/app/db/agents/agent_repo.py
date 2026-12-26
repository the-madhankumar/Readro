import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from enum import StrEnum

class AgentType(StrEnum):
    VOCAB="vocab"
    CONCEPT="concept"

class AgentProtocol(Protocol):
    def get_agent_id(self, agent_type: str) -> str | None: ...
    def save_agent_id(self, agent_type: str, agent_id: str) -> None: ...

@dataclass
class AgentRepo:
    db_path: Path = Path("./agents.db")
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

    def get_agent_id(self, agent_type: AgentType) -> str | None:
        assert self._cursor is not None
        query = "SELECT agent_id FROM Agent WHERE agent_type = ? ORDER BY id DESC LIMIT 1"
        row = self._cursor.execute(query, (agent_type,)).fetchone()
        return row[0] if row else None

    def save_agent_id(self, agent_type: AgentType, agent_id: str):
        assert self._cursor is not None and self.connection is not None
        query = "INSERT INTO Agent (agent_id, agent_type) VALUES (?, ?)"
        self._cursor.execute(query, (agent_id, agent_type))
        self.connection.commit()

    def with_db_path(self, db_path: Path):
        self.db_path = db_path
        return self

    @classmethod
    def build(cls, db_path: Path = Path("./agents.db")):
        return cls(db_path=db_path).connect()

    def close_connection(self):
        if self.connection is not None:
            self.connection.close()