
import logging

import pandas as pd
from fastapi import APIRouter, HTTPException

from backend.dependencies import get_stored_dataframe
from backend.analytics.data_processor import profile_dataset
from backend.analytics.data_cleaner import clean_dataset
from backend.analytics.data_quality import assess_data_quality
from backend.analytics.eda import generate_eda_report
from backend.analytics.visualizations import generate_visualizations
from backend.analytics.sql_engine import execute_sql_query
from backend.models.requests import SQLQueryRequest

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/datasets/{dataset_id}/profile")
def get_dataset_profile(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "profile": profile_dataset(df)
    }


@router.post("/datasets/{dataset_id}/clean")
def clean_dataset_endpoint(dataset_id: str, strategy: str = "median"):
    metadata, df = get_stored_dataframe(dataset_id)

    if strategy not in ["median", "mean"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid cleaning strategy. Use 'median' or 'mean'."
        )

    try:
        # clean_dataset returns both the cleaned DataFrame and report.
        cleaned_df, cleaning_report = clean_dataset(
            df,
            strategy=strategy
        )

        # Convert the cleaned DataFrame into JSON-compatible records.
        cleaned_data = (
            cleaned_df.astype(object)
            .where(pd.notna(cleaned_df), None)
            .to_dict(orient="records")
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "cleaning_report": cleaning_report,
            "cleaned_data": cleaned_data
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/datasets/{dataset_id}/quality")
def get_data_quality(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "quality_report": assess_data_quality(df)
    }


@router.post("/datasets/{dataset_id}/eda")
def get_eda_report(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "eda_report": generate_eda_report(df)
    }


@router.post("/datasets/{dataset_id}/visualizations")
def get_visualizations(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "visualization_report": generate_visualizations(df)
    }


@router.post("/datasets/{dataset_id}/sql")
def execute_dataset_sql(dataset_id: str, request: SQLQueryRequest):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        sql_result = execute_sql_query(df, request.query)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "sql_result": sql_result
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("SQL execution failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected SQL execution error occurred."
        ) from exc
