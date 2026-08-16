"""Generic tool interface for OrionAI."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.models.schemas import AssumptionItem, PlanStep, ReflectionReport, ToolResult


@dataclass(slots=True)
class ToolContext:
    """Inputs shared by all tools."""

    request: str
    plan_step: PlanStep | None
    assumptions: list[AssumptionItem]
    execution_state: dict[str, Any] = field(default_factory=dict)
    output_dir: Path | None = None
    document_title: str | None = None
    reflection: ReflectionReport | None = None
    revision_notes: list[str] = field(default_factory=list)


class Tool(ABC):
    """Base class for all OrionAI tools."""

    name: str

    @abstractmethod
    async def execute(self, context: ToolContext) -> ToolResult:
        """Execute the tool and return normalized output."""
