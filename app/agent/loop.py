"""
The agent loop, the heart of the app.

    THINK    ask the LLM what to do next
    ACT      if it asked for tools, run them
    OBSERVE  add the results to the conversation, then go back to THINK
    ANSWER   if it replied with text instead, we are done

The LLM never runs a tool itself. It only *asks* for one, by returning a
functionCall. Our code runs the tool and reports back.
"""

from dataclasses import dataclass

from app import llm
from app.tools import registry

MAX_STEPS = 5  # stops a confused agent from looping forever
GIVE_UP = "I could not find an answer after several attempts. Please try rephrasing your question."


@dataclass
class AgentResult:
    answer: str
    contents: list  # the updated conversation, to be kept in short-term memory
    trace: list[dict]  # what happened at each step, shown in the side panel


def run_agent(message: str, history: list, system_prompt: str) -> AgentResult:
    contents = history + [{"role": "user", "parts": [{"text": message}]}]
    trace = []

    for step in range(1, MAX_STEPS + 1):
        # THINK
        reply = llm.generate(contents, system_prompt, registry.definitions())
        parts = reply.get("parts", [])
        calls = [part["functionCall"] for part in parts if "functionCall" in part]
        text = "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()

        if not calls:
            if not text:
                break  # empty reply: give up below
            # ANSWER
            contents.append(reply)
            trace.append({"phase": "answer", "step": step})
            return AgentResult(text, contents, trace)

        contents.append(reply)
        trace.append({"phase": "think", "step": step, "tools": [call["name"] for call in calls]})

        # The model may ask for several tools at once. Every request needs a result.
        results = []
        for call in calls:
            name, args = call["name"], call.get("args", {})

            # ACT
            output = registry.run_tool(name, args)
            trace.append({"phase": "act", "step": step, "tool": name, "args": args, "result": output})

            response = {"name": name, "response": {"output": output}}
            if "id" in call:
                response["id"] = call["id"]
            results.append({"functionResponse": response})

        # OBSERVE
        contents.append({"role": "user", "parts": results})
        trace.append({"phase": "observe", "step": step, "count": len(results)})

    contents.append({"role": "model", "parts": [{"text": GIVE_UP}]})
    trace.append({"phase": "give_up", "step": step})
    return AgentResult(GIVE_UP, contents, trace)
