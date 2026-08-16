"""Reusable helper functions."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def ensure_directory(path: Path) -> None:
    """Create a directory tree if it does not already exist."""

    path.mkdir(parents=True, exist_ok=True)


def slugify(value: str) -> str:
    """Convert arbitrary text into a filesystem-safe slug."""

    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return normalized or "document"


def extract_json_payload(text: str) -> Any:
    """Extract the first JSON object or array from a model response."""

    object_start = text.find("{")
    object_end = text.rfind("}")
    array_start = text.find("[")
    array_end = text.rfind("]")

    if array_start != -1 and array_end != -1 and array_end > array_start and (object_start == -1 or array_start < object_start):
        return json.loads(text[array_start : array_end + 1])

    if object_start == -1 or object_end == -1 or object_end <= object_start:
        raise ValueError("model response did not contain JSON")
    return json.loads(text[object_start : object_end + 1])


def extract_json_object(text: str) -> dict[str, Any]:
    """Backward-compatible helper that expects a JSON object payload."""

    payload = extract_json_payload(text)
    if not isinstance(payload, dict):
        raise ValueError("model response did not contain a JSON object")
    return payload
