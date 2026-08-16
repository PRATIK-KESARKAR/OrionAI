"""Shared domain schemas for planning, assumptions, tools, and reflection."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class PlanStep(BaseModel):
    """Planner output normalized for execution."""

    step: int = Field(ge=1)
    task: str
    tool: str


class AssumptionItem(BaseModel):
    """Single assumption used to fill missing business context."""

    key: str
    value: str
    rationale: str = ""


class AssumptionReport(BaseModel):
    """Missing inputs and generated assumptions."""

    missing: list[str] = Field(default_factory=list)
    assumptions: list[AssumptionItem] = Field(default_factory=list)


class ToolResult(BaseModel):
    """Normalized internal tool result."""

    name: str
    summary: str
    data: dict[str, Any] = Field(default_factory=dict)


class ReflectionReport(BaseModel):
    """Structured reflection output from the model."""

    score: int = Field(ge=0, le=100)
    missing: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    should_rewrite: bool = False


class ExecutionTraceEntry(BaseModel):
    """A single step execution record."""

    step: int
    task: str
    tool: str
    status: str
    detail: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
