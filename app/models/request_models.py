"""API request models."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from app.utils.guardrails import normalize_request_text


class AgentRequest(BaseModel):
    """Incoming request payload for the autonomous agent endpoint."""

    request: str = Field(min_length=1, description="Natural language business request")

    @field_validator("request")
    @classmethod
    def normalize_request(cls, value: str) -> str:
        """Normalize user input early so downstream logic sees a clean string."""

        return normalize_request_text(value)
