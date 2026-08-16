"""API response models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """Final API payload returned by the autonomous agent."""

    status: str = "success"
    request: str
    execution_plan: list[dict[str, Any]] = Field(default_factory=list)
    assumptions: list[dict[str, Any]] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    execution_trace: list[dict[str, Any]] = Field(default_factory=list)
    reflection_score: int = 0
    reflection_report: dict[str, Any] = Field(default_factory=dict)
    document_path: str = ""
    execution_time: str = "0.00s"
