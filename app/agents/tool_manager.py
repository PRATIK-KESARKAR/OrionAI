"""Tool registry and execution dispatcher."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.models.schemas import ToolResult
from app.tools import BudgetTool, DocumentGenerator, FormatterTool, LLMTool, RiskTool, TimelineTool, Tool, ToolContext


@dataclass(slots=True)
class ToolManager:
    """Map planner tool selections to concrete tool implementations."""

    _registry: dict[str, Tool] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._registry = {
            "none": _NoOpTool(),
            "llm": LLMTool(),
            "timeline tool": TimelineTool(),
            "budget tool": BudgetTool(),
            "risk tool": RiskTool(),
            "formatter tool": FormatterTool(),
            "document tool": DocumentGenerator(),
        }

    def normalize_tool_name(self, tool_name: str) -> str:
        """Normalize planner output into a registry key."""

        normalized = tool_name.strip().lower()
        aliases = {
            "none": "none",
            "no tool": "none",
            "null": "none",
            "llm": "llm",
            "llm tool": "llm",
            "timeline": "timeline tool",
            "timeline tool": "timeline tool",
            "budget": "budget tool",
            "budget tool": "budget tool",
            "risk": "risk tool",
            "risk tool": "risk tool",
            "formatter": "formatter tool",
            "formatter tool": "formatter tool",
            "format": "formatter tool",
            "document": "document tool",
            "document tool": "document tool",
        }
        return aliases.get(normalized, normalized)

    def resolve(self, tool_name: str) -> Tool:
        """Return a tool instance for the planner selection."""

        registry_key = self.normalize_tool_name(tool_name)
        tool = self._registry.get(registry_key)
        if tool is None:
            return _NoOpTool()
        return tool

    async def execute(self, tool_name: str, context: ToolContext) -> ToolResult:
        """Execute a named tool and normalize the result."""

        return await self.resolve(tool_name).execute(context)


class _NoOpTool(Tool):
    name = "None"

    async def execute(self, context: ToolContext) -> ToolResult:
        return ToolResult(name=self.name, summary="Planning step acknowledged", data={"task": context.plan_step.task if context.plan_step else ""})
