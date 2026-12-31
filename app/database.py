"""
The database: a single SQLite file, quickride.db. It holds the company's data
(customers, wallets, rides, help articles). Only the tools and the customer list
read it. The LLM never does: it has to ask for a tool.
"""

import sqlite3
from contextlib import closing

from app import config


def query(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    """Run a SELECT. Always pass values through params, never inside the SQL text:
    the LLM chooses those values, so they cannot be trusted."""
    with closing(sqlite3.connect(config.DATABASE_FILE)) as connection:
        connection.row_factory = sqlite3.Row
        return connection.execute(sql, params).fetchall()


def create_if_missing() -> None:
    """On the first start, build the database from seed.sql."""
    if config.DATABASE_FILE.exists():
        return
    # Build under another name first, so a mistake in seed.sql leaves no half-made database.
    unfinished = config.DATABASE_FILE.with_suffix(".tmp")
    unfinished.unlink(missing_ok=True)
    with closing(sqlite3.connect(unfinished)) as connection:
        connection.executescript(config.SEED_FILE.read_text(encoding="utf-8"))
        connection.commit()
    unfinished.replace(config.DATABASE_FILE)
