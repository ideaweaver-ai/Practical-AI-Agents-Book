"""Tests for tool dispatch, validation, and agent stopping conditions."""

from __future__ import annotations

import json
import unittest

from agent import run_agent
from demo import DEFAULT_GOAL, FINAL_ANSWER, make_fixture_model
from tools import dispatch


class FunctionCall:
    def __init__(self, name, arguments, call_id="call"):
        self.type = "function_call"
        self.name = name
        self.arguments = arguments
        self.call_id = call_id


class FakeResponse:
    def __init__(self, status="completed", output=None, output_text="", response_id="r"):
        self.status = status
        self.output = output or []
        self.output_text = output_text
        self.id = response_id


class DispatchTests(unittest.TestCase):
    def test_unknown_tool(self):
        self.assertIn("error", dispatch("place_order", "{}"))

    def test_malformed_json(self):
        self.assertIn("error", dispatch("get_price", "{not-json"))

    def test_unknown_product(self):
        self.assertIn("error", dispatch("get_price", '{"product":"laptop"}'))

    def test_invalid_quantity(self):
        payload = json.dumps(
            {"unit_price": 8, "quantity": 0, "shipping": 5}
        )
        self.assertIn("error", dispatch("calculate_total", payload))

    def test_extra_argument(self):
        self.assertIn(
            "error",
            dispatch("get_price", '{"product":"notebook","extra":1}'),
        )


class ControllerTests(unittest.TestCase):
    def test_fixture_execution(self):
        status, answer, trace = run_agent(DEFAULT_GOAL, make_fixture_model())
        self.assertEqual(status, "finished")
        self.assertEqual(answer, FINAL_ANSWER)
        self.assertEqual(len(trace), 3)
        self.assertEqual(
            [name for _, name, _ in trace],
            ["get_price", "get_shipping", "calculate_total"],
        )
        self.assertEqual(trace[-1][2], {"total": 21})

    def test_model_turn_limit(self):
        def ask(pending, previous_id):
            del pending, previous_id
            return FakeResponse(
                output=[
                    FunctionCall("get_shipping", "{}"),
                ],
                response_id="turn",
            )

        status, message, trace = run_agent("goal", ask, max_turns=2, max_calls=10)
        self.assertEqual(status, "limit")
        self.assertEqual(message, "Model-turn limit reached.")
        self.assertEqual(len(trace), 2)

    def test_tool_call_limit(self):
        def ask(pending, previous_id):
            del pending, previous_id
            return FakeResponse(
                output=[
                    FunctionCall("get_shipping", "{}", "a"),
                    FunctionCall("get_shipping", "{}", "b"),
                ],
                response_id="batch",
            )

        status, message, trace = run_agent("goal", ask, max_turns=6, max_calls=1)
        self.assertEqual(status, "limit")
        self.assertEqual(message, "Tool-call limit reached.")
        self.assertEqual(trace, [])

    def test_model_error(self):
        def ask(pending, previous_id):
            del pending, previous_id
            raise RuntimeError("network down")

        status, message, trace = run_agent("goal", ask)
        self.assertEqual(status, "model_error")
        self.assertEqual(message, "Model request failed.")
        self.assertEqual(trace, [])

    def test_incomplete_output(self):
        def ask(pending, previous_id):
            del pending, previous_id
            return FakeResponse(status="incomplete")

        status, message, trace = run_agent("goal", ask)
        self.assertEqual(status, "incomplete")
        self.assertEqual(message, "Model response incomplete.")
        self.assertEqual(trace, [])


if __name__ == "__main__":
    unittest.main()
