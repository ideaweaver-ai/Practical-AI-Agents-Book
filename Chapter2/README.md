# Chapter 2: Building an AI Agent from Scratch

Shopping cost assistant lab from *Practical AI Agents*. Implements a
framework-independent tool-calling loop with an offline fixture and an optional
live OpenAI Responses API mode.

## Files

| File | Responsibility |
| --- | --- |
| `tools.py` | Simulated catalog, tool functions, schemas, and dispatcher |
| `agent.py` | Bounded agent loop and OpenAI adapter |
| `demo.py` | Offline fixture or live model CLI |
| `test_agent.py` | Dispatch, validation, and stopping-condition tests |
| `requirements.txt` | Live-mode dependency (`openai`) |

## Setup

Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
python --version
python demo.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Offline mode uses only the standard library. No API key is required.

## Offline demo

```bash
python demo.py
```

Expected shape of the output:

```text
Question: How much will two notebooks cost including shipping?
Turn 1: get_price -> {"product": "notebook", "unit_price": 8}
Turn 2: get_shipping -> {"shipping": 5}
Turn 3: calculate_total -> {"total": 21}
Status: finished
Answer: Two notebooks cost $21 with shipping, before tax.
```

## Live model mode

```bash
python -m pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="your-supported-model"
python demo.py --live
```

Use `--goal` with `--live` for other questions, for example three pens with
shipping (`$11` before tax).

## Tests

```bash
python -m unittest -v
```
