"""
The LLM: the only file that talks to Gemini.

The model is stateless. It remembers nothing between calls, so every call must
send everything it needs: instructions, conversation so far, available tools.
"""

import time

import requests

from app import config

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
MAX_TRIES = 3


class LLMError(Exception):
    """Gemini could not give us a reply."""


def generate(contents: list, system_prompt: str, tools: list | None = None) -> dict:
    """Send the conversation to Gemini and return its reply (a "content" dict)."""
    body = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": {"thinkingConfig": {"thinkingLevel": "minimal"}},
    }
    if tools:
        body["tools"] = [{"functionDeclarations": tools}]

    data = _post(body)
    candidates = data.get("candidates") or [{}]
    return candidates[0].get("content", {})


def _post(body: dict) -> dict:
    for attempt in range(1, MAX_TRIES + 1):
        try:
            response = requests.post(
                URL.format(model=config.GEMINI_MODEL),
                headers={"x-goog-api-key": config.GEMINI_API_KEY},
                json=body,
                timeout=60,
            )
        except requests.RequestException as error:
            raise LLMError(f"Could not reach Gemini: {type(error).__name__}") from error

        if response.status_code == 429 and attempt < MAX_TRIES:
            time.sleep(5 * attempt)  # rate limited: wait, then try again
            continue

        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.status_code != 200:
            message = data.get("error", {}).get("message", "unknown error")
            raise LLMError(f"Gemini error {response.status_code}: {message}")
        return data
