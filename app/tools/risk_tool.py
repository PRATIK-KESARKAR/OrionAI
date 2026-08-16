"""Risk analysis tool."""

from __future__ import annotations

from app.config import settings
from app.llm.demo_outputs import build_demo_risks
from app.models.schemas import ToolResult
from app.tools.base import Tool, ToolContext


class RiskTool(Tool):
    """Identify common delivery and business risks."""

    name = "Risk Tool"

    async def execute(self, context: ToolContext) -> ToolResult:
        risks = build_demo_risks(context.request) if settings.demo_mode else [
            "Requirements ambiguity",
            "Stakeholder alignment delays",
            "Data quality issues",
            "Adoption resistance",
        ]
        return ToolResult(name=self.name, summary="Risk register prepared", data={"risks": risks})
