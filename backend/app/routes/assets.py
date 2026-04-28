import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ..services import database_service, fingerprint, provenance, storage_service

router = APIRouter(prefix="/assets", tags=["assets"])


@router.post("/upload")
def upload_asset(
    file: UploadFile = File(...),
    owner: str = Form(...),
    creator: str = Form(...),
    license_type: str = Form("Editorial"),
    allowed_platforms: str = Form("[]"),
    description: str = Form(""),
    tags: str = Form("[]"),
):
    file_path = storage_service.save_upload(file)
    asset_id = f"asset_{uuid.uuid4().hex[:10]}"
    media_type = fingerprint.media_type_for(file_path)
    fp = fingerprint.fingerprint_media(file_path)
    metadata = {
        "owner": owner,
        "creator": creator,
        "license_type": license_type,
        "allowed_platforms": json.loads(allowed_platforms),
        "description": description,
        "tags": json.loads(tags),
    }
    manifest = provenance.create_manifest(asset_id, metadata, file.filename or "media", media_type, fp)
    record = {
        "asset_id": asset_id,
        "name": file.filename or asset_id,
        "media_type": media_type,
        **metadata,
        "sha256": fp["sha256"],
        "perceptual_hash": fp.get("perceptual_hash"),
        "ai_model": fp.get("ai_model"),
        "embedding_size": fp.get("embedding_size", 0),
        "manifest": manifest,
        "preview_url": f"/media/{file_path.split('/')[-1].split(chr(92))[-1]}",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    database_service.save_asset(record, fp, file_path)
    return record


@router.get("")
def list_assets():
    return database_service.list_assets()


@router.get("/{asset_id}")
def get_asset(asset_id: str):
    asset = database_service.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return {k: v for k, v in asset.items() if not k.startswith("_")}


@router.get("/{asset_id}/manifest")
def get_manifest(asset_id: str):
    asset = database_service.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset["manifest"]
