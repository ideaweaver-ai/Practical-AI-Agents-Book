"""Run the offline fixture or a live OpenAI model from the command line."""

from __future__ import annotations

import argparse
import json
from types import SimpleNamespace

from agent import make_openai_model, run_agent

DEFAULT_GOAL = "How much will two notebooks cost including shipping?"
FINAL_ANSWER = "Two notebooks cost $21 with shipping, before tax."


class FixtureResponse:
    def __init__(self, status, output, output_text="", response_id="fixture"):
        self.status = status
        self.output = output
        self.output_text = output_text
        self.id = response_id


def make_fixture_model(goal=DEFAULT_GOAL):
    """Deterministic scripted model for the default shopping question."""
    if goal != DEFAULT_GOAL:
        raise SystemExit(
            "Offline fixture supports only the default goal. "
            "Use --live --goal for other questions."
        )

    step = {"n": 0}
    results = {"unit_price": None, "shipping": None}

    def function_call(name, arguments, call_id):
        return SimpleNamespace(
            type="function_call",
            name=name,
            arguments=arguments,
            call_id=call_id,
        )

    def ask(pending, previous_id):
        del previous_id
        step["n"] += 1
        n = step["n"]

        if n == 1:
            return FixtureResponse(
                "completed",
                [
                    function_call(
                        "get_price",
                        json.dumps({"product": "notebook"}),
                        "call_price",
                    )
                ],
                response_id="fixture-1",
            )

        if n == 2:
            for item in pending:
                if item.get("call_id") == "call_price":
                    results["unit_price"] = json.loads(item["output"])["unit_price"]
            return FixtureResponse(
                "completed",
                [function_call("get_shipping", "{}", "call_shipping")],
                response_id="fixture-2",
            )

        if n == 3:
            for item in pending:
                if item.get("call_id") == "call_shipping":
                    results["shipping"] = json.loads(item["output"])["shipping"]
            arguments = json.dumps(
                {
                    "unit_price": results["unit_price"],
                    "quantity": 2,
                    "shipping": results["shipping"],
                }
            )
            return FixtureResponse(
                "completed",
                [function_call("calculate_total", arguments, "call_total")],
                response_id="fixture-3",
            )

        return FixtureResponse(
            "completed",
            [],
            output_text=FINAL_ANSWER,
            response_id="fixture-final",
        )

    return ask


def print_result(goal, status, answer, trace):
    print(f"Question: {goal}")
    for turn, name, result in trace:
        print(f"Turn {turn}: {name} -> {json.dumps(result)}")
    print(f"Status: {status}")
    print(f"Answer: {answer}")


def main():
    parser = argparse.ArgumentParser(
        description="Shopping cost assistant demo (offline fixture or live model)."
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Use the OpenAI Responses API instead of the offline fixture.",
    )
    parser.add_argument(
        "--goal",
        default=DEFAULT_GOAL,
        help="Question for the agent (custom goals require --live).",
    )
    args = parser.parse_args()

    ask = make_openai_model() if args.live else make_fixture_model(args.goal)
    status, answer, trace = run_agent(args.goal, ask)
    print_result(args.goal, status, answer, trace)


if __name__ == "__main__":
    main()
