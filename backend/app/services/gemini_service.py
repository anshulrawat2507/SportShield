import hashlib
import json
import logging
import os
from typing import Any, Dict

logger = logging.getLogger(__name__)

_CACHE: Dict[str, Dict[str, Any]] = {}


def get_gemini_status() -> Dict[str, Any]:
    configured = bool(os.getenv("GEMINI_API_KEY"))
    return {
        "configured": configured,
        "available": configured,
        "mode": "Gemini free-tier mode" if configured else "fallback mode",
        "model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"),
        "report_model": os.getenv("GEMINI_REPORT_MODEL", "gemini-2.5-flash"),
        "key_exposed": False,
        "message": "Gemini configured" if configured else "Gemini not configured. Local template fallback active.",
    }


def _fallback(detection_data: Dict[str, Any]) -> Dict[str, Any]:
    confidence = float(detection_data.get("final_confidence", 0))
    platform_allowed = detection_data.get("platform_authorized", False)
    provenance = detection_data.get("provenance_status", "missing")
    if confidence >= 0.88:
        risk = "Critical"
        action = "Send takedown request"
    elif confidence >= 0.72:
        risk = "High"
        action = "Send takedown request" if not platform_allowed else "Review"
    elif confidence >= 0.55:
        risk = "Medium"
        action = "Review"
    else:
        risk = "Low"
        action = "Ignore low-confidence match"
    explanation = (
        f"The post has {confidence:.0%} hybrid piracy confidence with visual similarity "
        f"{float(detection_data.get('ai_similarity', 0)):.0%}, hash similarity "
        f"{float(detection_data.get('hash_similarity', 0)):.0%}, and provenance status '{provenance}'."
    )
    if not platform_allowed:
        explanation += " The platform is outside the official license rules."
    return {
        "risk_category": risk,
        "explanation": explanation,
        "suggested_action": action,
        "evidence_summary": (
            "The suspicious post visually matches an official asset through server-side computer vision "
            "fingerprints and lacks sufficient authorization signals for automatic clearance."
        ),
        "gemini_score": {"Low": 0.25, "Medium": 0.5, "High": 0.8, "Critical": 1.0}[risk],
        "source": "local_fallback",
    }


def _cache_key(data: Dict[str, Any], task: str) -> str:
    payload = json.dumps({"task": task, "data": data}, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _call_gemini(prompt_data: Dict[str, Any], report: bool = False) -> Dict[str, Any]:
    try:
        import google.generativeai as genai

        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY missing")
        genai.configure(api_key=key)
        model_name = os.getenv("GEMINI_REPORT_MODEL" if report else "GEMINI_MODEL", "gemini-2.5-flash-lite")
        model = genai.GenerativeModel(model_name)
        prompt = {
            "role": "AI Evidence Analyst for sports media piracy detection",
            "instruction": (
                "Return compact JSON only with risk_category, explanation, suggested_action, "
                "evidence_summary, and gemini_score from 0 to 1."
            ),
            "allowed_risks": ["Low", "Medium", "High", "Critical"],
            "allowed_actions": ["Review", "Send takedown request", "Whitelist", "Ignore low-confidence match"],
            "signals": prompt_data,
        }
        response = model.generate_content(json.dumps(prompt), generation_config={"response_mime_type": "application/json"})
        text = getattr(response, "text", "") or "{}"
        parsed = json.loads(text)
        parsed["source"] = "gemini"
        parsed.setdefault("gemini_score", {"Low": 0.25, "Medium": 0.5, "High": 0.8, "Critical": 1.0}.get(parsed.get("risk_category"), 0.5))
        return parsed
    except Exception as exc:
        logger.warning("Gemini fallback used: %s", exc)
        return _fallback(prompt_data)


def generate_detection_explanation(detection_data: Dict[str, Any]) -> Dict[str, Any]:
    key = _cache_key(detection_data, "detection")
    if key not in _CACHE:
        _CACHE[key] = _call_gemini(detection_data)
    return _CACHE[key]


def generate_risk_category(detection_data: Dict[str, Any]) -> Dict[str, Any]:
    return generate_detection_explanation(detection_data)


def generate_evidence_summary(asset_data: Dict[str, Any], detection_results: Any) -> Dict[str, Any]:
    return generate_report_narrative({"asset": asset_data, "detections": detection_results})


def generate_report_narrative(report_data: Dict[str, Any]) -> Dict[str, Any]:
    key = _cache_key(report_data, "report")
    if key not in _CACHE:
        _CACHE[key] = _call_gemini(report_data, report=True)
    return _CACHE[key]
