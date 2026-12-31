"""Shortcut so that `uvicorn server:app --reload` works too. The real app is in app/main.py."""

from app.main import app  # noqa: F401
