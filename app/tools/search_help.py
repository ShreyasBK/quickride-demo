"""
Tool: search the help center.

Scores each article by how many words it shares with the query (cosine
similarity on word counts). A real app would use embeddings and a vector
database, but the agent would not notice: the tool's interface stays the same.
"""

import re
from collections import Counter

from app.database import query as run_sql

DEFINITION = {
    "name": "search_help",
    "description": "Search the QuickRide help center for policies and articles about fares, cancellations, refunds, wallets, safety, and ratings.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "What to search for in the help center",
            }
        },
        "required": ["query"],
    },
}


def search_help(query: str) -> str:
    query_words = _count_words(query)
    scored = [
        (_similarity(query_words, _count_words(f"{article['title']} {article['content']}")), article)
        for article in run_sql("SELECT title, content FROM help_articles")
    ]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    top = [(score, article) for score, article in scored[:2] if score > 0]
    if not top:
        return "No matching help articles found."
    return "\n\n".join(
        f"[{article['title']}] (relevance: {score:.3f})\n{article['content']}"
        for score, article in top
    )


def _count_words(text: str) -> Counter:
    return Counter(re.findall(r"[a-z]+", text.lower()))


def _similarity(a: Counter, b: Counter) -> float:
    """Cosine similarity: 0 = no words in common, 1 = identical."""
    dot = sum(a[word] * b[word] for word in set(a) & set(b))
    if dot == 0:
        return 0.0
    length_a = sum(count * count for count in a.values()) ** 0.5
    length_b = sum(count * count for count in b.values()) ** 0.5
    return dot / (length_a * length_b)
