# QuickRide Support Agent Demo

A small but complete AI support agent for QuickRide, a pretend ride-hailing app in
Bengaluru. It runs on your own machine and is laid out like a real application, so
you can point at the file where each idea lives. Built for IITP-AIML Session 17.2.

| Idea | In one line | Where |
|------|-------------|-------|
| **LLM** | Predicts text. Remembers nothing between calls, and cannot do anything by itself. | `app/llm.py` |
| **Tool** | A normal Python function, plus a description the LLM can read. | `app/tools/` |
| **Memory** | Text we store and send back to the LLM. | `app/memory/` |
| **Agent** | LLM + tools + memory, running in a loop until the job is done. | `app/agent/loop.py` |

## Setup

You need Python 3.10 or newer. Run everything from the folder that contains this README.

```bash
pip install -r requirements.txt
cp .env.example .env        # Windows Command Prompt: copy .env.example .env
```

Put your Gemini API key in `.env`, then start the server:

```bash
uvicorn app.main:app --reload
```

Open <http://localhost:8000>. Never share or commit your `.env` file.

## What happens when a customer sends a message

```
Browser ──POST /chat──> main.py
                          │ 1. recall memory     (memory/)
                          │ 2. build the prompt  (agent/prompt.py)
                          │ 3. run the agent     (agent/loop.py)
                          │
                          │      ┌──> THINK    ask the LLM (llm.py)
                          │      │      │ wants a tool?
                          │      │      ├── no ──> ANSWER
                          │      │      yes
                          │      │      ▼
                          │      │    ACT      run it (tools/)
                          │      │      ▼
                          │      └─── OBSERVE  add the result to the conversation
                          │
                          │ 4. save the turn     (memory/short_term.py)
Browser <──answer+trace── ┘ 5. reply

Then, in the background: POST /session/{id}/save
                          │ summarise the chat into one long-term note
                          │ (memory/summarizer.py -> memories.json)
```

## Project structure

```
app/
├── main.py              Web routes. Start reading at chat()
├── config.py            Loads .env and settings
├── llm.py               The only file that talks to Gemini
├── agent/
│   ├── loop.py          Think, act, observe, answer
│   └── prompt.py        The agent's instructions
├── tools/
│   ├── registry.py      The list of tools, and how to run one
│   ├── search_help.py   Search the help center
│   ├── lookup_ride.py   Look up a ride
│   └── check_wallet.py  Check a wallet balance
├── memory/
│   ├── short_term.py    The current conversation (RAM)
│   ├── long_term.py     Notes about each customer (memories.json)
│   └── summarizer.py    Turns a conversation into a note
├── database.py          Reads quickride.db (SQLite)
└── data/seed.sql        The pretend company data; creates quickride.db on first start
server.py                Shortcut: lets "uvicorn server:app" work too
static/                  The chat page: index.html, styles.css, app.js
tests/test_app.py        Tests using a fake LLM (no key needed)
```

## Classroom walkthrough

Watch the side panel at each step.

1. **Tool.** As Ananya, ask *"What is my wallet balance?"* The LLM asks for
   `check_wallet`, our code runs it, and the LLM words the answer.
2. **Agent.** Ask *"My ride R101 had surge pricing. Is that fair?"* The agent usually
   needs both the ride and the policy, and decides that by itself.
3. **Short-term memory.** Ask *"Who was the driver?"* without naming the ride. It
   works because the whole conversation is sent again.
4. **Long-term memory.** After every answer the chat is summarised into a note. Open
   the Long-term tab and `memories.json` to see it. Then click **New session** (or
   restart the server) and ask *"What did I contact you about last time?"*
5. **No memory.** Switch off long-term memory, click **New session** and ask again.
   The agent no longer knows.

The LLM chooses its own steps, so the exact tools can differ from run to run.

## Where the data lives

| Data | Where |
|------|-------|
| Customers, wallets, rides, help articles | `quickride.db`, created from `app/data/seed.sql` |
| Long-term notes | `memories.json` |
| Current conversation | the server's RAM |

The LLM never sees the database. It asks for a tool, and the tool runs the SQL.
To change the data, edit `seed.sql`, stop the server, delete `quickride.db`, and
start again. New customers appear in the page by themselves.

## Exercises

1. Add a tool, such as `request_refund(ride_id, reason)`: create its file in
   `app/tools/`, then add one line to `registry.py`. The loop does not change.
2. Set `MAX_STEPS = 1` in `loop.py`. Which questions stop working, and why?
3. Ask, as Ananya, for Farhan's wallet balance. Should that be allowed? Change the
   code so that the tool gets the customer from the session, not from the LLM.

## Tests

```bash
pip install pytest httpx
python -m pytest
```

## How it connects to the course

| Session | What this app demonstrates |
|---------|--------------------------|
| 17.1    | The ReAct loop: the agent reasons step by step |
| 17.2    | Function calling replaces text parsing; memory keeps context |
| 18.1    | The FastAPI backend: these are the endpoints your agent calls |
| 18.3    | Evaluation: how to measure whether the agent answered correctly |
