"""LLM synthesis tool for narrative sections."""

from __future__ import annotations

from app.config import settings
from app.llm.ollama_client import OllamaWrapper
from app.llm.demo_outputs import build_demo_content, build_demo_objectives, _is_support_case
from app.models.schemas import ToolResult
from app.tools.base import Tool, ToolContext


class LLMTool(Tool):
    """Use the wrapper to generate content-driven business sections."""

    name = "LLM"

    def __init__(self, client: OllamaWrapper | None = None) -> None:
        self._client = client or OllamaWrapper()

    async def execute(self, context: ToolContext) -> ToolResult:
        step_text = context.plan_step.task if context.plan_step else "Generate supporting content"
        if settings.demo_mode:
            if _is_support_case(context.request):
                objectives = build_demo_objectives(context.request)
                content = "\n".join(f"- {objective}" for objective in objectives)
            else:
                content = build_demo_content(context.request)
            return ToolResult(name=self.name, summary=f"Generated narrative for {step_text}", data={"section": step_text, "content": content})

        system_prompt = (
            "You are OrionAI Content Strategist. Produce concise, consultant-quality business document content. "
            "Return plain text with short headings and bullet-ready language."
        )
        user_prompt = (
            f"Request: {context.request}\n"
            f"Task: {step_text}\n"
            f"Assumptions: {[item.model_dump() for item in context.assumptions]}\n"
            f"Prior outputs: {list(context.execution_state.keys())}\n"
            "Write the requested section content now."
        )
        content = await self._client.generate(system_prompt, user_prompt, temperature=0.3)
        return ToolResult(name=self.name, summary=f"Generated narrative for {step_text}", data={"section": step_text, "content": content})
