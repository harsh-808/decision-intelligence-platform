
import logging

from fastapi import APIRouter, HTTPException

from backend.dependencies import get_stored_dataframe
from backend.agent.graph import run_agent
from backend.models.requests import AgentRequest

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/datasets/{dataset_id}/agent")
def run_dataset_agent(
    dataset_id: str,
    request: AgentRequest,
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = run_agent(
            dataset_id,
            request.session_id,
            request.question,
            dataframe=df,
            parameters=request.parameters,
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "session_id": request.session_id,
            "question": request.question,
            "selected_tools": result.get("selected_tools", []),
            "reasoning": result.get("reasoning", ""),
            "missing_parameters": result.get("missing_parameters", []),
            "tool_results": result.get("tool_results", {}),
            "execution_errors": result.get("execution_errors", []),
            "final_answer": result.get("final_answer", ""),
            "error": result.get("error"),
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("AI Agent execution failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected AI Agent execution error occurred.",
        ) from exc
