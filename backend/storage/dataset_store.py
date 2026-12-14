
import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client, Client


# Load environment variables from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


# Supabase configuration.
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "datasets")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "SUPABASE_URL and SUPABASE_KEY must be configured in .env"
    )


# Create the Supabase client.
supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


ALLOWED_EXTENSIONS = {"csv", "xlsx"}
MAX_FILE_SIZE = 10 * 1024 * 1024

CONTENT_TYPES = {
    "csv": "text/csv",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
}


def validate_dataset_id(dataset_id: str) -> str:
    """Validate and normalize a dataset UUID."""

    try:
        return str(uuid.UUID(dataset_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid dataset ID.")


def save_dataset(content: bytes, filename: str) -> dict:
    """Upload a dataset to Supabase Storage and save its metadata."""

    if not filename or "." not in filename:
        raise ValueError("A valid filename is required.")

    safe_filename = Path(filename).name
    extension = safe_filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Only CSV and XLSX files are supported.")

    if not content:
        raise ValueError("Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("File too large. Maximum size is 10 MB.")

    dataset_id = str(uuid.uuid4())

    storage_path = f"{dataset_id}.{extension}"

    metadata = {
        "id": dataset_id,
        "filename": safe_filename,
        "file_format": extension,
        "storage_path": storage_path,
        "size_bytes": len(content)
    }

    # Upload the actual file to Supabase Storage.
    upload_response = supabase.storage.from_(
        SUPABASE_BUCKET
    ).upload(
        path=storage_path,
        file=content,
        file_options={
            "content-type": CONTENT_TYPES[extension],
            "upsert": "false"
        }
    )

    try:
        # Save dataset information in PostgreSQL.
        supabase.table("datasets").insert(metadata).execute()

    except Exception:
        # Remove the uploaded file if metadata insertion fails.
        supabase.storage.from_(
            SUPABASE_BUCKET
        ).remove([storage_path])

        raise

    return {
        **metadata,
        "created_at": None
    }


def get_dataset_metadata(dataset_id: str) -> dict:
    """Retrieve dataset metadata using its unique ID."""

    dataset_id = validate_dataset_id(dataset_id)

    response = (
        supabase.table("datasets")
        .select("*")
        .eq("id", dataset_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        raise FileNotFoundError("Dataset not found.")

    return response.data[0]


def load_dataset(dataset_id: str) -> bytes:
    """Download the original dataset from Supabase Storage."""

    metadata = get_dataset_metadata(dataset_id)

    content = supabase.storage.from_(
        SUPABASE_BUCKET
    ).download(metadata["storage_path"])

    return content


def list_datasets() -> list:
    """List all uploaded datasets, newest first."""

    response = (
        supabase.table("datasets")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data


def delete_dataset(dataset_id: str) -> dict:
    """Delete a dataset from cloud storage and PostgreSQL."""

    metadata = get_dataset_metadata(dataset_id)

    # Remove the file from Supabase Storage.
    supabase.storage.from_(
        SUPABASE_BUCKET
    ).remove([metadata["storage_path"]])

    # Remove its metadata from PostgreSQL.
    supabase.table("datasets").delete().eq(
        "id", metadata["id"]
    ).execute()

    return {
        "dataset_id": dataset_id,
        "message": "Dataset deleted successfully."
    }
