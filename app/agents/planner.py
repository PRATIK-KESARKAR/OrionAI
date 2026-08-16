"""Planner agent that asks Ollama to produce an execution plan."""

from __future__ import annotations

import json

from app.config import settings
from app.core.exceptions import AgentExecutionError
from app.llm import OllamaError, OllamaWrapper
from app.llm.demo_outputs import build_demo_plan
from app.llm.prompts import build_planner_prompt
from app.models.schemas import PlanStep
from app.utils.helpers import extract_json_payload


class PlannerAgent:
    """Generate a structured task plan from a business request."""

    def __init__(self, client: OllamaWrapper | None = None) -> None:
        self._client = client or OllamaWrapper()

    async def create_plan(self, request_text: str) -> list[PlanStep]:
        """Ask the model for a task list and normalize the response."""

        if settings.demo_mode:
            return [PlanStep.model_validate(item) for item in build_demo_plan(request_text)]

        prompt = build_planner_prompt(request_text)

        try:
            response_text = await self._client.generate(prompt.system_prompt, prompt.user_prompt, prompt.temperature)
            payload = extract_json_payload(response_text)
        except (OllamaError, ValueError, json.JSONDecodeError) as exc:
            raise AgentExecutionError("Planner failed to generate a valid execution plan") from exc

        if not isinstance(payload, list):
            raise AgentExecutionError("Planner response must be a JSON array")

        plan: list[PlanStep] = []
        for index, item in enumerate(payload, start=1):
            if not isinstance(item, dict):
                raise AgentExecutionError("Planner items must be JSON objects")
            plan.append(
                PlanStep(
                    step=int(item.get("step", index)),
                    task=str(item.get("task", "Untitled task")),
                    tool=str(item.get("tool", "None")),
                )
            )

        return sorted(plan, key=lambda step: step.step)
