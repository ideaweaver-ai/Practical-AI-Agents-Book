"""Chapter 12.6–12.8 — Exercise the Mem0 chatbot scenarios from the chapter.

Runs:
1. Store a name for user "prashant"
2. Ask for the name in a new invocation (no prior messages)
3. Store job + language preference
4. Ask which language to use when teaching
5. List stored memories
6. Ask the same name question as a different user ("john")
"""

from __future__ import annotations

from chatbot_with_memory import ask, close_memory, list_memories


def main() -> None:
    print("=== 12.6.1 Provide name ===")
    print(ask("prashant", "My name is Prashant"))
    print()

    print("=== 12.6.2 Recall name in a new invocation ===")
    print(ask("prashant", "What is my name?"))
    print()

    print("=== 12.6.3 Provide preferences ===")
    print(ask("prashant", "I work as a DevOps engineer and prefer Python."))
    print()

    print("=== 12.6.3 Ask for teaching language ===")
    print(
        ask(
            "prashant",
            "What programming language should you use when teaching me?",
        )
    )
    print()

    print("=== 12.7 Stored memories for prashant ===")
    for item in list_memories("prashant"):
        print(item)
    print()

    print("=== 12.8 Different user has no shared memory ===")
    print(ask("john", "What is my name?"))
    print()
    print("Demo completed successfully.")


if __name__ == "__main__":
    try:
        main()
    finally:
        close_memory()
