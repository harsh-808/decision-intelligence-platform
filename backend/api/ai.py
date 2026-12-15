
import logging

from fastapi import APIRouter, HTTPException

from backend.dependencies import get_stored_dataframe
from backend.ai.analyst import (
    generate_sql_query,
    generate_result_explanation,
)
from backend.analytics.sql_engine import execute_sql_query
from backend.models.requests import AnalystRequest

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/datasets/{dataset_id}/ask")
def ask_dataset_question(
    dataset_id: str,
    request: AnalystRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        generated_sql = generate_sql_query(request.question, df)

        sql_result = execute_sql_query(df, generated_sql)

        explanation = generate_result_explanation(
            request.question,
            sql_result
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "question": request.question,
            "generated_sql": generated_sql,
            "sql_result": sql_result,
            "explanation": explanation
        }

    except ValueError as exc:
        logger.warning("AI Analyst validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except RuntimeError as exc:
        logger.exception("AI Analyst / Groq request failed")
        raise HTTPException(status_code=502, detail=str(exc))

    except Exception as exc:
        logger.exception("Unexpected AI Analyst error")
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected AI Analyst error: {type(exc).__name__}"
        ) from exc
