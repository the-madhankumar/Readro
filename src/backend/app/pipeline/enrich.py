
import json
from pathlib import Path

from dotenv import load_dotenv
from sarvam_managed_agents import SarvamManagedAgents

from .worker import Workflow, WorkflowStep
from .guards.guards import (
    get_structured_output,
    validate_words,
    validate_vocab_results,
    require_text,
)

from ..agents.orchestrator import Orchestrator
from ..db.agents.agent_repo import AgentRepo
from ..db.agent_session.agent_session_repo import AgentSessionRepo
from ..db.word_meaning.word_repo import WordRepo
from ..db.summaries.summary_repo import SummaryRepo

from ..config import AGENT_VIRTUAL_TABLE, AGENT_SESSION_TABLE

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "db" / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

agent_repo = AgentRepo.build(DB_DIR / "agent.db")
agent_session_repo = AgentSessionRepo.build(
    DB_DIR / "agent_session.db"
)
word_repo = WordRepo.build(DB_DIR / "word_meaning.db")
summary_repo = SummaryRepo.build(DB_DIR / "summaries")

agent_repo.create_table(AGENT_VIRTUAL_TABLE)
agent_session_repo.create_table(AGENT_SESSION_TABLE)
summary_repo: SummaryRepo = SummaryRepo().build(
        db_path = DB_DIR / "summaries"
    )
sarvam = SarvamManagedAgents()

orchestrator = (
    Orchestrator(
        agent_repo=agent_repo,
        agent_session_repo=agent_session_repo,
        sarvam=sarvam
    )
    .with_vocab_agent()
    .with_summary_agent()
    .with_word_grab_agent()
    .with_new_word_grab_session()
)

def word_grab_worker(state):
    prompt = require_text(
        state.get("prompt"),
        "Word Grab prompt"
    )

    return orchestrator.grab(prompt=prompt)


def vocab_worker(state):
    words = state.get("words")

    if not isinstance(words, list) or not words:
        raise ValueError("Vocabulary requires a non-empty word list")

    return orchestrator.batch_ask(words=words)

def save_word_worker(state):
    words_meaning = state.get("words_meaning")

    if not isinstance(words_meaning, list):
        raise ValueError("words_meaning must be a list")

    saved = 0

    for word, meaning in words_meaning:
        word = require_text(word, "Vocabulary word")
        meaning = require_text(meaning, f"Meaning of {word}")

        word_repo.save_word(word, meaning)
        saved += 1

    return {"saved": saved}

def summary_worker(state):
    passage = require_text(
        state.get("passage"),
        "Summary passage"
    )

    result = orchestrator.summarise(prompt=passage)

    summarised_passage = require_text(
        result["structured_summary_output"]["summary"],
        "Summary passage"
    )
    summary_repo.save_summary(
        summary = summarised_passage
    )

    if result is None:
        raise ValueError("Summary agent returned no response")

    return result

def define_worksteps() -> tuple[WorkflowStep]:
    word_grab = WorkflowStep(
            name="word_grab",
            worker=word_grab_worker
        )
    
    vocab = WorkflowStep(
            name="vocab",
            worker=vocab_worker
        )
    
    save_word = WorkflowStep(
            name="save_word",
            worker=save_word_worker
        )
    
    summary = WorkflowStep(
            name="summary",
            worker=summary_worker
        )

    return (word_grab, vocab, save_word, summary)
    

def run_pipeline(passage: str):
    try:
        (word_grab, vocab, save_word, summary)= define_worksteps()

        pipeline = Workflow().with_state({
            "prompt": passage
        })

        pipeline.add_step(word_grab)
        context = pipeline.execute()
        word_output = get_structured_output(
            context.data,
            "Word Grab"
        )
        words_list = validate_words(
            word_output.get("words")
        )

        pipeline = Workflow().with_state({
            "words": words_list,
            "passage": passage
        })
        pipeline.add_step(vocab)
        context = pipeline.execute()
        vocabulary_results = context.data.get("results")
        words_meaning, failed_words = validate_vocab_results(
            vocabulary_results,
            words_list
        )
        for error in failed_words:
            print(f"[INVALID] {error}")

        if words_meaning:
            pipeline = Workflow().with_state({
                "words_meaning": words_meaning
            })
            pipeline.add_step(save_word)
            context = pipeline.execute()
        else:
            print("[SKIPPED] No valid vocabulary to save.")

        pipeline = Workflow().with_state({
            "passage": passage
        })
        pipeline.add_step(summary)
        context = pipeline.execute()
    except Exception as e:
        return {
            "status": "failed",
            "code": 500,
            "message": f"Pipeline Error: {e}"
        }
    finally:
        word_repo.close_connection()
        agent_repo.close_connection()
        agent_session_repo.close_connection()


passage = """
    Deep within an ancient town stood an abandoned library,
    concealed behind enormous banyan trees and covered with
    creeping vines. Although the building appeared dilapidated,
    its interior preserved an extraordinary collection of
    manuscripts, philosophical essays, and forgotten scientific
    discoveries.

    One afternoon, an inquisitive young researcher named Arjun
    ventured inside, driven by an insatiable curiosity about
    the past. He discovered a peculiar manuscript describing
    an eccentric astronomer who had devoted his entire life
    to understanding celestial movements. The astronomer's
    theories were considered quixotic by his contemporaries,
    yet his observations eventually challenged several
    established beliefs.

    As Arjun continued exploring, he encountered a cryptic
    passage about perseverance, intellectual humility, and
    the ephemeral nature of human achievements. The passage
    suggested that genuine wisdom emerges not from accumulating
    information but from questioning assumptions and embracing
    uncertainty.

    Fascinated by these revelations, Arjun decided to
    meticulously document his discoveries. He realised that
    knowledge becomes meaningful only when individuals
    critically examine it, connect seemingly unrelated ideas,
    and apply their understanding to the world around them.
    """