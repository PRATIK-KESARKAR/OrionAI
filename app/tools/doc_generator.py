"""Microsoft Word document generation tool."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Pt

from app.core.exceptions import DocumentGenerationError
from app.config import settings
from app.llm.demo_outputs import build_demo_objectives, build_demo_problem_statement, build_demo_stakeholders, build_demo_success_metrics, _is_support_case
from app.models.schemas import AssumptionItem, ToolResult
from app.tools.base import Tool, ToolContext
from app.utils.helpers import ensure_directory, slugify


class DocumentGenerator(Tool):
    """Render a polished DOCX deliverable from the orchestration state."""

    name = "Document Tool"

    async def execute(self, context: ToolContext) -> ToolResult:
        document_title = context.document_title or self._derive_title(context.request)
        file_path = self._build_document(
            request=context.request,
            document_title=document_title,
            assumptions=context.assumptions,
            execution_state=context.execution_state,
            output_dir=context.output_dir or Path("output"),
            revision_notes=context.revision_notes,
        )
        return ToolResult(
            name=self.name,
            summary="DOCX generated successfully",
            data={
                "document_path": file_path,
                "title": document_title,
                "sections": [
                    "Executive Summary",
                    "Problem Statement",
                    "Objectives",
                    "Scope",
                    "Stakeholders",
                    "Timeline",
                    "Budget",
                    "Risk Assessment",
                    "Success Metrics",
                    "Conclusion",
                ],
                "summary": self._document_summary(context.request, context.assumptions, context.execution_state),
            },
        )

    def _derive_title(self, request: str) -> str:
        return request.strip().rstrip(".") or "Autonomous Business Document"

    def _build_document(
        self,
        *,
        request: str,
        document_title: str,
        assumptions: list[AssumptionItem],
        execution_state: dict[str, Any],
        output_dir: Path,
        revision_notes: list[str],
    ) -> str:
        try:
            ensure_directory(output_dir)
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            file_path = output_dir / f"orionai_{slugify(document_title)[:60]}_{timestamp}.docx"

            document = Document()
            self._set_normal_style(document)

            self._build_cover(document, document_title, request)
            self._build_executive_summary(document, request, assumptions, revision_notes)
            self._build_problem_statement(document, request)
            self._build_objectives(document, request, execution_state)
            self._build_scope(document, request, assumptions)
            self._build_stakeholders(document, request, assumptions, execution_state)
            self._build_timeline(document, execution_state)
            self._build_budget(document, execution_state)
            self._build_risks(document, execution_state)
            self._build_success_metrics(document, request)
            self._build_conclusion(document, request, revision_notes)
            self._add_footer(document)

            document.save(file_path)
            return str(file_path)
        except Exception as exc:  # pragma: no cover - defensive I/O guard
            raise DocumentGenerationError("Failed to generate the DOCX document") from exc

    def _set_normal_style(self, document: Document) -> None:
        normal_style = document.styles["Normal"]
        normal_style.font.name = "Aptos"
        normal_style.font.size = Pt(11)

    def _build_cover(self, document: Document, document_title: str, request: str) -> None:
        title = document.add_paragraph()
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        title_run = title.add_run("OrionAI")
        title_run.bold = True
        title_run.font.size = Pt(24)

        subtitle = document.add_paragraph()
        subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        subtitle_run = subtitle.add_run("Autonomous Business Document Agent")
        subtitle_run.italic = True
        subtitle_run.font.size = Pt(12)

        cover = document.add_paragraph()
        cover.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        cover_run = cover.add_run(document_title)
        cover_run.bold = True
        cover_run.font.size = Pt(18)

        request_para = document.add_paragraph()
        request_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        request_para.add_run(request).italic = True

        document.add_page_break()

    def _build_executive_summary(self, document: Document, request: str, assumptions: list[AssumptionItem], revision_notes: list[str]) -> None:
        document.add_heading("Executive Summary", level=1)
        summary = (
            f"This document addresses the request: {request}. OrionAI synthesized an execution plan, inferred missing business context, "
            f"and assembled a consultant-style deliverable with operational sections and supporting analysis."
        )
        if revision_notes:
            summary += " The document was refined after reflection feedback to improve completeness and professionalism."
        document.add_paragraph(summary)

        if assumptions:
            document.add_paragraph("Key assumptions were introduced to keep the proposal executable and business-ready.")

    def _build_problem_statement(self, document: Document, request: str) -> None:
        document.add_heading("Problem Statement", level=1)
        if settings.demo_mode and _is_support_case(request):
            document.add_paragraph(build_demo_problem_statement(request))
            return

        document.add_paragraph(
            "The business request requires a clear proposal that frames the problem, defines a practical implementation approach, "
            "and provides measurable delivery expectations."
        )

    def _build_objectives(self, document: Document, request: str, execution_state: dict[str, Any]) -> None:
        document.add_heading("Objectives", level=1)
        if settings.demo_mode:
            demo_objectives = build_demo_objectives(request)
            for objective in demo_objectives:
                document.add_paragraph(objective, style="List Bullet")
            return

        objectives = self._extract_section_text(execution_state, ["LLM", "Objectives", "Generate project objectives"])
        if objectives:
            for line in objectives.splitlines():
                cleaned = line.strip("-• ")
                if cleaned:
                    document.add_paragraph(cleaned, style="List Bullet")
        else:
            for objective in [
                "Clarify the business need and delivery scope.",
                "Define a practical implementation roadmap.",
                "Quantify timeline, budget, and delivery risks.",
            ]:
                document.add_paragraph(objective, style="List Bullet")

    def _build_scope(self, document: Document, request: str, assumptions: list[AssumptionItem]) -> None:
        document.add_heading("Scope", level=1)
        document.add_paragraph(
            "The scope covers discovery, planning, proposal drafting, timeline estimation, budget estimation, risk assessment, and document finalization."
        )
        if assumptions:
            for assumption in assumptions:
                document.add_paragraph(f"{assumption.key}: {assumption.value} - {assumption.rationale}", style="List Bullet")

    def _build_stakeholders(self, document: Document, request: str, assumptions: list[AssumptionItem], execution_state: dict[str, Any]) -> None:
        document.add_heading("Stakeholders", level=1)
        stakeholders = self._extract_stakeholders(assumptions, execution_state)
        if settings.demo_mode:
            demo_stakeholders = build_demo_stakeholders(request)
            if demo_stakeholders:
                stakeholders = demo_stakeholders
        if not stakeholders:
            stakeholders = [("Executive Sponsor", "Decision maker"), ("Business Owner", "Problem owner"), ("Operations Team", "Process users"), ("Delivery Lead", "Execution lead")]
        table = document.add_table(rows=1, cols=2)
        table.style = "Table Grid"
        header = table.rows[0].cells
        header[0].text = "Stakeholder"
        header[1].text = "Role"
        for item in stakeholders:
            row = table.add_row().cells
            row[0].text = item[0]
            row[1].text = item[1]

    def _build_timeline(self, document: Document, execution_state: dict[str, Any]) -> None:
        document.add_heading("Timeline", level=1)
        milestone_rows = self._extract_timeline(execution_state)
        table = document.add_table(rows=1, cols=2)
        table.style = "Table Grid"
        header = table.rows[0].cells
        header[0].text = "Phase"
        header[1].text = "Duration"
        for phase, duration in milestone_rows:
            row = table.add_row().cells
            row[0].text = phase
            row[1].text = duration

    def _build_budget(self, document: Document, execution_state: dict[str, Any]) -> None:
        document.add_heading("Budget", level=1)
        budget = execution_state.get("Budget Tool", {}).get("data", {})
        table = document.add_table(rows=1, cols=2)
        table.style = "Table Grid"
        table.rows[0].cells[0].text = "Line Item"
        table.rows[0].cells[1].text = "Amount"
        if budget:
            for key in ["labor", "software", "contingency", "total"]:
                if key in budget:
                    row = table.add_row().cells
                    row[0].text = key.title()
                    row[1].text = f"{budget[key]} {budget.get('currency', 'USD')}"
        else:
            for label, amount in [("Labor", 15000), ("Software", 2500), ("Contingency", 2000), ("Total", 19500)]:
                row = table.add_row().cells
                row[0].text = label
                row[1].text = f"{amount} USD"

    def _build_risks(self, document: Document, execution_state: dict[str, Any]) -> None:
        document.add_heading("Risk Assessment", level=1)
        risks = execution_state.get("Risk Tool", {}).get("data", {}).get("risks", [])
        if not risks:
            risks = [
                "Requirements ambiguity",
                "Stakeholder alignment delays",
                "Data quality issues",
                "Adoption resistance",
            ]
        for risk in risks:
            document.add_paragraph(risk, style="List Bullet")

    def _build_success_metrics(self, document: Document, request: str) -> None:
        document.add_heading("Success Metrics", level=1)
        if settings.demo_mode and _is_support_case(request):
            for metric in build_demo_success_metrics(request):
                document.add_paragraph(metric, style="List Bullet")
            return

        for metric in [
            "Delivery completed on time and within scope.",
            "Key business outcomes are measurable after launch.",
            "The proposal is ready for executive review and follow-up action.",
        ]:
            document.add_paragraph(metric, style="List Bullet")

    def _build_conclusion(self, document: Document, request: str, revision_notes: list[str]) -> None:
        document.add_heading("Conclusion", level=1)
        conclusion = (
            f"OrionAI generated a business-ready deliverable for the request: {request}. The output is structured for executive review, "
            "operational alignment, and follow-up iteration."
        )
        if revision_notes:
            conclusion += " Revision notes were applied to improve the final document quality."
        document.add_paragraph(conclusion)

    def _add_footer(self, document: Document) -> None:
        footer = document.sections[0].footer.paragraphs[0]
        footer.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        footer.add_run("Generated by OrionAI | Autonomous Business Document Agent")

    def _document_summary(self, request: str, assumptions: list[AssumptionItem], execution_state: dict[str, Any]) -> str:
        timeline = self._extract_timeline(execution_state)
        budget = execution_state.get("Budget Tool", {}).get("data", {})
        return (
            f"Request: {request}\n"
            f"Assumptions: {[item.model_dump() for item in assumptions]}\n"
            f"Timeline phases: {[phase for phase, _ in timeline]}\n"
            f"Budget total: {budget.get('total', 'n/a')} {budget.get('currency', 'USD')}"
        )

    def _extract_section_text(self, execution_state: dict[str, Any], preferred_keys: list[str]) -> str:
        for key in preferred_keys:
            result = execution_state.get(key)
            if isinstance(result, dict):
                data = result.get("data", {})
                content = data.get("content") or data.get("summary")
                if isinstance(content, str) and content.strip():
                    return content
        return ""

    def _extract_timeline(self, execution_state: dict[str, Any]) -> list[tuple[str, str]]:
        timeline_data = execution_state.get("Timeline Tool", {}).get("data", {}).get("milestones", [])
        rows: list[tuple[str, str]] = []
        for item in timeline_data:
            if isinstance(item, dict):
                rows.append((str(item.get("phase", "Phase")), str(item.get("duration", "TBD"))))
        return rows

    def _extract_stakeholders(self, assumptions: list[AssumptionItem], execution_state: dict[str, Any]) -> list[tuple[str, str]]:
        stakeholders: list[tuple[str, str]] = []
        for assumption in assumptions:
            if assumption.key.lower() in {"company", "department", "audience", "purpose"}:
                stakeholders.append((assumption.value, assumption.key))
        if not stakeholders:
            content = self._extract_section_text(execution_state, ["LLM"])
            if content:
                for line in content.splitlines():
                    text = line.strip("-• ")
                    if text:
                        stakeholders.append((text[:40], "Business Stakeholder"))
                        if len(stakeholders) >= 4:
                            break
        return stakeholders
