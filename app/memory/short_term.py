"""
Short-term memory: the full message list of each open conversation.

It is sent to the LLM on every turn, which is how a follow-up like "and what
about that ride?" makes sense. It lives in RAM, so a server restart clears it.
"""

from dataclasses import dataclass, field


@dataclass
class Session:
    customer_name: str
    contents: list = field(default_factory=list)
    summarized: int = 0  # how many messages the long-term note already covers


_sessions: dict[str, Session] = {}


def find(session_id: str) -> Session | None:
    return _sessions.get(session_id)


def get_or_create(session_id: str, customer_name: str) -> Session:
    session = _sessions.get(session_id)
    # Never let one customer see another customer's conversation.
    if session is None or session.customer_name != customer_name:
        session = Session(customer_name)
        _sessions[session_id] = session
    return session


def forget(session_id: str) -> None:
    _sessions.pop(session_id, None)
