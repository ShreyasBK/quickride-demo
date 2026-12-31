"""Tests with a scripted fake LLM: no API key or internet needed. Run: python -m pytest"""

import pytest
from fastapi.testclient import TestClient

from app import config, llm
from app.main import app
from app.tools.registry import run_tool


def says(text):
    return {"role": "model", "parts": [{"text": text}]}


def asks_for(*calls):
    return {"role": "model", "parts": [{"functionCall": {"name": n, "args": a, "id": n}} for n, a in calls]}


@pytest.fixture
def fake_llm(monkeypatch, tmp_path):
    """Replies with the queued items, and records what it was sent."""
    monkeypatch.setattr(config, "GEMINI_API_KEY", "test")
    monkeypatch.setattr(config, "MEMORY_FILE", tmp_path / "memories.json")
    monkeypatch.setattr(config, "DATABASE_FILE", tmp_path / "quickride.db")
    replies, sent = [], []

    def generate(contents, system_prompt, tools=None):
        sent.append({"contents": list(contents), "system": system_prompt})
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(llm, "generate", generate)
    return replies, sent


@pytest.fixture
def client(fake_llm):
    with TestClient(app) as test_client:
        yield test_client


def chat(client, session, message="hi", customer="Ananya", **extra):
    return client.post("/chat", json={"session_id": session, "customer_name": customer, "message": message, **extra})


def test_two_tools_requested_at_once_both_run(client, fake_llm):
    replies, sent = fake_llm
    replies += [asks_for(("lookup_ride", {"ride_id": "R101"}), ("check_wallet", {"name": "Ananya"})), says("Done")]
    data = chat(client, "two-tools").json()
    assert data["answer"] == "Done"
    assert [t["phase"] for t in data["trace"]] == ["remember", "think", "act", "act", "observe", "answer"]
    results = sent[1]["contents"][-1]["parts"]
    assert "Rs 270" in results[0]["functionResponse"]["response"]["output"]
    assert "Rs 500" in results[1]["functionResponse"]["response"]["output"]


def test_agent_knows_the_customer_and_the_conversation(client, fake_llm):
    replies, sent = fake_llm
    replies += [says("one"), says("two")]
    chat(client, "follow-up", "first")
    chat(client, "follow-up", "second")
    assert "talking to: Ananya" in sent[0]["system"]
    assert len(sent[1]["contents"]) == 3


def test_changing_customer_does_not_leak_the_conversation(client, fake_llm):
    replies, sent = fake_llm
    replies += [says("one"), says("two")]
    chat(client, "switch")
    chat(client, "switch", customer="Farhan")
    assert len(sent[1]["contents"]) == 1


def test_ending_a_session_creates_a_note_used_next_time(client, fake_llm):
    replies, sent = fake_llm
    replies += [says("Hello"), says("Asked about R101."), says("Welcome back"), says("Hi")]
    chat(client, "day-1")
    assert client.post("/session/day-1/end", json={}).json() == {"saved_note": "Asked about R101."}
    chat(client, "day-2")
    assert "Asked about R101." in sent[2]["system"]
    chat(client, "day-3", use_memory=False)
    assert "Asked about R101." not in sent[3]["system"]


def test_note_is_saved_after_each_answer_and_updated_in_place(client, fake_llm):
    replies, sent = fake_llm
    replies += [says("a"), says("Note v1"), says("b"), says("Note v2")]
    chat(client, "auto")
    assert client.post("/session/auto/save").json() == {"saved_note": "Note v1"}
    chat(client, "auto")
    assert "Note v1" not in sent[2]["system"]  # already in short-term memory
    client.post("/session/auto/save")
    assert client.get("/memory/Ananya").json() == {"notes": ["Note v2"]}
    # Nothing new to summarise, so ending the session makes no LLM call.
    assert client.post("/session/auto/end", json={}).json() == {"saved_note": None}
    assert len(sent) == 4


def test_customers_come_from_the_database(client):
    names = [customer["name"] for customer in client.get("/customers").json()]
    assert names == ["Ananya", "Bhaskar", "Chandini", "Dinesh", "Esha", "Farhan"]


def test_tool_input_cannot_inject_sql(client):
    assert "No wallet found" in run_tool("check_wallet", {"name": "x' OR '1'='1"})
    assert "No ride found" in run_tool("lookup_ride", {"ride_id": "x' OR '1'='1"})


def test_failed_llm_call_keeps_the_conversation(client, fake_llm):
    replies, sent = fake_llm
    replies += [says("one"), llm.LLMError("boom"), llm.LLMError("boom"), says("A note")]
    chat(client, "fails")
    assert chat(client, "fails").status_code == 502
    assert client.post("/session/fails/end", json={}).status_code == 502
    assert client.post("/session/fails/end", json={}).json()["saved_note"] == "A note"


def test_agent_gives_up_and_survives_bad_tool_calls(client, fake_llm):
    replies, _ = fake_llm
    replies += [asks_for(("lookup_ride", {"wrong": 1}))] * 5
    data = chat(client, "stuck").json()
    assert data["trace"][-1]["phase"] == "give_up"
    assert "failed" in data["trace"][2]["result"]


def test_missing_key_stops_startup(monkeypatch):
    monkeypatch.setattr(config, "GEMINI_API_KEY", "")
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY is missing"):
        with TestClient(app):
            pass
