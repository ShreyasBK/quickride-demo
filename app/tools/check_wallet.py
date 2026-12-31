"""Tool: check a customer's wallet balance."""

from app.database import query

DEFINITION = {
    "name": "check_wallet",
    "description": "Check a customer's QuickRide wallet balance and last top-up date.",
    "parameters": {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "The customer's first name",
            }
        },
        "required": ["name"],
    },
}


def check_wallet(name: str) -> str:
    name = name.strip().title()
    rows = query("SELECT * FROM wallets WHERE customer = ?", (name,))
    if not rows:
        known = [row["customer"] for row in query("SELECT customer FROM wallets ORDER BY customer")]
        return f"No wallet found for '{name}'. Known customers: {', '.join(known)}"
    wallet = rows[0]
    return f"{wallet['customer']}'s wallet: Rs {wallet['balance']} (last top-up: {wallet['last_topup']})"
