from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class AssetMetadata(BaseModel):
    owner: str
    creator: str
    license_type: str = "Editorial"
    allowed_platforms: List[str] = []
    description: Optional[str] = ""
    tags: List[str] = []


class AssetRecord(BaseModel):
    asset_id: str
    name: str
    media_type: str
    owner: str
    creator: str
    license_type: str
    allowed_platforms: List[str]
    description: str = ""
    tags: List[str] = []
    sha256: str
    perceptual_hash: Optional[str] = None
    ai_model: str
    embedding_size: int
    manifest: Dict[str, Any]
    preview_url: Optional[str] = None
    created_at: str


class ScanRequest(BaseModel):
    generate_seed: bool = True


class DetectionRecord(BaseModel):
    result_id: str
    asset_id: str
    post_id: str
    platform: str
    username: str
    caption: str
    ai_similarity: float
    hash_similarity: float
    keyframe_match: float
    provenance_score: float
    gemini_score: float
    final_confidence: float
    risk_category: str
    explanation: str
    evidence_summary: str
    suggested_action: str
    match_type: str
    authorization_status: str
    breakdown: Dict[str, float]
    post_preview_url: Optional[str] = None
    asset_preview_url: Optional[str] = None
    created_at: str
