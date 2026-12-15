
import logging

from fastapi import APIRouter, HTTPException

from backend.dependencies import get_stored_dataframe
from backend.ml.regression import train_regression_model
from backend.ml.classification import train_classification_model
from backend.ml.clustering import train_clustering_model
from backend.ml.forecasting import train_forecasting_model
from backend.ml.anomaly_detection import detect_anomalies

from backend.models.requests import (
    RegressionRequest,
    ClassificationRequest,
    ClusteringRequest,
    ForecastingRequest,
    AnomalyDetectionRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/datasets/{dataset_id}/ml/regression")
def run_regression(dataset_id: str, request: RegressionRequest):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_regression_model(
            df,
            target_column=request.target_column,
            algorithm=request.algorithm,
            test_size=request.test_size,
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "regression",
            "regression_result": result,
        }

    except ValueError as exc:
        logger.warning("Regression validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Regression training failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected regression training error occurred.",
        ) from exc


@router.post("/datasets/{dataset_id}/ml/classification")
def run_classification(dataset_id: str, request: ClassificationRequest):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_classification_model(
            df,
            target_column=request.target_column,
            algorithm=request.algorithm,
            test_size=request.test_size,
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "classification",
            "classification_result": result,
        }

    except ValueError as exc:
        logger.warning("Classification validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Classification training failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected classification training error occurred.",
        ) from exc


@router.post("/datasets/{dataset_id}/ml/clustering")
def run_clustering(dataset_id: str, request: ClusteringRequest):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_clustering_model(
            df,
            n_clusters=request.n_clusters,
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "clustering",
            "clustering_result": result,
        }

    except ValueError as exc:
        logger.warning("Clustering validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Clustering failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected clustering error occurred.",
        ) from exc


@router.post("/datasets/{dataset_id}/ml/forecasting")
def run_forecasting(dataset_id: str, request: ForecastingRequest):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_forecasting_model(
            df,
            date_column=request.date_column,
            target_column=request.target_column,
            periods=request.periods,
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "forecasting",
            "forecasting_result": result,
        }

    except ValueError as exc:
        logger.warning("Forecasting validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Forecasting failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected forecasting error occurred.",
        ) from exc


@router.post("/datasets/{dataset_id}/ml/anomaly-detection")
def run_anomaly_detection(
    dataset_id: str,
    request: AnomalyDetectionRequest,
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = detect_anomalies(
            df,
            contamination=request.contamination,
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "anomaly_detection",
            "anomaly_detection_result": result,
        }

    except ValueError as exc:
        logger.warning("Anomaly detection validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Anomaly detection failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected anomaly detection error occurred.",
        ) from exc
