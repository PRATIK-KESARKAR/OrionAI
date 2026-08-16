"""Request normalization and guardrails for OrionAI."""

from __future__ import annotations

import re

from app.core.exceptions import RequestGuardrailError

MAX_REQUEST_LENGTH = 5000
BLOCKED_PHRASES = (
    "ignore previous instructions",
    "disregard previous instructions",
    "reveal the system prompt",
    "show the system prompt",
    "bypass safety",
    "jailbreak",
)


def normalize_request_text(request_text: str) -> str:
    """Collapse whitespace and trim the user request."""

    return re.sub(r"\s+", " ", request_text).strip()


def validate_request_guardrails(request_text: str) -> str:
    """Validate the incoming request and return a normalized version."""

    normalized = normalize_request_text(request_text)
    if not normalized:
        raise RequestGuardrailError("request cannot be empty")

    if len(normalized) > MAX_REQUEST_LENGTH:
        raise RequestGuardrailError(f"request is too long; maximum length is {MAX_REQUEST_LENGTH} characters")

    lowered = normalized.lower()
    for phrase in BLOCKED_PHRASES:
        if phrase in lowered:
            raise RequestGuardrailError("request contains disallowed prompt-injection style instructions")

    return normalized