import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict

from . import ai_engine, gemini_service


def create_manifest(asset_id: str, metadata: Dict[str, Any], filename: str, media_type: str, fingerprint: Dict[str, Any]) -> Dict[str, Any]:
    manifest = {
        "schema": "SportShield C2PA-inspired provenance manifest v1",
        "asset_id": asset_id,
        "owner": metadata["owner"],
        "creator": metadata["creator"],
        "original_filename": filename,
        "upload_timestamp": datetime.now(timezone.utc).isoformat(),
        "sha256": fingerprint["sha256"],
        "license_type": metadata.get("license_type", "Editorial"),
        "allowed_platforms": metadata.get("allowed_platforms", []),
        "media_type": media_type,
        "fingerprint_summary": {
            "perceptual_hash": fingerprint.get("perceptual_hash"),
            "keyframes": len(fingerprint.get("keyframes", [])),
            "embedding_size": fingerprint.get("embedding_size", 0),
        },
        "computer_vision_ai": ai_engine.get_ai_model_status(),
        "gemini_config": gemini_service.get_gemini_status(),
        "provenance_verification_status": "issued_by_sportshield_demo",
    }
    manifest["manifest_checksum"] = hashlib.sha256(json.dumps(manifest, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    manifest["simulated_signature"] = f"sportshield-demo-signature:{manifest['manifest_checksum'][:24]}"
    return manifest


def verify_manifest(post_metadata: Dict[str, Any], asset_manifest: Dict[str, Any]) -> bool:
    return bool(post_metadata.get("provenance_present")) and post_metadata.get("asset_id") == asset_manifest.get("asset_id")
