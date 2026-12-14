# Practical AI Agents

<p align="center">
  <img src="assets/cover.jpg" alt="Practical AI Agents — A Hands-On Guide to Building, Evaluating, Debugging, and Securing AI Agents" width="420" />
</p>

**Practical AI Agents** — *A Hands-On Guide to Building, Evaluating, Debugging, and Securing AI Agents*  
by **Prashant Lakhera**

Companion source code for the book. Each `Chapter*` directory maps to hands-on labs from the manuscript. Work through the chapters in order where dependencies apply (for example, Chapter 8 before Chapters 9 and 11).

## Video overview

<p align="center">
  <a href="https://youtu.be/oRgh6BWqzUM">
    <img src="https://img.youtube.com/vi/oRgh6BWqzUM/maxresdefault.jpg" alt="Watch the Practical AI Agents overview on YouTube" width="640" />
  </a>
</p>

<p align="center">
  <a href="https://youtu.be/oRgh6BWqzUM">▶ Watch on YouTube</a>
</p>

## Repository layout

| Directory | Topic |
|-----------|--------|
| [Chapter2](Chapter2/) | Building an AI agent from scratch (shopping cost assistant) |
| [Chapter4](Chapter4/) | n8n — AI Web Search Assistant workflow |
| [Chapter5](Chapter5/) | n8n — RAG, store policy ingestion, GitHub PR review workflows |
| [Chapter6](Chapter6/) | CrewAI — blog writer and Linux performance debugging crews |
| [Chapter8](Chapter8/) | LangGraph Kubernetes triage agent (plan-and-execute, Kind lab) |
| [Chapter9](Chapter9/) | DeepEval offline evaluation suite and goldens |
| [Chapter11](Chapter11/) | Runtime guardrails wrapping the Chapter 8 triage agent |
| [Chapter12](Chapter12/) | LangGraph chatbot with Mem0 long-term memory |
| [Chapter13](Chapter13/) | IT helpdesk agent — token measurement, deferred tools, compression |

Chapter READMEs under each folder describe how to run that lab.

## Setup

Python **3.12+** recommended (3.10+ for Chapter 2). From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
```

For Kubernetes triage labs (Chapters **8**, **9**, **11**), also install the editable Chapter 8 package and bring up the Kind lab:

```bash
python -m pip install -e Chapter8
cd Chapter8 && ./kind/scripts/setup.sh && cd ..
```

Several labs default to **`gpt-6-luna`**. Override with `OPENAI_API_KEY` and, where supported, `OPENAI_MODEL` or chapter-specific settings documented in each README.

## Quick start by chapter

```bash
# Chapter 2 — offline demo (no API key)
python Chapter2/demo.py

# Chapter 6 — CrewAI blog writer
python Chapter6/blog_writer.py

# Chapter 8 — triage question
python Chapter8/main.py "Why is my-nginx not running?"

# Chapter 9 — offline evals (from Chapter9, Kind lab up)
cd Chapter9 && python -m evals.eval_agent

# Chapter 11 — guarded triage
cd Chapter11 && python guarded_agent.py "Why is my-nginx not running?"

# Chapter 12 — Mem0 scenarios
cd Chapter12 && python demo.py

# Chapter 13 — token / tool optimization experiments
cd Chapter13 && python helpdesk_agent.py baseline
```

## License

See [LICENSE](LICENSE).