"""Reflection agent that evaluates the generated document."""

from __future__ import annotations

import json

from app.config import settings
from app.core.exceptions import AgentExecutionError
from app.llm import OllamaError, OllamaWrapper
from app.llm.demo_outputs import build_demo_reflection
from app.llm.prompts import build_reflection_prompt
from app.models.schemas import ReflectionReport
from app.utils.helpers import extract_json_payload


class ReflectionAgent:
    """Score and critique the generated output, then signal improvement needs."""

    def __init__(self, client: OllamaWrapper | None = None) -> None:
        self._client = client or OllamaWrapper()

    async def review(self, request_text: str, document_snapshot: str, assumptions_snapshot: str, execution_snapshot: str, improved: bool = False) -> ReflectionReport:
        """Return a structured reflection report."""

        if settings.demo_mode:
            return build_demo_reflection()

        prompt = build_reflection_prompt(request_text, document_snapshot, assumptions_snapshot, execution_snapshot, improved=improved)

        try:
            response_text = await self._client.generate(prompt.system_prompt, prompt.user_prompt, prompt.temperature)
            payload = extract_json_payload(response_text)
        except (OllamaError, ValueError, json.JSONDecodeError) as exc:
            raise AgentExecutionError("Reflection agent failed to review the document") from exc

        if not isinstance(payload, dict):
            raise AgentExecutionError("Reflection response must be a JSON object")

        return ReflectionReport(
            score=int(payload.get("score", 0)),
            missing=[str(item) for item in payload.get("missing", [])],
            strengths=[str(item) for item in payload.get("strengths", [])],
            improvements=[str(item) for item in payload.get("improvements", [])],
            should_rewrite=bool(payload.get("should_rewrite", False)),
        )
