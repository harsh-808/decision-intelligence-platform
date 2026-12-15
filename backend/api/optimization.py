
import logging

from fastapi import APIRouter, HTTPException

from backend.storage.dataset_store import get_dataset_metadata

from backend.optimization.optimizer import optimize_production
from backend.optimization.what_if import run_what_if_analysis
from backend.optimization.recommendations import generate_recommendations

from backend.models.requests import (
    OptimizationRequest,
    WhatIfRequest,
    RecommendationRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter()


def verify_dataset(dataset_id: str):
    try:
        return get_dataset_metadata(dataset_id)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset verification failed")
        raise HTTPException(
            status_code=500,
            detail="Could not verify the dataset.",
        ) from exc


@router.post("/datasets/{dataset_id}/optimize")
def optimize_dataset(
    dataset_id: str,
    request: OptimizationRequest,
):
    metadata = verify_dataset(dataset_id)

    try:
        optimization_result = optimize_production(
            profits=request.profits,
            resource_constraints={
                resource: constraint.model_dump()
                for resource, constraint in request.resource_constraints.items()
            },
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "optimization_result": optimization_result,
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except RuntimeError as exc:
        logger.exception("Production optimization failed")
        raise HTTPException(status_code=500, detail=str(exc))

    except Exception as exc:
        logger.exception("Unexpected optimization error")
        raise HTTPException(
            status_code=500,
            detail="An unexpected optimization error occurred.",
        ) from exc


@router.post("/datasets/{dataset_id}/what-if")
def run_what_if(dataset_id: str, request: WhatIfRequest):
    metadata = verify_dataset(dataset_id)

    try:
        what_if_result = run_what_if_analysis(
            profits=request.profits,
            resource_constraints={
                resource: constraint.model_dump()
                for resource, constraint in request.resource_constraints.items()
            },
            resource_changes=request.resource_changes,
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "what_if_result": what_if_result,
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except RuntimeError as exc:
        logger.exception("What-if analysis failed")
        raise HTTPException(status_code=500, detail=str(exc))

    except Exception as exc:
        logger.exception("Unexpected what-if analysis error")
        raise HTTPException(
            status_code=500,
            detail="An unexpected what-if analysis error occurred.",
        ) from exc


@router.post("/datasets/{dataset_id}/recommendations")
def get_recommendations(
    dataset_id: str,
    request: RecommendationRequest,
):
    metadata = verify_dataset(dataset_id)

    try:
        recommendations_result = generate_recommendations(
            optimization_result=request.optimization_result,
            what_if_result=request.what_if_result,
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "recommendations_result": recommendations_result,
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Recommendation generation failed")
        raise HTTPException(
            status_code=500,
            detail="An unexpected recommendation generation error occurred.",
        ) from exc
