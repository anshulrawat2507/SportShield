import hashlib
import logging
from functools import lru_cache
from pathlib import Path
from typing import Dict, List

import cv2
import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

MODEL_NAME = "OpenCV HSV+ORB visual embedding fallback"
EMBEDDING_SIZE = 512


def load_model() -> Dict[str, object]:
    return {
        "loaded": True,
        "mode": "fallback",
        "model_name": MODEL_NAME,
        "embedding_size": EMBEDDING_SIZE,
        "note": "Cost-safe local CV embedding. OpenCLIP can be added later without changing the API.",
    }


def _file_signature(path: str) -> str:
    p = Path(path)
    stat = p.stat()
    return f"{p.resolve()}:{stat.st_mtime_ns}:{stat.st_size}"


def _normalize(vec: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(vec)
    if norm == 0:
        return vec.astype(np.float32)
    return (vec / norm).astype(np.float32)


def _resize_crop_variants(img: np.ndarray) -> List[np.ndarray]:
    h, w = img.shape[:2]
    variants = [img]
    side = min(h, w)
    y = max(0, (h - side) // 2)
    x = max(0, (w - side) // 2)
    variants.append(img[y : y + side, x : x + side])
    return variants


def _image_embedding_uncached(path: str) -> List[float]:
    with Image.open(path) as pil:
        pil = pil.convert("RGB")
        img = np.array(pil)

    feature_blocks = []
    for variant in _resize_crop_variants(img):
        bgr = cv2.cvtColor(variant, cv2.COLOR_RGB2BGR)
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256]).flatten()
        gray = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (32, 32), interpolation=cv2.INTER_AREA)
        edges = cv2.Canny(gray, 80, 160).astype(np.float32).flatten() / 255.0
        gray_small = gray.astype(np.float32).flatten() / 255.0
        feature_blocks.extend([hist, edges[:128], gray_small[:128]])

    raw = np.concatenate(feature_blocks).astype(np.float32)
    if raw.size < EMBEDDING_SIZE:
        raw = np.pad(raw, (0, EMBEDDING_SIZE - raw.size))
    else:
        raw = raw[:EMBEDDING_SIZE]

    return _normalize(raw).tolist()


@lru_cache(maxsize=512)
def _cached_embedding(signature: str, path: str) -> tuple:
    del signature
    return tuple(_image_embedding_uncached(path))


def get_image_embedding(image_path: str) -> List[float]:
    return list(_cached_embedding(_file_signature(image_path), image_path))


def get_video_keyframe_embeddings(video_path: str, every_seconds: int = 3, max_frames: int = 12) -> List[Dict[str, object]]:
    from .video_processor import extract_keyframes

    frames = extract_keyframes(video_path, every_seconds=every_seconds, max_frames=max_frames)
    return [{"frame_path": frame["frame_path"], "timestamp": frame["timestamp"], "embedding": get_image_embedding(frame["frame_path"])} for frame in frames]


def cosine_similarity(embedding_a: List[float], embedding_b: List[float]) -> float:
    a = np.asarray(embedding_a, dtype=np.float32)
    b = np.asarray(embedding_b, dtype=np.float32)
    if a.size == 0 or b.size == 0:
        return 0.0
    size = min(a.size, b.size)
    denom = np.linalg.norm(a[:size]) * np.linalg.norm(b[:size])
    if denom == 0:
        return 0.0
    return float(max(0.0, min(1.0, np.dot(a[:size], b[:size]) / denom)))


def embedding_cache_key(path: str) -> str:
    return hashlib.sha256(_file_signature(path).encode("utf-8")).hexdigest()


def get_ai_model_status() -> Dict[str, object]:
    return load_model()
