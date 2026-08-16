"""Shared exception hierarchy for OrionAI."""

from __future__ import annotations


class OrionAIError(Exception):
    """Base class for all OrionAI domain errors."""


class AgentExecutionError(OrionAIError):
    """Raised when a workflow step cannot be completed."""


class RequestGuardrailError(OrionAIError):
    """Raised when the incoming request violates safety or quality guardrails."""


class DocumentGenerationError(AgentExecutionError):
    """Raised when the DOCX writer cannot produce an output file."""
