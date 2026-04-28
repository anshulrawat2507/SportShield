import uuid
from datetime import datetime, timezone
from typing import Dict

from . import database_service, gemini_service


def generate_report(asset_id: str) -> Dict:
    asset = database_service.get_asset(asset_id)
    if not asset:
        raise ValueError("Asset not found")
    detections = [d for d in database_service.list_detections() if d["asset_id"] == asset_id]
    unauthorized = [d for d in detections if d["authorization_status"] == "Unauthorized"]
    report_payload = {
        "asset": {k: v for k, v in asset.items() if not k.startswith("_")},
        "unauthorized_detections": unauthorized,
        "all_detections": detections,
        "confidence_breakdown": "45% CV AI, 20% perceptual hash, 15% OpenCV keyframes, 10% provenance/platform, 10% Gemini",
    }
    narrative = gemini_service.generate_report_narrative(report_payload)
    report = {
        "report_id": uuid.uuid4().hex,
        "asset_id": asset_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "gemini_model": gemini_service.get_gemini_status()["report_model"],
        "gemini_status": gemini_service.get_gemini_status(),
        "narrative": narrative,
        "asset": report_payload["asset"],
        "provenance_manifest": asset["manifest"],
        "detections": detections,
        "unauthorized_sources": [{"platform": d["platform"], "username": d["username"], "post_id": d["post_id"]} for d in unauthorized],
        "recommended_takedown_evidence": [d["evidence_summary"] for d in unauthorized],
    }
    database_service.save_report(report)
    return report
