"""
QuickRide Demo — FastAPI server.
Run: uvicorn server:app --reload
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agent import run_agent
from memory import save_memory, load_memory, clear_memory, list_memories

app = FastAPI(title="QuickRide Support Agent Demo")

# Serve the frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

# In-memory session store: session_id -> conversation history (contents list)
sessions: dict[str, list] = {}

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    session_id: str
    customer_name: str
    message: str
    use_memory: bool = True  # whether to load persistent memory as context

class ChatResponse(BaseModel):
    answer: str
    steps: list[dict]

class MemoryRequest(BaseModel):
    customer_name: str
    summary: str

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        raise HTTPException(500, "GEMINI_API_KEY not set. Export it before running the server.")

    # Load conversation history for this session (conversation memory)
    history = sessions.get(req.session_id)

    # Load persistent memory as context (if enabled and no history yet)
    context = ""
    if req.use_memory and history is None:
        context = load_memory(req.customer_name)

    result = run_agent(
        message=req.message,
        api_key=api_key,
        history=history,
        context=context,
    )

    # Save updated history
    sessions[req.session_id] = result["contents"]

    return ChatResponse(answer=result["answer"], steps=result["steps"])


@app.post("/memory/save")
def save_mem(req: MemoryRequest):
    save_memory(req.customer_name, req.summary)
    return {"status": "saved"}


@app.get("/memory/{customer_name}")
def get_mem(customer_name: str):
    mem = load_memory(customer_name)
    return {"memory": mem}


@app.delete("/memory/{customer_name}")
def delete_mem(customer_name: str):
    clear_memory(customer_name)
    return {"status": "cleared"}


@app.delete("/memory")
def delete_all_mem():
    clear_memory()
    return {"status": "all cleared"}


@app.get("/memory")
def all_mem():
    return list_memories()


@app.post("/session/{session_id}/end")
def end_session(session_id: str):
    """End a session — clears conversation memory."""
    sessions.pop(session_id, None)
    return {"status": "session ended"}
