
import json

import chromadb
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import uuid4


class SummaryProtocol(Protocol):
    def save_summary(
        self,
        summary: str,
        summary_id: str | None = None
    ) -> str: ...

    def get_summary(self, summary_id: str) -> str | None: ...

    def search_summaries(
        self,
        query: str,
        limit: int = 5
    ) -> list[dict]: ...


@dataclass
class SummaryRepo:
    db_path: Path = Path("./summaries")
    collection_name: str = "readro_summaries"

    client: object | None = None
    collection: object | None = None

    def connect(self):
        self.db_path.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(self.db_path)
        )

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        return self

    def save_summary(
        self,
        summary: str,
        summary_id: str | None = None,
        metadata: dict | None = None
    ) -> str:

        assert self.collection is not None

        summary_id = summary_id or str(uuid4())

        self.collection.upsert(
            ids=[summary_id],
            documents=[summary],
            metadatas=[metadata] if metadata else None
        )

        print(f"[SAVED] Summary '{summary_id}' saved successfully.")

        return summary_id

    def get_summary(self, summary_id: str) -> str | None:
        assert self.collection is not None

        result = self.collection.get(
            ids=[summary_id],
            include=["documents"]
        )

        documents = result["documents"]

        return documents[0] if documents else None

    def search_summaries(
        self,
        query: str,
        limit: int = 5
    ) -> list[dict]:

        assert self.collection is not None

        result = self.collection.query(
            query_texts=[query],
            n_results=limit
        )

        summaries = []

        for i, summary in enumerate(result["documents"][0]):
            summaries.append({
                "id": result["ids"][0][i],
                "summary": summary,
                "distance": result["distances"][0][i]
            })

        return summaries

    def delete_summary(self, summary_id: str):
        assert self.collection is not None

        self.collection.delete(ids=[summary_id])

    def count(self) -> int:
        assert self.collection is not None
        return self.collection.count()

    def with_db_path(self, db_path: Path):
        self.db_path = db_path
        return self

    @classmethod
    def build(
        cls,
        db_path: Path = Path("./summaries"),
        collection_name: str = "readro_summaries"
    ):
        return cls(
            db_path=db_path,
            collection_name=collection_name
        ).connect()

    def close_connection(self):
        self.client = None
        self.collection = None