import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from . import ai_engine, fingerprint, gemini_service, provenance


def _best_ai_similarity(post_fp: Dict[str, Any], asset_fp: Dict[str, Any]) -> float:
    post_embeds = []
    if post_fp.get("embedding"):
        post_embeds.append(post_fp["embedding"])
    post_embeds.extend([f.get("embedding", []) for f in post_fp.get("keyframes", [])])

    asset_embeds = []
    if asset_fp.get("embedding"):
        asset_embeds.append(asset_fp["embedding"])
    asset_embeds.extend([f.get("embedding", []) for f in asset_fp.get("keyframes", [])])

    best = 0.0
    for post_emb in post_embeds:
        for asset_emb in asset_embeds:
            best = max(best, ai_engine.cosine_similarity(post_emb, asset_emb))
    return best


def _best_hash_similarity(post_fp: Dict[str, Any], asset_fp: Dict[str, Any]) -> float:
    post_hashes = [post_fp.get("perceptual_hash")] + [f.get("perceptual_hash") for f in post_fp.get("keyframes", [])]
    asset_hashes = [asset_fp.get("perceptual_hash")] + [f.get("perceptual_hash") for f in asset_fp.get("keyframes", [])]
    best = 0.0
    for ph in post_hashes:
        for ah in asset_hashes:
            best = max(best, fingerprint.hash_similarity(ph, ah))
    return best


def _keyframe_match(post_fp: Dict[str, Any], asset_fp: Dict[str, Any]) -> float:
    if not post_fp.get("keyframes") and not asset_fp.get("keyframes"):
        return 0.0
    return max(_best_ai_similarity(post_fp, asset_fp), _best_hash_similarity(post_fp, asset_fp))


def _authorization_status(confidence: float, platform_allowed: bool, valid_provenance: bool, username: str) -> str:
    unofficial = "official" not in username.lower()
    if confidence >= 0.55 and platform_allowed and valid_provenance and not unofficial:
        return "Authorized"
    if confidence >= 0.7 and (not platform_allowed or not valid_provenance or unofficial):
        return "Unauthorized"
    if confidence >= 0.52:
        return "Suspicious"
    return "Needs Review"


def _provenance_score(platform_allowed: bool, valid_provenance: bool) -> float:
    return 1.0 if (not platform_allowed or not valid_provenance) else 0.0


def _match_type(post: Dict[str, Any], ai_similarity: float, hash_similarity: float, keyframe_match: float) -> str:
    if post.get("match_type_hint"):
        return post["match_type_hint"]
    if keyframe_match > 0.75:
        return "clip reuse"
    if hash_similarity > 0.95:
        return "exact duplicate"
    if ai_similarity > 0.8:
        return "semantic visual match"
    return "possible edited copy"


def match_post_against_assets(post: Dict[str, Any], assets: List[Dict[str, Any]], threshold: float = 0.46) -> List[Dict[str, Any]]:
    post_fp = fingerprint.fingerprint_media(post["file_path"])
    detections = []
    for asset in assets:
        asset_fp = asset["_fingerprint"]
        ai_score = _best_ai_similarity(post_fp, asset_fp)
        hash_score = _best_hash_similarity(post_fp, asset_fp)
        keyframe_score = _keyframe_match(post_fp, asset_fp)
        platform_allowed = post["platform"] in asset.get("allowed_platforms", [])
        valid_provenance = provenance.verify_manifest(post, asset["manifest"])
        provenance_risk = _provenance_score(platform_allowed, valid_provenance)

        provisional = (0.45 * ai_score) + (0.20 * hash_score) + (0.15 * keyframe_score) + (0.10 * provenance_risk)
        if provisional < threshold:
            continue

        gemini_input = {
            "asset_name": asset["name"],
            "asset_id": asset["asset_id"],
            "platform": post["platform"],
            "source": post["username"],
            "caption": post.get("caption", ""),
            "ai_similarity": round(ai_score, 4),
            "hash_similarity": round(hash_score, 4),
            "keyframe_match": round(keyframe_score, 4),
            "provenance_status": "valid" if valid_provenance else "missing_or_invalid",
            "allowed_platforms": asset.get("allowed_platforms", []),
            "platform_authorized": platform_allowed,
            "final_confidence": round(provisional / 0.90, 4),
        }
        gemini = gemini_service.generate_detection_explanation(gemini_input)
        gemini_score = float(gemini.get("gemini_score", 0.5))
        final = min(1.0, (0.45 * ai_score) + (0.20 * hash_score) + (0.15 * keyframe_score) + (0.10 * provenance_risk) + (0.10 * gemini_score))
        status = _authorization_status(final, platform_allowed, valid_provenance, post["username"])

        detections.append(
            {
                "result_id": uuid.uuid4().hex,
                "asset_id": asset["asset_id"],
                "asset_name": asset["name"],
                "post_id": post["post_id"],
                "platform": post["platform"],
                "username": post["username"],
                "caption": post.get("caption", ""),
                "ai_similarity": round(ai_score, 4),
                "hash_similarity": round(hash_score, 4),
                "keyframe_match": round(keyframe_score, 4),
                "provenance_score": round(provenance_risk, 4),
                "gemini_score": round(gemini_score, 4),
                "final_confidence": round(final, 4),
                "risk_category": gemini.get("risk_category", "Medium"),
                "explanation": gemini.get("explanation", ""),
                "evidence_summary": gemini.get("evidence_summary", ""),
                "suggested_action": gemini.get("suggested_action", "Review"),
                "match_type": _match_type(post, ai_score, hash_score, keyframe_score),
                "authorization_status": status,
                "breakdown": {
                    "computer_vision_ai_visual_similarity": round(0.45 * ai_score, 4),
                    "perceptual_hash_similarity": round(0.20 * hash_score, 4),
                    "opencv_video_keyframe_matching": round(0.15 * keyframe_score, 4),
                    "provenance_platform_authorization": round(0.10 * provenance_risk, 4),
                    "gemini_risk_interpretation": round(0.10 * gemini_score, 4),
                },
                "post_preview_url": f"/sample-media/{post['file_path'].split('/')[-1].split(chr(92))[-1]}",
                "asset_preview_url": asset.get("preview_url"),
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
    return detections
