"""Formatting and polishing tool."""

from __future__ import annotations

from app.models.schemas import ToolResult
from app.tools.base import Tool, ToolContext


class FormatterTool(Tool):
    """Normalize output into a professional business document style."""

    name = "Formatter Tool"

    async def execute(self, context: ToolContext) -> ToolResult:
        return ToolResult(
            name=self.name,
            summary="Formatting guidance prepared",
            data={
                "style": "consultant-quality business document",
                "sections": ["cover", "executive_summary", "objectives", "scope", "stakeholders", "timeline", "budget", "risk", "conclusion"],
            },
        )
