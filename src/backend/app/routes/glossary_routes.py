import inspect
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

glossary_router = APIRouter(
    prefix="/glossary",
    tags=["glossary"],
)


class GlossaryDeleteRequest(BaseModel):
    word: str = Field(..., min_length=1)


@glossary_router.get("/glossry")
def glossary_summary(request: Request):
    orchestrator = getattr(request.app.state, "global_orchestrator", None)
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Summary orchestrator not initialized")

    try:
        params = inspect.signature(orchestrator.expose_glossary).parameters
        if "session_id" in params:
            result = orchestrator.expose_glossary()
        else:
            result = orchestrator.expose_glossary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Side Error: {e}")

    if isinstance(result, dict) and result.get("status") == "failed":
        code = result.get("code")
        status_code = code if isinstance(code, int) and 400 <= code <= 599 else 500
        return JSONResponse(status_code=status_code, content=result)

    return result


@glossary_router.delete("/word")
def delete_glossary_word(payload: GlossaryDeleteRequest, request: Request):
    word = payload.word.strip()
    if not word:
        raise HTTPException(status_code=400, detail="Word cannot be empty")

    orchestrator = getattr(request.app.state, "global_orchestrator", None)
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Summary orchestrator not initialized")

    word_repo = getattr(orchestrator, "word_repo", None)
    if word_repo is None or not hasattr(word_repo, "delete_word"):
        raise HTTPException(status_code=500, detail="Word repository not initialized")

    try:
        deleted = word_repo.delete_word(word)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Side Error: {e}")

    if not deleted:
        raise HTTPException(status_code=404, detail=f"Word '{word}' not found in glossary")

    return {"status": "success", "code": 200, "deleted": word}
