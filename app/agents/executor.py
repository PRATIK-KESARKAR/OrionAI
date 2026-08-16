"""Sequential executor for planning, tools, reflection, and document generation."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from app.agents.assumption import AssumptionAgent
from app.agents.planner import PlannerAgent
from app.agents.reflection import ReflectionAgent
from app.agents.tool_manager import ToolManager
from app.config import settings
from app.core.exceptions import AgentExecutionError
from app.models.response_models import AgentResponse
from app.models.schemas import AssumptionItem, AssumptionReport, ExecutionTraceEntry, PlanStep, ReflectionReport
from app.tools.base import ToolContext
from app.utils.logger import get_logger


@dataclass(slots=True)
class ExecutionContext:
    """Mutable execution state for a single agent run."""

    request_text: str
    plan: list[PlanStep] = field(default_factory=list)
    assumptions: list[AssumptionItem] = field(default_factory=list)
    execution_trace: list[ExecutionTraceEntry] = field(default_factory=list)
    tool_results: dict[str, Any] = field(default_factory=dict)
    document_path: str = ""
    reflection: ReflectionReport | None = None
    assumptions_report: AssumptionReport | None = None


class AutonomousExecutor:
    """Coordinate the full autonomous document generation workflow."""

    def __init__(self) -> None:
        self._logger = get_logger(__name__)
        self._planner = PlannerAgent()
        self._assumptions = AssumptionAgent()
        self._tools = ToolManager()
        self._reflection = ReflectionAgent()

    async def run(self, request_text: str) -> AgentResponse:
        """Execute the workflow end-to-end and return an API response."""

        if not request_text.strip():
            raise AgentExecutionError("request cannot be empty")

        started_at = perf_counter()
        context = ExecutionContext(request_text=request_text)
        self._logger.info("Starting OrionAI execution")

        context.plan = await self._planner.create_plan(request_text)
        context.assumptions_report = await self._assumptions.infer(request_text)
        context.assumptions = context.assumptions_report.assumptions

        if not any(step.tool.strip().lower() == "document tool" for step in context.plan):
            context.plan.append(PlanStep(step=len(context.plan) + 1, task="Generate DOCX", tool="Document Tool"))

        for step in context.plan:
            tool_context = ToolContext(
                request=request_text,
                plan_step=step,
                assumptions=context.assumptions,
                execution_state=context.tool_results,
                output_dir=settings.output_dir,
                reflection=context.reflection,
            )
            result = await self._tools.execute(step.tool, tool_context)
            result_payload = result.model_dump()
            context.tool_results[step.task] = result_payload
            context.tool_results[step.tool] = result_payload
            if result.name == "Document Tool":
                context.document_path = str(result.data.get("document_path", ""))

            context.execution_trace.append(
                ExecutionTraceEntry(
                    step=step.step,
                    task=step.task,
                    tool=step.tool,
                    status="completed",
                    detail=result.summary,
                )
            )

        document_snapshot = self._build_document_snapshot(context)
        assumptions_snapshot = self._build_assumptions_snapshot(context)
        execution_snapshot = self._build_execution_snapshot(context)
        context.reflection = await self._reflection.review(request_text, document_snapshot, assumptions_snapshot, execution_snapshot)

        if context.reflection.score < 90 and context.reflection.should_rewrite:
            rewrite_notes = [*context.reflection.improvements, *context.reflection.missing]
            rewrite_context = ToolContext(
                request=request_text,
                plan_step=context.plan[-1],
                assumptions=context.assumptions,
                execution_state=context.tool_results,
                output_dir=settings.output_dir,
                reflection=context.reflection,
                revision_notes=rewrite_notes,
            )
            rewritten_result = await self._tools.execute("Document Tool", rewrite_context)
            rewritten_payload = rewritten_result.model_dump()
            context.tool_results["Generate DOCX"] = rewritten_payload
            context.tool_results["Document Tool"] = rewritten_payload
            context.document_path = str(rewritten_result.data.get("document_path", context.document_path))
            document_snapshot = self._build_document_snapshot(context)
            context.reflection = await self._reflection.review(request_text, document_snapshot, assumptions_snapshot, execution_snapshot, improved=True)

        elapsed_seconds = perf_counter() - started_at
        self._logger.info("OrionAI execution completed in %.2fs", elapsed_seconds)

        return AgentResponse(
            status="success",
            request=request_text,
            execution_plan=[step.model_dump() for step in context.plan],
            assumptions=[item.model_dump() for item in context.assumptions],
            tools_used=[trace.tool for trace in context.execution_trace],
            execution_trace=[trace.model_dump() for trace in context.execution_trace],
            reflection_score=context.reflection.score if context.reflection else 0,
            reflection_report=context.reflection.model_dump() if context.reflection else ReflectionReport(score=0).model_dump(),
            document_path=context.document_path,
            execution_time=f"{elapsed_seconds:.2f}s",
        )

    def _build_assumptions_snapshot(self, context: ExecutionContext) -> str:
        return "\n".join(f"{item.key}: {item.value} ({item.rationale})" for item in context.assumptions) or "No assumptions generated."

    def _build_execution_snapshot(self, context: ExecutionContext) -> str:
        return "\n".join(f"{trace.step}. {trace.task} -> {trace.tool}: {trace.detail}" for trace in context.execution_trace)

    def _build_document_snapshot(self, context: ExecutionContext) -> str:
        document_result = context.tool_results.get("Generate DOCX", {})
        if isinstance(document_result, dict):
            data = document_result.get("data", {})
            if isinstance(data, dict):
                return str(data.get("summary", "Document generated."))
        return "Document generated."
