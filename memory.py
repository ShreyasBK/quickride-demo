"""
Persistent memory — summarize a conversation and reload it in the next session.
Uses a simple JSON file as the store (SQLite would be overkill for a demo).
"""

import json
import os
from pathlib import Path

MEMORY_FILE = Path(__file__).parent / "memories.json"


def _load_store() -> dict:
    if MEMORY_FILE.exists():
        return json.loads(MEMORY_FILE.read_text())
    return {}


def _save_store(store: dict):
    MEMORY_FILE.write_text(json.dumps(store, indent=2, ensure_ascii=False))


def save_memory(customer_name: str, summary: str):
    """Save a conversation summary for a customer."""
    store = _load_store()
    if customer_name not in store:
        store[customer_name] = []
    store[customer_name].append(summary)
    _save_store(store)


def load_memory(customer_name: str) -> str:
    """Load all stored conversation summaries for a customer."""
    store = _load_store()
    entries = store.get(customer_name, [])
    if not entries:
        return ""
    lines = [f"Previous conversation with {customer_name}:"]
    for i, s in enumerate(entries, 1):
        lines.append(f"  {i}. {s}")
    return "\n".join(lines)


def clear_memory(customer_name: str | None = None):
    """Clear memory for one customer, or all if no name given."""
    if customer_name:
        store = _load_store()
        store.pop(customer_name, None)
        _save_store(store)
    else:
        if MEMORY_FILE.exists():
            os.remove(MEMORY_FILE)


def list_memories() -> dict:
    """Return all stored memories."""
    return _load_store()
