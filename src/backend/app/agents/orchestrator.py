from dataclasses import dataclass, field
from typing import Any, List
from sarvam_managed_agents import SarvamManagedAgents
from ..db.agents.agent_repo import AgentRepo, AgentType
from ..db.agent_session.agent_session_repo import AgentSessionRepo
from ..db.word_meaning.word_repo import WordRepo
from ..db.summaries.summary_repo import SummaryRepo
from .specialists import build_concept_input, build_vocab_input, build_summary_input, build_word_grab_input

@dataclass
class Orchestrator:
    agent_repo: AgentRepo
    agent_session_repo: AgentSessionRepo
    word_repo: WordRepo
    summary_repo: SummaryRepo
    sarvam: SarvamManagedAgents = field(default_factory=SarvamManagedAgents)

    vocab_agent: Any = None
    summary_agent: Any = None
    word_grab_agent: Any = None
    concept_agent: Any = None

    vocab_session: Any = None
    summary_session: Any = None
    word_grab_session: Any = None
    concept_session: Any = None
    session: Any = None

    def with_vocab_agent(self):
        vocab_agent_id = self.agent_repo.get_agent_id(agent_type=AgentType.VOCAB)
        if not vocab_agent_id:
            raise ValueError("No vocab agent ID found in database; run init_agent first.")
        self.vocab_agent = self.sarvam.agents.get(vocab_agent_id)
        return self

    def with_summary_agent(self):
        summary_agent_id = self.agent_repo.get_agent_id(agent_type=AgentType.SUMMARY)
        if not summary_agent_id:
            raise ValueError("No summary agent ID found in database; run init_agent first.")
        self.summary_agent = self.sarvam.agents.get(summary_agent_id)
        return self

    def with_word_grab_agent(self):
        word_grab_agent_id = self.agent_repo.get_agent_id(agent_type=AgentType.WORD_GRAB)
        if not word_grab_agent_id:
            raise ValueError("No word_grab agent ID found in database; run init_agent first.")
        self.word_grab_agent = self.sarvam.agents.get(word_grab_agent_id)
        return self

    def with_concept_agent(self):
        concept_agent_id = self.agent_repo.get_agent_id(agent_type=AgentType.CONCEPT)
        if not concept_agent_id:
            raise ValueError("No concept agent ID found in database; run init_agent first.")
        self.concept_agent = self.sarvam.agents.get(concept_agent_id)
        return self

    def with_new_session(self):
        self.vocab_session = self.vocab_agent.sessions.create()
        self.session = self.vocab_session
        self.agent_session_repo.save_agent_session_id(
            agent_type=AgentType.VOCAB,
            agent_id=self.vocab_agent.id,
            session_id=self.vocab_session.id,
        )
        return self

    def with_new_summary_session(self):
        if self.summary_agent is None:
            self.with_summary_agent()
        self.summary_session = self.summary_agent.sessions.create()
        self.agent_session_repo.save_agent_session_id(
            agent_type=AgentType.SUMMARY,
            agent_id=self.summary_agent.id,
            session_id=self.summary_session.id,
        )
        return self

    def with_new_word_grab_session(self):
        if self.word_grab_agent is None:
            self.with_word_grab_agent()
        self.word_grab_session = self.word_grab_agent.sessions.create()
        self.agent_session_repo.save_agent_session_id(
            agent_type=AgentType.WORD_GRAB,
            agent_id=self.word_grab_agent.id,
            session_id=self.word_grab_session.id,
        )
        return self

    def with_new_concept_session(self):
        if self.concept_agent is None:
            self.with_concept_agent()
        self.concept_session = self.concept_agent.sessions.create()
        self.agent_session_repo.save_agent_session_id(
            agent_type=AgentType.CONCEPT,
            agent_id=self.concept_agent.id,
            session_id=self.concept_session.id,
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

        self.vocab_session = self.vocab_agent.sessions.get(session_id=resolved_session_id)
        self.session = self.vocab_session
        return self

    def with_old_word_grab_session(self, session_id: str | None = None):
        if self.word_grab_agent is None:
            self.with_word_grab_agent()

        resolved_session_id = session_id or self.agent_session_repo.get_agent_session_id(
            agent_type=AgentType.WORD_GRAB,
            agent_id=self.word_grab_agent.id,
        )

        if not resolved_session_id:
            return self.with_new_word_grab_session()

        self.summary_session = self.word_grab_agent.sessions.get(session_id=resolved_session_id)
        return self

    def with_old_summary_session(self, session_id: str | None = None):
        if self.summary_agent is None:
            self.with_summary_agent()

        resolved_session_id = session_id or self.agent_session_repo.get_agent_session_id(
            agent_type=AgentType.SUMMARY,
            agent_id=self.summary_agent.id,
        )

        if not resolved_session_id:
            return self.with_new_summary_session()

        self.summary_session = self.summary_agent.sessions.get(session_id=resolved_session_id)
        return self

    def with_old_concept_session(self, session_id: str | None = None):
        if self.concept_agent is None:
            self.with_concept_agent()

        resolved_session_id = session_id or self.agent_session_repo.get_agent_session_id(
            agent_type=AgentType.CONCEPT,
            agent_id=self.concept_agent.id,
        )

        if not resolved_session_id:
            return self.with_new_concept_session()

        self.concept_session = self.concept_agent.sessions.get(session_id=resolved_session_id)
        return self

    def summarise(self, prompt: str, session_id: str | None = None) -> dict[str, Any]:
        try:
            if self.summary_agent is None:
                self.with_summary_agent()
            if session_id is not None:
                self.with_old_summary_session(session_id=session_id)
            elif self.summary_session is None:
                self.with_new_summary_session()

            formatted_prompt = build_summary_input(prompt)
            if not formatted_prompt:
                return {"status": "failed", "code": 400, "message": "Empty summary prompt"}

            status = self.summary_session.turns.create(input=formatted_prompt)
            if status.status == "failed":
                err = status.error
                return {
                    "status": "failed",
                    "code": getattr(err, "code", None) or 500,
                    "message": getattr(err, "message", None) or str(err) or "Turn failed",
                }

            turn = self.summary_session.turns.get(status.id)
            structured_output = turn.structured_output
            chunks = [
                part["text"]
                for message in turn.output
                for part in message.parts
                if part.get("type") == "text"
            ]
            content = "\n".join(chunks).strip()

            if not structured_output:
                return {
                    "status": "failed",
                    "code": 502,
                    "message": "Summary agent returned null structured_output",
                    "content": content,
                    "structured_summary_output": None,
                }

            return {
                "status": status.status,
                "code": 200,
                "content": content,
                "structured_summary_output": structured_output,
            }
        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Summary Agent Ask Error: {e}",
            }

    def ask(self, prompt: str, session_id: str | None = None) -> dict[str, Any]:
        try:
            if self.vocab_agent is None:
                self.with_vocab_agent()
            if session_id is not None:
                self.with_old_session(session_id=session_id)
            elif self.vocab_session is None:
                self.with_new_session()

            formatted_prompt: str = build_vocab_input(prompt)
            status = self.vocab_session.turns.create(input=formatted_prompt)
            if status.status == "failed":
                err = status.error
                return {
                    "status": status.status,
                    "code": getattr(err, "code", None) if err is not None else None,
                    "message": getattr(err, "message", str(err)) if err is not None else "Turn failed",
                }

            chunks: list[str] = []
            structured_output: dict[str, Any] = dict()
            if status.status == "completed":
                turn = self.vocab_session.turns.get(status.id)
                structured_output = turn.structured_output
                for message in turn.output:
                    for part in message.parts:
                        if part.get("type") == "text":
                            chunks.append(part["text"])

            return {
                "status": status.status,
                "code": 200,
                "content": "\n".join(chunks).strip(),
                "structured_output": structured_output,
            }
        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Vocab Agent Ask Error: {e}",
            }

    def batch_ask(self, words: List[str], session_id: str | None = None) -> dict[str, Any]:
        try:
            if self.vocab_agent is None:
                self.with_vocab_agent()

            if session_id is not None:
                self.with_old_session(session_id=session_id)
            elif self.vocab_session is None:
                self.with_new_session()

            results: list[dict[str, Any]] = []

            for word in words:
                formatted_prompt: str = build_vocab_input(word)
                status = self.vocab_session.turns.create(input=formatted_prompt)

                if status.status == "failed":
                    err = status.error
                    results.append({
                        "word": word,
                        "status": status.status,
                        "code": getattr(err, "code", None) if err is not None else None,
                        "message": getattr(err, "message", str(err)) if err is not None else "Turn failed",
                    })
                    continue

                chunks: list[str] = []
                structured_output: dict[str, Any] = {}

                if status.status == "completed":
                    turn = self.vocab_session.turns.get(status.id)
                    structured_output = turn.structured_output

                    for message in turn.output:
                        for part in message.parts:
                            if part.get("type") == "text":
                                chunks.append(part["text"])

                results.append({
                    "word": word,
                    "status": status.status,
                    "code": 200,
                    "content": "\n".join(chunks).strip(),
                    "structured_output": structured_output,
                })

            return {
                "status": "completed",
                "code": 200,
                "total": len(words),
                "results": results,
            }

        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Vocab Agent Batch Ask Error: {e}",
            }

    def grab(self, prompt: str, session_id: str | None = None) -> dict[str, Any]:
        try:
            if self.word_grab_agent is None:
                self.with_word_grab_agent()
            if session_id is not None:
                self.with_old_word_grab_session(session_id=session_id)
            elif self.word_grab_session is None:
                self.with_new_word_grab_session()
            if isinstance(prompt, dict):
                prompt = prompt.get("prompt", "")

            formatted_prompt: str = build_word_grab_input(prompt)

            status = self.word_grab_session.turns.create(input=formatted_prompt)
            if status.status == "failed":
                err = status.error
                return {
                    "status": status.status,
                    "code": getattr(err, "code", None) if err is not None else None,
                    "message": getattr(err, "message", str(err)) if err is not None else "Turn failed",
                }

            chunks: list[str] = []
            structured_output: dict[str, Any] = dict()
            if status.status == "completed":
                turn = self.word_grab_session.turns.get(status.id)
                structured_output = turn.structured_output
                for message in turn.output:
                    for part in message.parts:
                        if part.get("type") == "text":
                            chunks.append(part["text"])

            return {
                "status": status.status,
                "code": 200,
                "content": "\n".join(chunks).strip(),
                "structured_output": structured_output,
            }
        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Word Grab Agent Error: {e}",
            }

    def concept(self, prompt: str, session_id: str | None = None) -> dict[str, Any]:
        try:
            if self.concept_agent is None:
                self.with_concept_agent()
            if session_id is not None:
                self.with_old_concept_session(session_id=session_id)
            elif self.concept_session is None:
                self.with_new_concept_session()
            if isinstance(prompt, dict):
                prompt = prompt.get("prompt", "")

            formatted_prompt: str = build_concept_input(prompt, summary_repo=self.summary_repo)

            status = self.concept_session.turns.create(input=formatted_prompt)
            if status.status == "failed":
                err = status.error
                return {
                    "status": status.status,
                    "code": getattr(err, "code", None) if err is not None else None,
                    "message": getattr(err, "message", str(err)) if err is not None else "Turn failed",
                }

            chunks: list[str] = []
            structured_output: dict[str, Any] = dict()
            if status.status == "completed":
                turn = self.concept_session.turns.get(status.id)
                structured_output = turn.structured_output
                for message in turn.output:
                    for part in message.parts:
                        if part.get("type") == "text":
                            chunks.append(part["text"])

            return {
                "status": status.status,
                "code": 200,
                "content": "\n".join(chunks).strip(),
                "structured_output": structured_output,
            }
        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Word Grab Agent Error: {e}",
            }
    
    def expose_glossary(self) -> dict[str, Any]:
        try:
            glossary = self.word_repo.get_words()

            return {
                "status": "success",
                "code": 200,
                "total": len(glossary),
                "glossary": glossary,
            }

        except Exception as e:
            return {
                "status": "failed",
                "code": 500,
                "message": f"Glossary Exposure Error: {e}",
            }

    def run_pipeline(self):
        pass