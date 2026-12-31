# QuickRide Support Agent Demo

A complete end-to-end demo of an AI-powered customer support agent for QuickRide,
a ride-hailing app in Bengaluru. Built for IITP-AIML Session 17.2.

## What it shows

- **Function calling** — the model requests tools via structured JSON (not text parsing)
- **Tool definitions** — name, description, and parameter schema for each tool
- **Conversation memory** — the full chat history is passed to the model, so it remembers earlier messages
- **Persistent memory** — conversation summaries are saved and loaded across sessions

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your Gemini API key

```bash
# Windows (Command Prompt)
set GEMINI_API_KEY=your-key-here

# Windows (PowerShell)
$env:GEMINI_API_KEY="your-key-here"

# Mac/Linux
export GEMINI_API_KEY=your-key-here
```

### 3. Run the server

```bash
cd quickride-demo
uvicorn server:app --reload
```

### 4. Open the app

Go to [http://localhost:8000](http://localhost:8000)

## Project structure

```
quickride-demo/
├── server.py          # FastAPI server with /chat, /memory endpoints
├── agent.py           # Function-calling agent loop (Gemini 3.6 Flash)
├── tools.py           # search_help (ChromaDB), lookup_ride, check_wallet
├── memory.py          # Persistent memory (JSON file store)
├── data.py            # QuickRide data: 6 customers, 5 rides, 10 help articles
├── requirements.txt
├── README.md
└── static/
    └── index.html     # Chat UI with live tool-call side panel
```

## How it connects to the course

| Session | What this app demonstrates |
|---------|--------------------------|
| 17.1    | The ReAct loop — the agent reasons step by step |
| 17.2    | Function calling replaces text parsing; memory keeps context |
| 18.1    | The FastAPI backend — these are the endpoints your agent calls |
| 18.3    | Evaluation — how to measure whether the agent answered correctly |
