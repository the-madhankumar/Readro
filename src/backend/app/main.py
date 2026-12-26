from fastapi import FastAPI
from contextlib import asynccontextmanager

from sarvam_managed_agents import SarvamManagedAgents

@asynccontextmanager
async def lifespan(app: FastAPI):
    client = SarvamManagedAgents()  
    app.state.client = client
    try:
        yield
    finally:
        client.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "query": q}