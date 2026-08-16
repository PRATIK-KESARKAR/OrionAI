"""Tests for planner parsing."""

from __future__ import annotations

import asyncio

from app.agents.planner import PlannerAgent


class _StubClient:
    async def generate(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        return (
            "["
            '{"step": 1, "task": "Understand user request", "tool": "None"},'
            '{"step": 2, "task": "Generate project objectives", "tool": "LLM"},'
            '{"step": 3, "task": "Generate timeline", "tool": "Timeline Tool"},'
            '{"step": 4, "task": "Generate budget", "tool": "Budget Tool"},'
            '{"step": 5, "task": "Generate DOCX", "tool": "Document Tool"}'
            "]"
        )


def test_planner_parses_llm_plan() -> None:
    agent = PlannerAgent(client=_StubClient())
    plan = asyncio.run(agent.create_plan("Create a project proposal for an Inventory Management System."))

    assert [step.step for step in plan] == [1, 2, 3, 4, 5]
    assert plan[1].tool == "LLM"
    assert plan[-1].tool == "Document Tool"
