"""Budget generation tool."""

from __future__ import annotations

from app.config import settings
from app.llm.demo_outputs import build_demo_budget
from app.models.schemas import ToolResult
from app.tools.base import Tool, ToolContext


class BudgetTool(Tool):
    """Produce a pragmatic budget estimate."""

    name = "Budget Tool"

    async def execute(self, context: ToolContext) -> ToolResult:
        estimate = build_demo_budget(context.request) if settings.demo_mode else {
            "labor": 15000,
            "software": 2500,
            "contingency": 2000,
            "total": 19500,
            "currency": "USD",
        }
        return ToolResult(name=self.name, summary="Budget estimated", data=estimate)
