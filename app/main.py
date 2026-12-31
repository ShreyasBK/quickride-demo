"""
The web server. Routes only: each one connects the browser to the agent or memory.

Run from the project folder:  uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import config, database
from app.agent.loop import run_agent
from app.agent.prompt import build_system_prompt
from app.llm import LLMError
from app.memory import long_term, short_term, summarizer


@asynccontextmanager
async def lifespan(_: FastAPI):
    config.check_settings()
    database.create_if_missing()
    yield


app = FastAPI(title="QuickRide Support Agent Demo", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    session_id: str
    customer_name: str
    message: str
    use_memory: bool = True  # long-term memory on or off


class EndSessionRequest(BaseModel):
    save_memory: bool = True


class NoteRequest(BaseModel):
    note: str


@app.get("/")
def index():
    return FileResponse(config.STATIC_DIR / "index.html")


@app.get("/customers")
def customers():
    """For the customer dropdown and the suggested questions."""
    return [dict(row) for row in database.query("SELECT name, sample_question FROM customers ORDER BY name")]


@app.post("/chat")
def chat(request: ChatRequest):
    """One customer message in, one answer out. This is the whole app in five steps."""
    # 1. Recall: short-term (this conversation) and long-term (earlier ones)
    session = short_term.get_or_create(request.session_id, request.customer_name)
    notes = long_term.load(request.customer_name, except_session=request.session_id) if request.use_memory else []
    recalled = {"phase": "remember", "messages": len(session.contents), "notes": notes}

    # 2. Build the instructions
    system_prompt = build_system_prompt(request.customer_name, notes)

    # 3. Run the agent loop
    try:
        result = run_agent(request.message, session.contents, system_prompt)
    except LLMError as error:
        raise HTTPException(502, str(error))

    # 4. Remember this turn
    session.contents = result.contents

    # 5. Reply
    return {
        "answer": result.answer,
        "trace": [recalled] + result.trace,
        "history_length": len(session.contents),
    }


@app.post("/session/{session_id}/save")
def save_session(session_id: str):
    """Update this conversation's long-term note. The page calls this after every
    answer, so the customer never waits for the summary."""
    try:
        return {"saved_note": summarizer.save_session(session_id)}
    except LLMError as error:
        raise HTTPException(502, str(error))


@app.post("/session/{session_id}/end")
def end_session(session_id: str, request: EndSessionRequest):
    """Forget the conversation, after saving anything that is not in the note yet."""
    note = None
    if request.save_memory:
        note = save_session(session_id)["saved_note"]
    short_term.forget(session_id)
    return {"saved_note": note}


@app.get("/memory")
def all_notes():
    return long_term.load_all()


@app.get("/memory/{customer_name}")
def get_notes(customer_name: str):
    return {"notes": long_term.load(customer_name)}


@app.post("/memory/{customer_name}")
def add_note(customer_name: str, request: NoteRequest):
    long_term.save(customer_name, request.note)
    return {"status": "saved"}


@app.delete("/memory/{customer_name}")
def clear_notes(customer_name: str):
    long_term.clear(customer_name)
    return {"status": "cleared"}
