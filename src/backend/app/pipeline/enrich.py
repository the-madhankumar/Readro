import json
from pathlib import Path

from .worker import WorkflowStep, Workflow
from ..agents.orchestrator import Orchestrator
from ..db.agents.agent_repo import AgentRepo
from ..db.agent_session.agent_session_repo import AgentSessionRepo
from ..db.word_meaning.word_repo import WordRepo
from sarvam_managed_agents import SarvamManagedAgents
from ..config import AGENT_VIRTUAL_TABLE, AGENT_SESSION_TABLE, AgentType

from dotenv import load_dotenv
load_dotenv()

base_dir = Path(__file__).resolve().parents[1]
db_dir = base_dir / "db" / "database"
db_dir.mkdir(parents=True, exist_ok=True)

agent_repo: AgentRepo = AgentRepo.build(db_dir / "agent.db")
agent_session_repo: AgentSessionRepo = AgentSessionRepo.build(db_dir / "agent_session.db")
word_repo: WordRepo = WordRepo.build(db_dir / "word_meaning.db")

agent_repo.create_table(AGENT_VIRTUAL_TABLE)
agent_session_repo.create_table(AGENT_SESSION_TABLE)

sarvam: SarvamManagedAgents = SarvamManagedAgents()

orchest = Orchestrator(
    agent_repo=agent_repo,
    agent_session_repo=agent_session_repo,
    sarvam=sarvam
).with_vocab_agent().with_summary_agent().with_word_grab_agent().with_new_word_grab_session()

word_grab = WorkflowStep(
    name="word_grab",
    worker=orchest.grab
)

def vocab_worker(state):
    return orchest.batch_ask(words=state["words"])

vocab = WorkflowStep(
    name="vocab",
    worker=vocab_worker
)

def save_word_worker(state):
    repo = word_repo
    for data in state["words_meaning"]:
        word = data[0]
        meaning = data[1]

        repo.save_word(word, meaning)

save_word = WorkflowStep(
    name="save_word",
    worker=save_word_worker
)

summary = WorkflowStep(
    name="summary",
    worker=orchest.summarise
)

passage = """Deep within an ancient town stood an abandoned library, concealed behind enormous banyan trees and covered with creeping vines. Although the building appeared dilapidated, its interior preserved an extraordinary collection of manuscripts, philosophical essays, and forgotten scientific discoveries.
One afternoon, an inquisitive young researcher named Arjun ventured inside, driven by an insatiable curiosity about the past. He discovered a peculiar manuscript describing an eccentric astronomer who had devoted his entire life to understanding celestial movements. The astronomer's theories were considered quixotic by his contemporaries, yet his observations eventually challenged several established beliefs.
As Arjun continued exploring, he encountered a cryptic passage about perseverance, intellectual humility, and the ephemeral nature of human achievements. The passage suggested that genuine wisdom emerges not from accumulating information but from questioning assumptions and embracing uncertainty.
Fascinated by these revelations, Arjun decided to meticulously document his discoveries. He realised that knowledge becomes meaningful only when individuals critically examine it, connect seemingly unrelated ideas, and apply their understanding to the world around them."""

# STEP 1: Word Grab
pipeline = Workflow().with_state({
    "prompt": passage
})

pipeline.add_step(word_grab)

context = pipeline.execute()

result = context.data["structured_output"]["words"]

words_list = []

if result:
    for data in result:
        words_list.append(data["word"])
else:
    print("Structured output is unavailable.")

# STEP 2: Vocabulary
pipeline = Workflow().with_state({
    "words": words_list,
    "passage": passage
})

pipeline.add_step(vocab)

context = pipeline.execute()

# STEP 3: Save words
pipeline = Workflow().with_state({
    "words_meaning": [
        (
            data["word"],
            data["structured_output"]["simple_explanation"]
        )
        for data in context.data["results"]
    ]
})

pipeline.add_step(save_word)

context = pipeline.execute()