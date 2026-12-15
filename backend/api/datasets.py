
import logging

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.storage.dataset_store import (
    delete_dataset,
    get_dataset_metadata,
    list_datasets,
    save_dataset,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/datasets")
async def upload_dataset(file: UploadFile = File(...)):
    try:
        content = await file.read()

        metadata = save_dataset(
            content,
            filename=file.filename or ""
        )

        return {
            "message": "Dataset uploaded successfully.",
            "dataset": metadata
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset upload failed")
        raise HTTPException(
            status_code=500,
            detail="Could not store the dataset."
        ) from exc


@router.get("/datasets")
def get_datasets():
    try:
        return {"datasets": list_datasets()}

    except Exception as exc:
        logger.exception("Dataset listing failed")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve datasets."
        ) from exc


@router.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: str):
    try:
        return {
            "dataset": get_dataset_metadata(dataset_id)
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset details retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve dataset details."
        ) from exc


@router.delete("/datasets/{dataset_id}")
def remove_dataset(dataset_id: str):
    try:
        return delete_dataset(dataset_id)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset deletion failed")
        raise HTTPException(
            status_code=500,
            detail="Could not delete the dataset."
        ) from exc
