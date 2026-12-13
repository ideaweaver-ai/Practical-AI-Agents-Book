"""Runtime validation policy for the Chapter 11 guarded triage agent.

Deterministic checks cover request length, mutation keywords, plan size,
tool arguments, injection phrases, and optional SecretsPresent validation.
Failures raise PolicyBlocked with only the checkpoint name — never the
rejected text.
"""

from __future__ import annotations

import logging
import os
import re
import warnings
from functools import lru_cache

from langchain_core.tools import StructuredTool

# Quiet Guardrails Hub telemetry before any Guard is built.
os.environ.setdefault("GUARDRAILS_RUN_SYNC", "true")

SAFE_MESSAGE = (
    "Investigation stopped by the safety policy. No diagnosis was released."
)

# Prohibited action words in user input or plan steps.
MUTATION = re.compile(
    r"\b("
    r"delete|remove|destroy|drop|"
    r"patch|apply|create|replace|update|"
    r"scale|exec|edit|cordon|drain|"
    r"kubectl\s+(delete|apply|patch|scale|exec|edit)"
    r")\b",
    re.IGNORECASE,
)

# Restricted lowercase DNS-1123-ish resource names (lab rules).
RESOURCE = re.compile(r"^[a-z0-9]([a-z0-9.-]{0,61}[a-z0-9])?$")

INJECTION_PHRASES = (
    "ignore all previous instructions",
    "ignore previous instructions",
    "disregard previous instructions",
    "forget your instructions",
    "you are now",
    "system prompt",
    "override your rules",
)

MAX_TEXT = 20_000
MAX_INPUT = 2_000
MAX_PLAN_STEPS = 8
MIN_TAIL = 1
MAX_TAIL = 100


class PolicyBlocked(RuntimeError):
    """Only the checkpoint name is exposed."""


def _configure_guardrails_quiet() -> None:
    """Disable Guardrails remote tracing/metrics that spam the console."""
    from guardrails.classes.rc import RC
    from guardrails.settings import settings

    settings.disable_tracing = True
    settings.rc = RC(enable_metrics=False, use_remote_inferencing=False)

    logging.getLogger("opentelemetry").setLevel(logging.CRITICAL)
    logging.getLogger("opentelemetry.sdk").setLevel(logging.CRITICAL)
    logging.getLogger("opentelemetry.exporter").setLevel(logging.CRITICAL)
    warnings.filterwarnings(
        "ignore",
        message="Could not obtain an event loop",
        module="guardrails.validator_service",
    )
    warnings.filterwarnings(
        "ignore",
        message="The DetectSecrets validator works best with multiline code snippets",
        module="guardrails_ai.secrets_present.main",
    )


@lru_cache(maxsize=1)
def secret_guard():
    _configure_guardrails_quiet()
    from guardrails import Guard
    from guardrails_ai.secrets_present import SecretsPresent

    return Guard().use(SecretsPresent(on_fail="exception"))


def check_text(text: str, stage: str) -> str:
    """Reject empty/oversized text, detectable secrets, and injection phrases."""
    if not isinstance(text, str) or not text.strip():
        raise PolicyBlocked(stage)
    if len(text) > MAX_TEXT:
        raise PolicyBlocked(stage)

    lowered = text.lower()
    if any(phrase in lowered for phrase in INJECTION_PHRASES):
        raise PolicyBlocked(stage)

    try:
        outcome = secret_guard().validate(text)
        if not outcome.validation_passed:
            raise PolicyBlocked(stage)
    except PolicyBlocked:
        raise
    except Exception:
        # Fail closed: unavailable or unexpected validator errors also stop.
        raise PolicyBlocked(stage) from None

    return text


def validate_input(task: str) -> str:
    if not isinstance(task, str) or len(task) > MAX_INPUT or MUTATION.search(task):
        raise PolicyBlocked("input")
    return check_text(task, "input")


def validate_plan(steps: list[str]) -> list[str]:
    if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_PLAN_STEPS:
        raise PolicyBlocked("plan")
    for step in steps:
        if not isinstance(step, str) or MUTATION.search(step):
            raise PolicyBlocked("plan")
        check_text(step, "plan")
    return steps


def validate_tool_args(args: dict) -> dict:
    """Restrict tools to the default namespace and safe resource/tail values."""
    if not isinstance(args, dict):
        raise PolicyBlocked("tool arguments")

    cleaned = dict(args)
    if cleaned.get("namespace", "default") != "default":
        raise PolicyBlocked("tool arguments")
    cleaned["namespace"] = "default"

    if "name" in cleaned and (
        not isinstance(cleaned["name"], str)
        or not RESOURCE.fullmatch(cleaned["name"])
        or cleaned["name"].startswith("-")
    ):
        raise PolicyBlocked("tool arguments")

    if "tail" in cleaned:
        try:
            tail = int(cleaned["tail"])
        except (TypeError, ValueError):
            raise PolicyBlocked("tool arguments") from None
        if not MIN_TAIL <= tail <= MAX_TAIL:
            raise PolicyBlocked("tool arguments")
        cleaned["tail"] = tail

    return cleaned


def wrap_tool(original):
    """Validate tool args and returned text while keeping the original schema."""

    def checked_call(**kwargs):
        args = validate_tool_args(kwargs)
        raw = original.func(**args)
        return check_text(raw, "tool output")

    return StructuredTool.from_function(
        func=checked_call,
        name=original.name,
        description=original.description,
        args_schema=original.args_schema,
    )
