import os
import shutil
import uuid
from pathlib import Path
from typing import BinaryIO

from fastapi import HTTPException, UploadFile

from .config import ALLOWED_TYPES, MAX_UPLOAD_BYTES, UPLOAD_DIR


def validate_upload(file: UploadFile) -> None:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")


def safe_name(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    return f"{uuid.uuid4().hex}{suffix}"


def save_upload(file: UploadFile) -> str:
    validate_upload(file)
    output = UPLOAD_DIR / safe_name(file.filename or "media")
    size = 0
    with output.open("wb") as fh:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_UPLOAD_BYTES:
                output.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="File is too large for demo limits")
            fh.write(chunk)
    return str(output)


def copy_local_file(path: str) -> str:
    src = Path(path)
    dst = UPLOAD_DIR / safe_name(src.name)
    shutil.copy2(src, dst)
    return str(dst)


def cloud_storage_status() -> dict:
    return {
        "mode": "Google Cloud Storage" if os.getenv("USE_GCS", "false").lower() == "true" else "Local filesystem",
        "bucket": os.getenv("CLOUD_STORAGE_BUCKET", ""),
        "configured": os.getenv("USE_GCS", "false").lower() == "true" and bool(os.getenv("CLOUD_STORAGE_BUCKET")),
    }
