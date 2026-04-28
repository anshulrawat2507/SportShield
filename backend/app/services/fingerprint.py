import hashlib
import mimetypes
from pathlib import Path
from typing import Dict, List, Optional

import imagehash
from PIL import Image

from . import ai_engine
from .video_processor import extract_keyframes, video_metadata


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def media_type_for(path: str) -> str:
    guess = mimetypes.guess_type(path)[0] or ""
    return "video" if guess.startswith("video") else "image"


def perceptual_hash(path: str) -> Optional[str]:
    try:
        with Image.open(path) as img:
            return str(imagehash.phash(img.convert("RGB")))
    except Exception:
        return None


def hash_similarity(hash_a: Optional[str], hash_b: Optional[str]) -> float:
    if not hash_a or not hash_b:
        return 0.0
    try:
        distance = imagehash.hex_to_hash(hash_a) - imagehash.hex_to_hash(hash_b)
        return max(0.0, min(1.0, 1.0 - (distance / 64.0)))
    except Exception:
        return 0.0


def fingerprint_image(path: str) -> Dict[str, object]:
    emb = ai_engine.get_image_embedding(path)
    return {
        "sha256": sha256_file(path),
        "perceptual_hash": perceptual_hash(path),
        "embedding": emb,
        "embedding_size": len(emb),
        "ai_model": ai_engine.get_ai_model_status()["model_name"],
    }


def fingerprint_video(path: str) -> Dict[str, object]:
    frames = []
    for frame in extract_keyframes(path):
        frame_fp = fingerprint_image(frame["frame_path"])
        frames.append(
            {
                "frame_path": frame["frame_path"],
                "timestamp": frame["timestamp"],
                "perceptual_hash": frame_fp["perceptual_hash"],
                "embedding": frame_fp["embedding"],
            }
        )
    return {
        "sha256": sha256_file(path),
        "perceptual_hash": frames[0]["perceptual_hash"] if frames else None,
        "keyframes": frames,
        "video_metadata": video_metadata(path),
        "embedding_size": len(frames[0]["embedding"]) if frames else 0,
        "ai_model": ai_engine.get_ai_model_status()["model_name"],
    }


def fingerprint_media(path: str) -> Dict[str, object]:
    return fingerprint_video(path) if media_type_for(path) == "video" else fingerprint_image(path)


def best_embedding(fingerprint: Dict[str, object]) -> List[float]:
    if "embedding" in fingerprint:
        return fingerprint["embedding"]  # type: ignore[return-value]
    keyframes = fingerprint.get("keyframes") or []
    if keyframes:
        return keyframes[0].get("embedding", [])  # type: ignore[return-value]
    return []
