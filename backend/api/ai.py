
import logging
import re
import time

from fastapi import APIRouter, HTTPException

from backend.dependencies import get_stored_dataframe
from backend.ai.analyst import (
    generate_sql_query,
    generate_result_explanation,
)
from backend.analytics.data_quality import assess_data_quality
from backend.analytics.sql_engine import execute_sql_query
from backend.models.requests import AnalystRequest

logger = logging.getLogger(__name__)

router = APIRouter()


def is_data_quality_question(question: str) -> bool:
    """Identify questions that should use direct data-quality assessment."""

    quality_terms = (
        "accuracy",
        "accurate",
        "data quality",
        "quality score",
        "missing value",
        "missing data",
        "duplicate",
        "completeness",
        "consistency",
        "inconsistent",
        "invalid value",
        "data reliability",
        "cleanliness",
    )

    normalized_question = question.casefold()

    return any(
        re.search(r"\b" + re.escape(term) + r"\b", normalized_question)
        for term in quality_terms
    )


def build_quality_response(
    dataset_id: str,
    filename: str,
    question: str,
    df,
) -> dict:
    """Build an AI Analyst-compatible response using data-quality metrics."""

    quality_report = assess_data_quality(df)

    if quality_report["status"] != "completed":
        raise ValueError(quality_report["message"])

    quality_score = quality_report["quality_score"]
    missing = quality_report["missing_values"]
    duplicates = quality_report["duplicates"]
    column_names = quality_report["column_names"]
    data_types = quality_report["data_types"]

    category_scores = quality_score["category_scores"]

    rows = [
        ["Overall data quality score", f'{quality_score["overall_score"]}%'],
        ["Missing values", f'{missing["total_missing_values"]} ({missing["missing_value_percentage"]}%)'],
        ["Duplicate rows", f'{duplicates["duplicate_rows"]} ({duplicates["duplicate_percentage"]}%)'],
        ["Columns with naming issues", column_names["columns_with_issues"]],
        ["Columns with mixed data types", data_types["inconsistent_columns"]],
        ["Missing-values score", f'{category_scores["missing_values"]}%'],
        ["Duplicate score", f'{category_scores["duplicates"]}%'],
        ["Column-names score", f'{category_scores["column_names"]}%'],
        ["Data-types score", f'{category_scores["data_types"]}%'],
    ]

    explanation = (
        f"The dataset has an overall data quality score of "
        f'{quality_score["overall_score"]}%.\n\n'
        f"**Missing values:** {missing['total_missing_values']} missing "
        f"cells ({missing['missing_value_percentage']}% of all cells).\n\n"
        f"**Duplicate rows:** {duplicates['duplicate_rows']} "
        f"({duplicates['duplicate_percentage']}% of rows).\n\n"
        f"**Column names:** {column_names['columns_with_issues']} "
        f"columns have naming issues.\n\n"
        f"**Data types:** {data_types['inconsistent_columns']} "
        f"columns contain mixed data types.\n\n"
        "The quality score is a calculated indicator based on missing "
        "values, duplicates, column names and data types. "
        "It is not a measure of actual data accuracy. "
        "To verify accuracy, the dataset must be compared against "
        "trusted reference data or ground-truth values."
    )

    return {
        "dataset_id": dataset_id,
        "filename": filename,
        "question": question,
        "generated_sql": (
            "-- Direct data-quality assessment; SQL was not required."
        ),
        "sql_result": {
            "status": "completed",
            "columns": ["Metric", "Value"],
            "rows": rows,
            "returned_rows": len(rows),
            "truncated": False,
            "execution_time_ms": 0,
        },
        "explanation": explanation,
    }


@router.post("/datasets/{dataset_id}/ask")
def ask_dataset_question(
    dataset_id: str,
    request: AnalystRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        # Use existing data-quality assessment for quality-related questions.
        if is_data_quality_question(request.question):
            return build_quality_response(
                dataset_id=dataset_id,
                filename=metadata["filename"],
                question=request.question,
                df=df,
            )

        # Preserve the existing natural-language SQL workflow.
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
