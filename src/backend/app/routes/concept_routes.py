import inspect
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

concept_router = APIRouter(
    prefix="/concept",
    tags=["concept"],
)


@concept_router.post("/concept")
def concept_summary(prompt: str, request: Request):
    orchestrator = getattr(request.app.state, "global_orchestrator", None)
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Concept orchestrator not initialized")

    try:
        params = inspect.signature(orchestrator.concept).parameters
        if "session_id" in params:
            result = orchestrator.concept(prompt)
        else:
            result = orchestrator.concept(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Side Error: {e}")

    if isinstance(result, dict) and result.get("status") == "failed":
        code = result.get("code")
        status_code = code if isinstance(code, int) and 400 <= code <= 599 else 500
        return JSONResponse(status_code=status_code, content=result)

    return result
