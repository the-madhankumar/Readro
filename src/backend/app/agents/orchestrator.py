from dataclasses import dataclass, field
from typing import Any
from sarvam_managed_agents import SarvamManagedAgents
from ..db.agents.agent_repo import AgentRepo, AgentType
from ..db.agent_session.agent_session_repo import AgentSessionRepo

@dataclass
class Orchestrator:
    agent_repo: AgentRepo
    agent_session_repo: AgentSessionRepo
    sarvam: SarvamManagedAgents = field(default_factory=SarvamManagedAgents)
    vocab_agent: Any = None
    session: Any = None

    def with_vocab_agent(self):
        vocab_agent_id = self.agent_repo.get_agent_id(agent_type=AgentType.VOCAB)
        if not vocab_agent_id:
            raise ValueError("No vocab agent ID found in database; run init_agent first.")
        self.vocab_agent = self.sarvam.agents.get(vocab_agent_id)
        return self

    def with_new_session(self):
        self.session = self.vocab_agent.sessions.create()
        self.agent_session_repo.save_agent_session_id(
            agent_type=AgentType.VOCAB,
            agent_id=self.vocab_agent.id,
            session_id=self.session.id
        )
        return self

    def with_old_session(self, session_id: str | None = None):
        if self.vocab_agent is None:
            self.with_vocab_agent()

        resolved_session_id = session_id or self.agent_session_repo.get_agent_session_id(
            agent_type=AgentType.VOCAB,
            agent_id=self.vocab_agent.id,
        )

        if not resolved_session_id:
            return self.with_new_session()

        self.session = self.vocab_agent.sessions.get(session_id=resolved_session_id)
        return self

    def ask(self, prompt: str) -> dict[str, Any]:
        try:
            if self.vocab_agent is None:
                self.with_vocab_agent()
            if self.session is None:
                self.with_new_session()

            status = self.session.turns.create(input=prompt)
            if status.status == "failed":
                err = status.error
                return {
                    "status": status.status,
                    "code": getattr(err, "code", None) if err is not None else None,
                    "message": getattr(err, "message", str(err)) if err is not None else "Turn failed",
                }

            chunks: list[str] = []
            if status.status == "completed":
                turn = self.session.turns.get(status.id)
                for message in turn.output:
                    for part in message.parts:
                        if part.get("type") == "text":
                            chunks.append(part["text"])

            return {
                "status": status.status,
                "code": 200,
                "content": "\n".join(chunks).strip(),
            }
        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Vocab Agent Ask Error: {e}",
            }
