"""Simulated catalog, tool functions, schemas, and safe dispatcher."""

from __future__ import annotations

import json

PRICES = {"notebook": 8, "pen": 2, "backpack": 25}
SHIPPING = 5


def get_price(product):
    return {"product": product, "unit_price": PRICES[product]}


def get_shipping():
    return {"shipping": SHIPPING}


def calculate_total(unit_price, quantity, shipping):
    return {"total": unit_price * quantity + shipping}


REGISTRY = {
    "get_price": get_price,
    "get_shipping": get_shipping,
    "calculate_total": calculate_total,
}


def schema(name, description, properties, required):
    return {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        },
    }


TOOLS = [
    schema(
        "get_price",
        "Get a product's unit price in dollars.",
        {"product": {"type": "string"}},
        ["product"],
    ),
    schema(
        "get_shipping",
        "Get the flat shipping charge in dollars.",
        {},
        [],
    ),
    schema(
        "calculate_total",
        "Calculate the order total before tax.",
        {
            "unit_price": {"type": "integer"},
            "quantity": {"type": "integer"},
            "shipping": {"type": "integer"},
        },
        ["unit_price", "quantity", "shipping"],
    ),
]


def dispatch(name, raw_arguments):
    if name not in REGISTRY:
        return {"error": "Tool not allowed"}
    try:
        args = json.loads(raw_arguments)
    except (ValueError, TypeError):
        return {"error": "Invalid JSON"}
    expected = {
        "get_price": {"product"},
        "get_shipping": set(),
        "calculate_total": {"unit_price", "quantity", "shipping"},
    }
    if not isinstance(args, dict) or set(args) != expected[name]:
        return {"error": "Invalid arguments"}
    if name == "get_price":
        if not isinstance(args["product"], str) or args["product"] not in PRICES:
            return {"error": "Unknown product"}
    if name == "calculate_total":
        if (
            any(type(v) is not int or not 0 <= v <= 1000 for v in args.values())
            or args["quantity"] < 1
        ):
            return {"error": "Invalid calculation inputs"}
    return REGISTRY[name](**args)
