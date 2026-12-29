from pathlib import Path
from typing import Any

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


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "db" / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

agent_repo = AgentRepo.build(DB_DIR / "agent.db")

agent_session_repo = AgentSessionRepo.build(
    DB_DIR / "agent_session.db"
)

word_repo = WordRepo.build(
    DB_DIR / "word_meaning.db"
)

summary_repo = SummaryRepo().build(
    db_path=DB_DIR / "summaries"
)

agent_repo.create_table(AGENT_VIRTUAL_TABLE)
agent_session_repo.create_table(AGENT_SESSION_TABLE)


# --------------------------------------------------
# AGENT INITIALIZATION
# --------------------------------------------------

sarvam = SarvamManagedAgents()

orchestrator = (
    Orchestrator(
        agent_repo=agent_repo,
        agent_session_repo=agent_session_repo,
        sarvam=sarvam,
        word_repo=word_repo,
        summary_repo=summary_repo
    )
    .with_vocab_agent()
    .with_summary_agent()
    .with_word_grab_agent()
)


# --------------------------------------------------
# WORKERS
# --------------------------------------------------

def word_grab_worker(state: dict) -> dict:
    prompt = require_text(
        state.get("prompt"),
        "Word Grab prompt"
    )

    return orchestrator.grab(prompt=prompt)


def vocab_worker(state: dict) -> dict:
    words = state.get("words")

    if not isinstance(words, list) or not words:
        raise ValueError(
            "Vocabulary requires a non-empty word list"
        )

    return orchestrator.batch_ask(words=words)


def save_word_worker(state: dict) -> dict:
    words_meaning = state.get("words_meaning")

    if not isinstance(words_meaning, list):
        raise ValueError(
            "words_meaning must be a list"
        )

    saved = 0

    for word, meaning in words_meaning:
        word = require_text(word, "Vocabulary word")
        meaning = require_text(
            meaning,
            f"Meaning of {word}"
        )

        word_repo.save_word(word, meaning)
        saved += 1

    return {"saved": saved}


def summary_worker(state: dict) -> dict:
    passage = require_text(
        state.get("passage"),
        "Summary passage"
    )

    result = orchestrator.summarise(prompt=passage)

    if result.get("status") != "completed":
        raise ValueError(
            result.get("message", "Summary agent failed")
        )

    structured_output = result.get(
        "structured_summary_output"
    )

    if not structured_output:
        raise ValueError(
            "Summary agent returned no structured output"
        )

    summarised_passage = require_text(
        structured_output.get("summary"),
        "Summary passage"
    )

    summary_repo.save_summary(
        summary=summarised_passage
    )

    return {
        **result,
        "saved_summary": summarised_passage,
    }


# --------------------------------------------------
# WORKFLOW DEFINITION
# --------------------------------------------------

def define_worksteps() -> tuple[WorkflowStep, ...]:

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

    return (
        word_grab,
        vocab,
        save_word,
        summary
    )


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def run_pipeline(passage: str) -> dict[str, Any]:

    try:
        passage = require_text(
            passage,
            "Pipeline passage"
        )

        word_grab, vocab, save_word, summary = (
            define_worksteps()
        )

        # STEP 1: WORD GRAB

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

        # STEP 2: VOCABULARY

        pipeline = Workflow().with_state({
            "words": words_list,
            "passage": passage
        })

        pipeline.add_step(vocab)
        context = pipeline.execute()

        vocabulary_results = context.data.get(
            "results"
        )

        words_meaning, failed_words = (
            validate_vocab_results(
                vocabulary_results,
                words_list
            )
        )

        for error in failed_words:
            print(f"[INVALID] {error}")

        # STEP 3: SAVE VOCABULARY

        saved_words = 0

        if words_meaning:
            pipeline = Workflow().with_state({
                "words_meaning": words_meaning
            })

            pipeline.add_step(save_word)
            context = pipeline.execute()

            saved_words = context.data.get(
                "saved", 0
            )
        else:
            print(
                "[SKIPPED] No valid vocabulary to save."
            )

        # STEP 4: SUMMARY

        pipeline = Workflow().with_state({
            "passage": passage
        })

        pipeline.add_step(summary)
        context = pipeline.execute()

        summary_result = context.data

        # FINAL RESPONSE

        return {
            "status": "completed",
            "code": 200,
            "word_grab": {
                "total": len(words_list),
                "words": words_list,
            },
            "vocabulary": {
                "total": len(words_list),
                "saved": saved_words,
                "failed": failed_words,
            },
            "summary": summary_result.get(
                "saved_summary"
            ),
        }

    except Exception as e:
        return {
            "status": "failed",
            "code": 500,
            "message": f"Pipeline Error: {e}",
        }
