"""Chapter 12.4 — Standalone Mem0 add/search example (no LangGraph).

Requires OPENAI_API_KEY. Uses the open-source Mem0 defaults (OpenAI + local
Qdrant). No separate Mem0 API key is required.
"""

from __future__ import annotations

import os
import sys

from mem0 import Memory

if not os.environ.get("OPENAI_API_KEY"):
    sys.exit("Set OPENAI_API_KEY in your environment before running this script.")

from pathlib import Path

STORE_PATH = str(Path(__file__).resolve().parent / ".mem0_store")

# gpt-6-luna rejects Mem0's defaults (temperature=0.1, max_tokens).
# Mark it as a reasoning model so Mem0 omits those unsupported params.
memory = Memory.from_config(
    {
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "path": STORE_PATH,
                "collection_name": "chapter12_memories",
            },
        },
        "llm": {
            "provider": "openai",
            "config": {
                "model": "gpt-6-luna",
                "temperature": 1,
                "is_reasoning_model": True,
            },
        },
    }
)

memory.add(
    [
        {
            "role": "user",
            "content": "My favorite programming language is Python.",
        }
    ],
    user_id="user123",
)

results = memory.search(
    "Which programming language do I prefer?",
    filters={"user_id": "user123"},
    top_k=3,
)

for item in results["results"]:
    print(item["memory"])
