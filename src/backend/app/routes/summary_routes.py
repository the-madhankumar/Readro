import inspect
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

summary_router = APIRouter(
    prefix="/summary",
    tags=["summary"],
)

class SummaryAskRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    session_id: str | None = None

@summary_router.post("/summarise")
def ask_summary(payload: SummaryAskRequest, request: Request):
    prompt = payload.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    orchestrator = getattr(request.app.state, "global_orchestrator", None)
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Summary orchestrator not initialized")

    try:
        params = inspect.signature(orchestrator.summarise).parameters
        if "session_id" in params:
            result = orchestrator.summarise(prompt=prompt, session_id=payload.session_id)
        else:
            result = orchestrator.summarise(prompt=prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Side Error: {e}")

    if isinstance(result, dict) and result.get("status") == "failed":
        code = result.get("code")
        status_code = code if isinstance(code, int) and 400 <= code <= 599 else 500
        return JSONResponse(status_code=status_code, content=result)

    return result
