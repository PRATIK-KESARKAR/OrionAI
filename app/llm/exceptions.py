"""LLM wrapper exceptions."""

from __future__ import annotations

from app.core.exceptions import OrionAIError


class OllamaError(OrionAIError):
    """Base class for Ollama-related failures."""


class OllamaConnectionError(OllamaError):
    """Raised when the Ollama endpoint cannot be reached."""


class OllamaTimeoutError(OllamaError):
    """Raised when the Ollama request times out."""


class OllamaResponseError(OllamaError):
    """Raised when Ollama returns an unusable payload."""


class OllamaRequestError(OllamaError):
    """Raised when a request fails even after retrying."""
