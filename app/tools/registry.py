"""The agent's toolbox. To add a tool, write its file and add one line here."""

from app.tools import check_wallet, lookup_ride, search_help

# name -> (definition for the LLM, function for us)
TOOLS = {
    "search_help": (search_help.DEFINITION, search_help.search_help),
    "lookup_ride": (lookup_ride.DEFINITION, lookup_ride.lookup_ride),
    "check_wallet": (check_wallet.DEFINITION, check_wallet.check_wallet),
}


def definitions() -> list[dict]:
    """The menu of tools that is sent to the LLM."""
    return [definition for definition, _ in TOOLS.values()]


def run_tool(name: str, args: dict) -> str:
    """Run one tool. Errors are returned as text so the LLM can react to them."""
    if name not in TOOLS:
        return f"Unknown tool: {name}"
    _, function = TOOLS[name]
    try:
        return function(**args)
    except Exception as error:
        return f"Tool {name} failed: {error}"
