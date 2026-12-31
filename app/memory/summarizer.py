"""Turns a conversation into one short note for long-term memory."""

import json
import threading

from app import llm
from app.memory import long_term, short_term

_one_at_a_time = threading.Lock()  # so an older summary never overwrites a newer one

PROMPT = """Summarise this customer support conversation in one or two plain sentences,
as a note for the next support agent. Include what the customer wanted, important
facts (ride IDs, amounts), and anything unresolved. Do not invent details."""


def save_session(session_id: str) -> str | None:
    """Short-term -> long-term. Returns the new note, or None if nothing changed."""
    with _one_at_a_time:
        session = short_term.find(session_id)
        if session is None or len(session.contents) == session.summarized:
            return None
        contents = session.contents
        note = summarize(contents)
        long_term.save(session.customer_name, note, session_id)
        session.summarized = len(contents)
        return note


def summarize(contents: list) -> str:
    message = {"role": "user", "parts": [{"text": _to_transcript(contents)}]}
    reply = llm.generate([message], PROMPT)
    text = "".join(part.get("text", "") for part in reply.get("parts", []) if not part.get("thought")).strip()
    if not text:
        raise llm.LLMError("Gemini returned an empty summary")
    return text


def _to_transcript(contents: list) -> str:
    lines = []
    for content in contents:
        speaker = "Agent" if content.get("role") == "model" else "Customer"
        for part in content.get("parts", []):
            if "text" in part and not part.get("thought"):
                lines.append(f"{speaker}: {part['text']}")
            elif "functionResponse" in part:
                lines.append(f"Tool result: {json.dumps(part['functionResponse']['response'], ensure_ascii=False)}")
    return "\n".join(lines)
