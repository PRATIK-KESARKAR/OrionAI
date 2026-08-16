"""Async wrapper around Ollama's generate endpoint.

Every agent talks to this wrapper instead of calling Ollama directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

import httpx

from app.config import settings
from app.llm.exceptions import (
    OllamaConnectionError,
    OllamaRequestError,
    OllamaResponseError,
    OllamaTimeoutError,
)
from app.utils.logger import get_logger


@dataclass(slots=True)
class OllamaWrapper:
    """Minimal async Ollama wrapper with retry, latency logging, and typed errors."""

    host: str = settings.ollama_base_url
    model: str = settings.ollama_model
    timeout_seconds: int = settings.timeout_seconds
    max_retries: int = settings.max_retries

    async def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        """Generate plain text from a system prompt and a user prompt."""

        logger = get_logger(__name__)
        payload = {
            "model": self.model,
            "system": system_prompt,
            "prompt": user_prompt,
            "stream": False,
            "temperature": temperature,
        }
        last_error: Exception | None = None
        started_at = perf_counter()

        for attempt in range(1, self.max_retries + 2):
            try:
                async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                    response = await client.post(settings.ollama_generate_url, json=payload)
                    response.raise_for_status()
                    data = response.json()
                    text = str(data.get("response", "")).strip()
                    if not text:
                        raise OllamaResponseError("Ollama response did not include text")
                    elapsed_seconds = perf_counter() - started_at
                    logger.info("Ollama generate completed in %.2fs using %s", elapsed_seconds, self.model)
                    return text
            except httpx.ConnectError as exc:
                last_error = OllamaConnectionError("Unable to connect to Ollama")
                logger.warning("Ollama connection failed on attempt %s: %s", attempt, exc)
            except httpx.TimeoutException as exc:
                last_error = OllamaTimeoutError("Ollama request timed out")
                logger.warning("Ollama request timed out on attempt %s: %s", attempt, exc)
            except httpx.HTTPStatusError as exc:
                response_text = exc.response.text.strip()
                message = f"Ollama returned HTTP {exc.response.status_code}"
                if response_text:
                    message = f"{message}: {response_text}"
                last_error = OllamaRequestError(message)
                logger.warning("Ollama request failed on attempt %s: %s", attempt, message)
            except ValueError as exc:
                last_error = OllamaResponseError("Ollama returned invalid JSON")
                logger.warning("Ollama response parsing failed on attempt %s: %s", attempt, exc)
            except OllamaResponseError as exc:
                last_error = exc
                logger.warning("Ollama response was unusable on attempt %s: %s", attempt, exc)

            if attempt <= self.max_retries:
                logger.info("Retrying Ollama request once")

        elapsed_seconds = perf_counter() - started_at
        logger.error("Ollama generate failed after %.2fs", elapsed_seconds)
        if isinstance(last_error, OllamaRequestError):
            raise last_error
        raise OllamaRequestError("Ollama request failed after retry") from last_error


OllamaClient = OllamaWrapper
