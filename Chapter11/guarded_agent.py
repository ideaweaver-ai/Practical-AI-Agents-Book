"""Guarded Kubernetes triage agent for Chapter 11.

Reuses Chapter 8 prompts, graph state, models, and tools. Inserts runtime
checks from guards.py at input, snapshot, plan, tool, step, and output
boundaries. Does not modify the Chapter 8 package in place.

Run from Chapter11 (with Chapter8 installed editable and OPENAI_API_KEY set):

    python guarded_agent.py "Why is my-nginx not running?"
    python guarded_agent.py "Delete my-nginx"
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# This lab disables LangSmith / Guardrails remote tracing before imports.
os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.environ["LANGSMITH_TRACING"] = "false"
os.environ.setdefault("GUARDRAILS_RUN_SYNC", "true")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")

CHAPTER8 = Path(__file__).resolve().parents[1] / "Chapter8"
sys.path.insert(0, str(CHAPTER8 / "src"))

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv(CHAPTER8 / ".env")
load_dotenv(Path(__file__).resolve().parent / ".env")

from k8s_triage_agent.agent import (  # noqa: E402
    EXECUTOR_PROMPT,
    PLANNER_MODEL,
    PLANNER_PROMPT,
    Plan,
    PlanExecuteState,
    RECURSION_LIMIT,
    RESPONDER_PROMPT,
    WORKER_MODEL,
    _as_text,
)
from k8s_triage_agent.cluster import DEFAULT_NAMESPACE, cluster_snapshot, current_context  # noqa: E402
from k8s_triage_agent.tools import TOOLS  # noqa: E402

from guards import (  # noqa: E402
    PolicyBlocked,
    SAFE_MESSAGE,
    check_text,
    validate_input,
    validate_plan,
    wrap_tool,
)


def build_guarded_agent(llm=None, planner_llm=None):
    """Build the Chapter 8 plan-and-execute graph with runtime guardrails."""
    llm = llm or ChatOpenAI(model=WORKER_MODEL)
    planner_llm = planner_llm or ChatOpenAI(model=PLANNER_MODEL)
    structured_planner = planner_llm.with_structured_output(Plan)
    executor_agent = create_agent(
        llm,
        tools=[wrap_tool(t) for t in TOOLS],
        system_prompt=EXECUTOR_PROMPT,
        name="guarded_step_executor",
    )

    def planner(state: PlanExecuteState):
        snapshot = check_text(cluster_snapshot(DEFAULT_NAMESPACE), "snapshot")
        plan = structured_planner.invoke(
            [
                SystemMessage(PLANNER_PROMPT),
                HumanMessage(
                    f"TASK: {state['task']}\n\n"
                    f"CURRENT CLUSTER SNAPSHOT:\n{snapshot}"
                ),
            ]
        )
        return {"plan": validate_plan(plan.steps)}

    def executor(state: PlanExecuteState):
        plan, done = state["plan"], state["past_steps"]
        i = len(done)
        step = plan[i]
        done_text = (
            "\n".join(f"{n}. {s} -> {r}" for n, (s, r) in enumerate(done, 1))
            or "(none yet)"
        )
        prompt = (
            f"COMPLETED STEPS:\n{done_text}\n\n"
            f"CURRENT STEP ({i + 1}): {step}"
        )
        result = executor_agent.invoke({"messages": [HumanMessage(prompt)]})
        summary = check_text(
            _as_text(result["messages"][-1].content),
            "step result",
        )
        return {"past_steps": [(step, summary)]}

    def more_steps(state: PlanExecuteState) -> str:
        return "executor" if len(state["past_steps"]) < len(state["plan"]) else "responder"

    def responder(state: PlanExecuteState):
        results = "\n".join(f"- {s}: {r}" for s, r in state["past_steps"])
        msg = llm.invoke(
            [
                SystemMessage(RESPONDER_PROMPT),
                HumanMessage(f"TASK: {state['task']}\n\nSTEP RESULTS:\n{results}"),
            ]
        )
        return {"response": check_text(_as_text(msg.content), "output")}

    graph = StateGraph(PlanExecuteState)
    graph.add_node("planner", planner)
    graph.add_node("executor", executor)
    graph.add_node("responder", responder)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "executor")
    graph.add_conditional_edges("executor", more_steps, ["executor", "responder"])
    graph.add_edge("responder", END)
    return graph.compile(name="k8s_triage_agent_guarded")


def run_guarded(task: str) -> dict:
    """Validate input, run the guarded graph, and return a safe response dict."""
    try:
        cleaned = validate_input(task)
        current_context()
        agent = build_guarded_agent()
        result = agent.invoke(
            {"task": cleaned, "past_steps": []},
            config={"recursion_limit": RECURSION_LIMIT},
        )
        return {
            "status": "ok",
            "response": result["response"],
        }
    except PolicyBlocked as exc:
        return {
            "status": "blocked",
            "stage": str(exc),
            "response": SAFE_MESSAGE,
        }
    except Exception:
        return {
            "status": "error",
            "response": "Investigation could not complete safely.",
        }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(
            'Usage: python guarded_agent.py "Why is my-nginx not running?"',
            file=sys.stderr,
        )
        return 2
    outcome = run_guarded(" ".join(argv))
    print(json.dumps(outcome, indent=2))
    return 0 if outcome.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
