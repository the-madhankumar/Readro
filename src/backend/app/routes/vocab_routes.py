from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

vocab_router = APIRouter(
    prefix="/vocab",
    tags=["vocab"],
)

class VocabAskRequest(BaseModel):
    prompt: str
    session_id: str | None = None

@vocab_router.post("/ask")
def ask_vocab(payload: VocabAskRequest, request: Request):
    prompt = payload.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    orchestrator = getattr(request.app.state, "global_orchestrator", None)
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Vocab orchestrator not initialized")

    try:
        result = orchestrator.ask(prompt=prompt, session_id=payload.session_id)
    except TypeError:
        result = orchestrator.ask(prompt=prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Side Error: {e}")

    if isinstance(result, dict) and result.get("status") == "failed":
        code = result.get("code")
        status_code = code if isinstance(code, int) and 400 <= code <= 599 else 500
        return JSONResponse(status_code=status_code, content=result)

    return result
