"""
QuickRide agent — function calling loop using Gemini 3.6 Flash.
Supports conversation memory (within session) and persistent memory (across sessions).
"""

import time
import requests
from data import SYSTEM_PROMPT, TOOL_DEFINITIONS
from tools import TOOL_FUNCS

# ---------------------------------------------------------------------------
# Gemini API helpers
# ---------------------------------------------------------------------------

CHAT_MODEL = "gemini-3.6-flash"
BASE = "https://generativelanguage.googleapis.com/v1beta/models/"
SETTINGS = {"thinkingConfig": {"thinkingLevel": "minimal"}}
PAUSE = 1  # seconds between API calls


def post(address: str, body: dict, api_key: str) -> dict:
    """POST to Gemini with retry on 429."""
    for attempt in range(3):
        resp = requests.post(
            BASE + address,
            headers={"x-goog-api-key": api_key},
            json=body,
        )
        if resp.status_code == 429:
            wait = 15 * (attempt + 1)
            time.sleep(wait)
            continue
        data = resp.json()
        if resp.status_code != 200:
            raise RuntimeError(
                f"Gemini API error {resp.status_code}: "
                f"{data.get('error', {}).get('message', 'unknown')}"
            )
        return data
    raise RuntimeError("Rate limited 3 times in a row.")


def call_with_tools(contents: list, api_key: str) -> dict:
    body = {
        "contents": contents,
        "tools": [{"functionDeclarations": TOOL_DEFINITIONS}],
        "generationConfig": SETTINGS,
    }
    data = post(CHAT_MODEL + ":generateContent", body, api_key)
    time.sleep(PAUSE)
    return data


# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------

def run_agent(
    message: str,
    api_key: str,
    history: list | None = None,
    context: str = "",
    max_steps: int = 5,
) -> dict:
    """
    Run the function-calling agent.

    Returns:
        {
            "answer": str,
            "steps": [{"tool": str, "args": dict, "result": str}, ...],
            "contents": list  (updated conversation history)
        }
    """
    if history is not None:
        contents = list(history)
        contents.append({"role": "user", "parts": [{"text": message}]})
    else:
        user_text = SYSTEM_PROMPT
        if context:
            user_text += "\n\n" + context
        user_text += "\n\nCustomer: " + message
        contents = [{"role": "user", "parts": [{"text": user_text}]}]

    steps = []

    for step_num in range(1, max_steps + 1):
        data = call_with_tools(contents, api_key)

        candidate = data.get("candidates", [{}])[0]
        model_content = candidate.get("content", {})
        parts = model_content.get("parts", [])

        fc = None
        text_parts = []
        for part in parts:
            if "functionCall" in part:
                fc = part["functionCall"]
            if "text" in part:
                text_parts.append(part["text"])

        if fc:
            tool_name = fc["name"]
            tool_args = fc.get("args", {})
            call_id = fc.get("id", "")

            func = TOOL_FUNCS.get(tool_name)
            if func:
                result = func(**tool_args)
            else:
                result = f"Unknown tool: {tool_name}"

            steps.append({
                "step": step_num,
                "tool": tool_name,
                "args": dict(tool_args),
                "result": result,
            })

            contents.append(model_content)
            fr = {
                "functionResponse": {
                    "name": tool_name,
                    "response": {"output": result},
                }
            }
            if call_id:
                fr["functionResponse"]["id"] = call_id
            contents.append({"role": "user", "parts": [fr]})

        elif text_parts:
            answer = "\n".join(t.strip() for t in text_parts if t.strip())
            contents.append(model_content)
            return {"answer": answer, "steps": steps, "contents": contents}

    return {
        "answer": "I could not find an answer after several attempts. Please try rephrasing your question.",
        "steps": steps,
        "contents": contents,
    }
