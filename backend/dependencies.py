
import logging
from io import BytesIO

import pandas as pd
from fastapi import HTTPException

from backend.storage.dataset_store import get_dataset_metadata, load_dataset

logger = logging.getLogger(__name__)


def get_stored_dataframe(dataset_id: str):
    try:
        metadata = get_dataset_metadata(dataset_id)
        content = load_dataset(dataset_id)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve the stored dataset."
        ) from exc

    try:
        if metadata["file_format"] == "csv":
            df = pd.read_csv(BytesIO(content))

        elif metadata["file_format"] == "xlsx":
            df = pd.read_excel(BytesIO(content))

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported dataset format."
            )

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception("Dataset reading failed")
        raise HTTPException(
            status_code=400,
            detail="Could not read the stored dataset."
        ) from exc

    return metadata, df
