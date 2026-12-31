"""
QuickRide tool functions — search_help uses simple keyword matching
(the instructor's machine will have ChromaDB; this keeps the demo portable).
lookup_ride and check_wallet use in-memory data.
"""

import re
from collections import Counter
from data import RIDES, WALLETS, HELP_ARTICLES

# ---------------------------------------------------------------------------
# Simple search using TF-IDF-like cosine similarity (no external model needed)
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> list[str]:
    return re.findall(r'[a-z]+', text.lower())

# Precompute article vectors
_article_tokens = []
_all_vocab = set()
for a in HELP_ARTICLES:
    tokens = _tokenize(f"{a['title']} {a['content']}")
    _article_tokens.append(Counter(tokens))
    _all_vocab.update(tokens)

def _cosine(a: Counter, b: Counter) -> float:
    common = set(a) & set(b)
    if not common:
        return 0.0
    dot = sum(a[k] * b[k] for k in common)
    mag_a = sum(v * v for v in a.values()) ** 0.5
    mag_b = sum(v * v for v in b.values()) ** 0.5
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def search_help(query: str) -> str:
    query_vec = Counter(_tokenize(query))
    scores = []
    for i, article_vec in enumerate(_article_tokens):
        score = _cosine(query_vec, article_vec)
        scores.append((score, i))
    scores.sort(reverse=True)
    top = scores[:2]
    if top[0][0] == 0:
        return "No matching help articles found."
    lines = []
    for score, idx in top:
        a = HELP_ARTICLES[idx]
        similarity = round(score, 3)
        lines.append(f"[{a['title']}] (relevance: {similarity})\n{a['content']}")
    return "\n\n".join(lines)


def lookup_ride(ride_id: str) -> str:
    ride_id = ride_id.strip().upper()
    ride = RIDES.get(ride_id)
    if not ride:
        return f"No ride found with ID {ride_id}. Valid IDs: {', '.join(RIDES.keys())}"
    parts = [
        f"Ride {ride['ride_id']}: {ride['customer']}",
        f"Route: {ride['pickup']} → {ride['drop']}",
        f"Status: {ride['status']}",
        f"Estimated fare: Rs {ride['estimated_fare']}, Actual fare: Rs {ride['actual_fare']}",
        f"Surge factor: {ride['surge_factor']}x",
        f"Distance: estimated {ride['estimated_distance_km']} km, actual {ride['actual_distance_km']} km",
        f"Driver: {ride['driver']}",
    ]
    if "cancel_fee" in ride:
        parts.append(f"Cancel fee: Rs {ride['cancel_fee']} (cancelled after {ride['cancel_time_minutes']} min)")
    if "lost_item" in ride:
        parts.append(f"Lost item reported: {ride['lost_item']}")
    return "\n".join(parts)


def check_wallet(name: str) -> str:
    name = name.strip().title()
    wallet = WALLETS.get(name)
    if not wallet:
        return f"No wallet found for '{name}'. Known customers: {', '.join(WALLETS.keys())}"
    return f"{wallet['name']}'s wallet: Rs {wallet['balance']} (last top-up: {wallet['last_topup']})"


TOOL_FUNCS = {
    "search_help": search_help,
    "lookup_ride": lookup_ride,
    "check_wallet": check_wallet,
}
