"""Prompt builders for Ollama interactions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PromptBundle:
    """System prompt, user prompt, and sampling settings for a single LLM call."""

    system_prompt: str
    user_prompt: str
    temperature: float = 0.2


def build_planner_prompt(request_text: str) -> PromptBundle:
    """Prompt Ollama to return a JSON execution plan."""

    system_prompt = (
        "You are OrionAI Planner. Create an autonomous execution plan for a business document task. "
        "Return strict JSON only. The response must be a JSON array of objects. Each object must include step, task, and tool. "
        "Choose tool from: None, LLM, Timeline Tool, Budget Tool, Risk Tool, Formatter Tool, Document Tool. "
        "Do not add markdown, code fences, or commentary."
    )
    user_prompt = (
        "Create a realistic multi-step plan for the request below. "
        "Make reasonable assumptions about the workflow and keep the steps in execution order.\n\n"
        f"Request: {request_text}\n\n"
        "Example shape:\n"
        "[\n"
        "  {\"step\": 1, \"task\": \"Understand user request\", \"tool\": \"None\"},\n"
        "  {\"step\": 2, \"task\": \"Generate project objectives\", \"tool\": \"LLM\"},\n"
        "  {\"step\": 3, \"task\": \"Generate timeline\", \"tool\": \"Timeline Tool\"},\n"
        "  {\"step\": 4, \"task\": \"Generate budget\", \"tool\": \"Budget Tool\"},\n"
        "  {\"step\": 5, \"task\": \"Generate DOCX\", \"tool\": \"Document Tool\"}\n"
        "]"
    )
    return PromptBundle(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.2)


def build_assumption_prompt(request_text: str) -> PromptBundle:
    """Prompt Ollama to infer missing business assumptions."""

    system_prompt = (
        "You are OrionAI Assumption Agent. Infer the most reasonable assumptions for a missing or underspecified business request. "
        "Return strict JSON only with keys missing and assumptions. Missing must be an array of strings naming the missing information. "
        "Assumptions must be an array of objects with key, value, and rationale. Do not add markdown."
    )
    user_prompt = (
        "Infer practical assumptions for the request below. Keep the output concise and business-ready.\n\n"
        f"Request: {request_text}\n\n"
        "Example shape:\n"
        "{\n"
        "  \"missing\": [\"Company Name\", \"Department\"],\n"
        "  \"assumptions\": [\n"
        "    {\"key\": \"Company\", \"value\": \"Acme Technologies\", \"rationale\": \"Neutral enterprise placeholder\"},\n"
        "    {\"key\": \"Department\", \"value\": \"Human Resources\", \"rationale\": \"Common SOP owner for onboarding workflows\"}\n"
        "  ]\n"
        "}"
    )
    return PromptBundle(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.2)


def build_reflection_prompt(request_text: str, document_snapshot: str, assumptions_snapshot: str, execution_snapshot: str, improved: bool = False) -> PromptBundle:
    """Prompt Ollama to score the generated document and suggest improvements."""

    system_prompt = (
        "You are OrionAI Reflection Agent. Review the generated business document for completeness, formatting, missing sections, assumptions, and professionalism. "
        "Return strict JSON only with keys score, missing, strengths, improvements, and should_rewrite. Score must be an integer from 0 to 100. "
        "If the document needs another pass, set should_rewrite to true."
    )
    user_prompt = (
        "Review the generated business proposal using the evidence below.\n\n"
        f"Request: {request_text}\n\n"
        f"Assumptions:\n{assumptions_snapshot}\n\n"
        f"Execution snapshot:\n{execution_snapshot}\n\n"
        f"Document snapshot:\n{document_snapshot}\n\n"
        f"Already improved once: {improved}\n\n"
        "Example shape:\n"
        "{\n"
        "  \"score\": 94,\n"
        "  \"missing\": [],\n"
        "  \"strengths\": [\"Professional formatting\", \"Complete timeline\"],\n"
        "  \"improvements\": [\"Expand risk analysis\"],\n"
        "  \"should_rewrite\": false\n"
        "}"
    )
    return PromptBundle(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.1)
