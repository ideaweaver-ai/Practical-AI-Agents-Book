# Chapter 13 — Debugging and Optimizing AI Agents

IT Helpdesk assistant lab that measures token use, then applies deferred tool
loading, embedding-based tool discovery, and conversation compression.

## File

| File | Purpose |
|------|---------|
| `helpdesk_agent.py` | Ten demo tools, agent loop, and all four experiments |

Dependencies come from the repository-root `requirements.txt` (`openai`).

## Setup

```bash
# From the repository root
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
# Optional overrides:
# export OPENAI_MODEL=gpt-6-luna
# export OPENAI_EMBED_MODEL=text-embedding-3-small
cd Chapter13
```

## Experiments

```bash
# Experiment 1 — all tools loaded every request
python helpdesk_agent.py baseline

# Experiment 2 — deferred loading + keyword search
python helpdesk_agent.py keyword

# Experiment 3 — deferred loading + semantic search
python helpdesk_agent.py semantic

# Experiment 4 — full history vs compressed history
python helpdesk_agent.py compression

# Extra: greeting with tools vs without tools (§13.3.4)
python helpdesk_agent.py compare
```

Record total input tokens, output tokens, and execution time for each run.
For semantic search, also note embedding tokens. For compression, note the
summarization request cost separately.

## Expected compression facts

When using the demo VPN log data, follow-up answers should preserve:

| Field | Value |
|-------|-------|
| Incident ID | INC-204 |
| Error code | AUTH-504 |
| Next update | 10:00 |
