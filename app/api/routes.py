"""HTTP routes exposed by OrionAI."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.agents.executor import AutonomousExecutor
from app.core.exceptions import AgentExecutionError, OrionAIError, RequestGuardrailError
from app.llm.exceptions import OllamaError
from app.models.request_models import AgentRequest
from app.models.response_models import AgentResponse
from app.utils.guardrails import validate_request_guardrails

router = APIRouter()


@router.post("/agent", response_model=AgentResponse)
async def run_agent(payload: AgentRequest) -> AgentResponse:
    """Execute the autonomous document workflow for a user request."""

    try:
        request_text = validate_request_guardrails(payload.request)
        executor = AutonomousExecutor()
        return await executor.run(request_text)
    except RequestGuardrailError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except AgentExecutionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except OrionAIError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive guard
        raise HTTPException(status_code=500, detail="Unexpected OrionAI failure") from exc
