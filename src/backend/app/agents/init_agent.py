from sarvam_managed_agents import SarvamManagedAgents
from dataclasses import dataclass
from pathlib import Path

from ..db.agents.agent_repo import AgentRepo, AgentType
from ..config import CONCEPT_AGENT_INSTRUCTIONS, VOCAB_AGENT_INSTRUCTIONS, AGENT_VIRTUAL_TABLE, SUMMARY_AGENT_INSTRUCTIONS, WORD_GRAB_AGENT_INSTRUCTIONS
from ..schemas import CONCEPT_OUTPUT_SCHEMA, VOCAB_AGENT_OUTPUT_SCHEMA, SUMMARY_AGENT_OUTPUT_SCHEMA, WORD_GRAB_OUTPUT_SCHEMA

from dotenv import load_dotenv

load_dotenv()  

@dataclass
class Agents:
    sarvam: SarvamManagedAgents
    version_name: str
    version_no: int
    agent_repo: AgentRepo

    def init_vocab_agent(self):
        vocab_agent = self.sarvam.agents.create(
            name="vocab-agent",
            instructions=VOCAB_AGENT_INSTRUCTIONS,
            settings={
                "version": 1,
                "model": "sarvam-105b",
                "reasoning": "low",
                "temperature": 0.2,
                "max_output_tokens": 4096,
                "limits": {
                    "max_turns": 8,
                    "max_tool_calls_per_turn": 10,
                    "max_tokens_per_turn": 8000,
                },
                "output_schema": VOCAB_AGENT_OUTPUT_SCHEMA
            },
        )

        version = vocab_agent.versions.save(note="First version")
        vocab_agent.deploy(version=getattr(version, self.version_name, self.version_no))
        return vocab_agent.id

    def init_summary_agent(self):
        summary_agent = self.sarvam.agents.create(
            name="summary-agent",
            instructions=SUMMARY_AGENT_INSTRUCTIONS,
            settings={
                "version": 1,
                "model": "sarvam-105b",
                "reasoning": "low",
                "temperature": 0.2,
                "max_output_tokens": 4096,
                "limits": {
                    "max_turns": 8,
                    "max_tool_calls_per_turn": 10,
                    "max_tokens_per_turn": 16000,
                },
                "output_schema": SUMMARY_AGENT_OUTPUT_SCHEMA
            },
        )

        version = summary_agent.versions.save(note="First version")
        summary_agent.deploy(version=getattr(version, self.version_name, self.version_no))

        return summary_agent.id
    
    def init_word_grab_agent(self):
        word_grab_agent = self.sarvam.agents.create(
            name="word-grab-agent",
            instructions=WORD_GRAB_AGENT_INSTRUCTIONS,
            settings={
                "version": 1,
                "model": "sarvam-105b",
                "reasoning": "none",
                "temperature": 0.1,
                "max_output_tokens": 2048,
                "tool_choice": "none",
                "limits": {
                    "max_turns": 3,
                    "max_tool_calls_per_turn": 1,
                    "max_tokens_per_turn": 8000,
                },
                "output_schema": WORD_GRAB_OUTPUT_SCHEMA
            },
        )

        version = word_grab_agent.versions.save(
            note="Initial word grab structured output"
        )

        word_grab_agent.deploy(version=1)

        return word_grab_agent.id

    def init_concept_agent(self):
        concept_agent = self.sarvam.agents.create(
            name="concept-agent",
            instructions=CONCEPT_AGENT_INSTRUCTIONS,
            settings={
                "version": 1,
                "model": "sarvam-105b",
                "reasoning": "none",
                "temperature": 0.1,
                "max_output_tokens": 2048,
                "tool_choice": "none",
                "limits": {
                    "max_turns": 3,
                    "max_tool_calls_per_turn": 1,
                    "max_tokens_per_turn": 8000,
                },
                "output_schema": CONCEPT_OUTPUT_SCHEMA
            },
        )

        version = concept_agent.versions.save(
            note="Initial concept explanation structured output"
        )

        concept_agent.deploy(version=1)

        return concept_agent.id

    def create_agents(self):
        summary_agent_id: str = self.init_summary_agent()
        summary_agent_type: AgentType = AgentType.SUMMARY
        self.agent_repo.save_agent_id(agent_type=summary_agent_type, agent_id=summary_agent_id)

        vocab_agent_id: str = self.init_vocab_agent()
        vocab_agent_type: AgentType = AgentType.VOCAB
        self.agent_repo.save_agent_id(agent_type=vocab_agent_type, agent_id=vocab_agent_id)

        word_grab_id: str = self.init_word_grab_agent()
        word_grab_type: AgentType = AgentType.WORD_GRAB
        self.agent_repo.save_agent_id(agent_type=word_grab_type, agent_id=word_grab_id)

        concept_id: str = self.init_concept_agent()
        concept_type: AgentType = AgentType.CONCEPT
        self.agent_repo.save_agent_id(agent_type=concept_type, agent_id=concept_id)

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1] 
    db_path = project_root / "db" / "database" / "agent.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)

    create_agent_repo = AgentRepo.build(db_path=db_path)
    create_agent_repo.create_table(AGENT_VIRTUAL_TABLE)

    sarvam: SarvamManagedAgents = SarvamManagedAgents()
    agent: Agents = Agents(
        sarvam=sarvam,
        version_name="version_1",
        version_no=1,
        agent_repo=create_agent_repo,
    )
    try:
        agent.create_agents()
    finally:
        create_agent_repo.close_connection()
