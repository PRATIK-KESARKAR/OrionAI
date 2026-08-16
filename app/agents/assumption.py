"""Assumption agent that infers missing business context."""

from __future__ import annotations

import json

from app.config import settings
from app.core.exceptions import AgentExecutionError
from app.llm import OllamaError, OllamaWrapper
from app.llm.demo_outputs import build_demo_assumptions
from app.llm.prompts import build_assumption_prompt
from app.models.schemas import AssumptionItem, AssumptionReport
from app.utils.helpers import extract_json_payload


class AssumptionAgent:
    """Infer sensible assumptions when the request is underspecified."""

    def __init__(self, client: OllamaWrapper | None = None) -> None:
        self._client = client or OllamaWrapper()

    async def infer(self, request_text: str) -> AssumptionReport:
        """Return missing information and explicit assumptions."""

        if settings.demo_mode:
            return build_demo_assumptions(request_text)

        prompt = build_assumption_prompt(request_text)

        try:
            response_text = await self._client.generate(prompt.system_prompt, prompt.user_prompt, prompt.temperature)
            payload = extract_json_payload(response_text)
        except (OllamaError, ValueError, json.JSONDecodeError) as exc:
            raise AgentExecutionError("Assumption agent failed to infer business context") from exc

        if not isinstance(payload, dict):
            raise AgentExecutionError("Assumption response must be a JSON object")

        missing = [str(item) for item in payload.get("missing", []) if str(item).strip()]
        assumptions_payload = payload.get("assumptions", [])
        assumptions: list[AssumptionItem] = []
        for item in assumptions_payload:
            if isinstance(item, dict):
                assumptions.append(
                    AssumptionItem(
                        key=str(item.get("key", "Assumption")),
                        value=str(item.get("value", "TBD")),
                        rationale=str(item.get("rationale", "")),
                    )
                )
            else:
                assumptions.append(AssumptionItem(key="Assumption", value=str(item), rationale="Model supplied fallback assumption"))

        return AssumptionReport(missing=missing, assumptions=assumptions)
