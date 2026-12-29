from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from sarvam_managed_agents import SarvamManagedAgents

from .agents.orchestrator import Orchestrator
from .config import AGENT_SESSION_TABLE, AGENT_VIRTUAL_TABLE
from .db.agents.agent_repo import AgentRepo
from .db.agent_session.agent_session_repo import AgentSessionRepo
from .db.word_meaning.word_repo import WordRepo
from .db.summaries.summary_repo import SummaryRepo
from .routes.vocab_routes import vocab_router
from .routes.summary_routes import summary_router
from .routes.glossary_routes import glossary_router
from .routes.pipeline_routes import enrich_router
from .routes.concept_routes import concept_router

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    base_dir = Path(__file__).resolve().parent
    db_dir = base_dir / "db" / "database"
    db_dir.mkdir(parents=True, exist_ok=True)
    client = SarvamManagedAgents()
    agent_repo = AgentRepo.build(db_dir / "agent.db")
    agent_session_repo = AgentSessionRepo.build(db_dir / "agent_session.db")
    word_repo = WordRepo.build(db_dir / "word_meaning.db")
    summary_repo = SummaryRepo.build(db_dir / "summaries")
    try:
        agent_repo.create_table(AGENT_VIRTUAL_TABLE)
        agent_session_repo.create_table(AGENT_SESSION_TABLE)

        orchestrator = Orchestrator(
            agent_repo=agent_repo,
            agent_session_repo=agent_session_repo,
            sarvam=client,
            word_repo=word_repo,
            summary_repo=summary_repo
        ).with_vocab_agent().with_summary_agent()

        app.state.client = client
        app.state.agent_repo = agent_repo
        app.state.agent_session_repo = agent_session_repo
        app.state.global_orchestrator = orchestrator
        yield
    finally:
        agent_session_repo.close_connection()
        agent_repo.close_connection()
        client.close()

app = FastAPI(lifespan=lifespan)
app.include_router(vocab_router)
app.include_router(summary_router)
app.include_router(glossary_router)
app.include_router(enrich_router)
app.include_router(concept_router)

@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "query": q}
