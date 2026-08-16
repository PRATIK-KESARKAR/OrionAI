"""Timeline generation tool."""

from __future__ import annotations

from app.config import settings
from app.llm.demo_outputs import build_demo_timeline
from app.models.schemas import ToolResult
from app.tools.base import Tool, ToolContext


class TimelineTool(Tool):
    """Create a lightweight implementation timeline from the request."""

    name = "Timeline Tool"

    async def execute(self, context: ToolContext) -> ToolResult:
        milestones = build_demo_timeline(context.request) if settings.demo_mode else [
            {"phase": "Discovery", "duration": "Week 1"},
            {"phase": "Design", "duration": "Week 2"},
            {"phase": "Build", "duration": "Weeks 3-5"},
            {"phase": "Validate", "duration": "Week 6"},
            {"phase": "Launch", "duration": "Week 7"},
        ]
        return ToolResult(name=self.name, summary="Timeline generated", data={"milestones": milestones, "request": context.request})
