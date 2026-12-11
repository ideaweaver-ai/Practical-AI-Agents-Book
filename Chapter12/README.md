# Chapter 12 — Adding Memory to AI Agents Using Mem0

Extends the Chapter 7 LangGraph chatbot with Mem0 long-term memory so the
assistant can retain and recall user facts across independent invocations.

## Files

| File | Purpose |
|------|---------|
| `chatbot_with_memory.py` | LangGraph chatbot + Mem0 search/add in `chat_node` |
| `mem0_basics.py` | Standalone Mem0 add/search example from §12.4 |
| `demo.py` | Runs the chapter test scenarios (§12.6–12.8) |
| `requirements.txt` | Python dependencies |

## Setup

```bash
cd Chapter12
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
```

The open-source Mem0 library uses OpenAI and a local Qdrant store by default.
No separate Mem0 API key is required.

## Run

```bash
# Standalone Mem0 example
python mem0_basics.py

# Chapter scenarios (name recall, preferences, multi-user isolation)
python demo.py

# Interactive chat (optional user_id argument; default: prashant)
python chatbot_with_memory.py
python chatbot_with_memory.py john
```

## Notes

- Memories are scoped by `user_id`; one user cannot read another's memories.
- Only the user's message is passed to `memory.add()`, not the model reply.
- Extracted memories can vary between runs because Mem0 uses an LLM.
- Local Mem0 storage may be lost if the environment is reset.
