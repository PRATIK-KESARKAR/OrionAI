"""Application configuration loading and directory management."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime configuration derived from environment variables."""

    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    demo_mode: bool = os.getenv("ORIONAI_DEMO_MODE", "false").strip().lower() in {"1", "true", "yes", "on"}
    output_dir: Path = Path(os.getenv("ORIONAI_OUTPUT_DIR", "output"))
    log_dir: Path = Path(os.getenv("ORIONAI_LOG_DIR", "logs"))
    max_retries: int = int(os.getenv("ORIONAI_MAX_RETRIES", "1"))
    timeout_seconds: int = int(os.getenv("ORIONAI_TIMEOUT_SECONDS", "120"))
    ollama_generate_path: str = "/api/generate"

    @property
    def ollama_generate_url(self) -> str:
        """Return the fully qualified Ollama generation endpoint."""

        return f"{self.ollama_base_url.rstrip('/')}{self.ollama_generate_path}"

    def ensure_directories(self) -> None:
        """Create required runtime directories if they do not exist."""

        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
