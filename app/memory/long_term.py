"""
Long-term memory: short notes about each customer, kept in memories.json.

Each conversation gets one note, which is updated after every answer. The notes
are added to the system prompt when the customer comes back. Open memories.json
while the app runs to watch it change. A real app would use a database.
"""

import json

from app import config


def load(customer_name: str, except_session: str | None = None) -> list[str]:
    """All notes about a customer. The current session can be left out, because
    short-term memory already has that conversation in full."""
    entries = load_all().get(customer_name, [])
    return [e["note"] for e in entries if except_session is None or e["session_id"] != except_session]


def save(customer_name: str, note: str, session_id: str | None = None) -> None:
    """Add a note. If this session already has one, replace it."""
    store = load_all()
    entries = store.setdefault(customer_name, [])
    for entry in entries:
        if session_id is not None and entry["session_id"] == session_id:
            entry["note"] = note
            break
    else:
        entries.append({"session_id": session_id, "note": note})
    _write(store)


def clear(customer_name: str) -> None:
    store = load_all()
    store.pop(customer_name, None)
    _write(store)


def load_all() -> dict[str, list[dict]]:
    if not config.MEMORY_FILE.exists():
        return {}
    return json.loads(config.MEMORY_FILE.read_text(encoding="utf-8"))


def _write(store: dict) -> None:
    config.MEMORY_FILE.write_text(json.dumps(store, indent=2, ensure_ascii=False), encoding="utf-8")
