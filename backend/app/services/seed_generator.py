import json
import random
from pathlib import Path
from typing import Dict, List

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageDraw

from .config import POST_DIR

PLATFORMS = ["Instagram", "X/Twitter", "Facebook", "Telegram", "YouTube", "Sports Blog"]
MATCH_TYPES = ["resized copy", "cropped copy", "blurred copy", "color-edited image", "watermarked repost", "compressed copy"]


def _save_variant(img: Image.Image, out: Path, kind: str) -> None:
    if kind == "resized copy":
        img.resize((max(80, img.width // 2), max(80, img.height // 2))).save(out)
    elif kind == "cropped copy":
        crop = ImageOps.fit(img, (max(80, int(img.width * 0.72)), max(80, int(img.height * 0.72))))
        crop.save(out)
    elif kind == "blurred copy":
        img.filter(ImageFilter.GaussianBlur(1.5)).save(out)
    elif kind == "color-edited image":
        ImageEnhance.Color(img).enhance(1.8).save(out)
    elif kind == "watermarked repost":
        copy = img.copy()
        draw = ImageDraw.Draw(copy)
        draw.rectangle((12, 12, 210, 48), fill=(0, 0, 0))
        draw.text((20, 22), "FAN REPOST", fill=(255, 255, 255))
        copy.save(out)
    else:
        img.save(out, quality=45)


def _video_thumbnail(video_path: str, out: Path) -> bool:
    cap = cv2.VideoCapture(video_path)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return False
    cv2.imwrite(str(out), frame)
    return True


def generate_seed_posts(assets: List[Dict]) -> List[Dict]:
    POST_DIR.mkdir(parents=True, exist_ok=True)
    posts = []
    for asset in assets:
        source = asset["_file_path"]
        media_type = asset["media_type"]
        variants = MATCH_TYPES[:]
        if media_type == "video":
            thumb = POST_DIR / f"{asset['asset_id']}_thumbnail.jpg"
            if _video_thumbnail(source, thumb):
                variants = ["thumbnail match"]
                base_images = [thumb]
            else:
                base_images = []
        else:
            base_images = [Path(source)]

        for idx, kind in enumerate(variants):
            if not base_images:
                continue
            out = POST_DIR / f"{asset['asset_id']}_{idx}_{kind.replace(' ', '_')}.jpg"
            try:
                with Image.open(base_images[0]) as img:
                    _save_variant(img.convert("RGB"), out, kind if kind != "thumbnail match" else "compressed copy")
            except Exception:
                continue
            platform = random.choice(PLATFORMS)
            authorized = platform in asset.get("allowed_platforms", [])
            posts.append(
                {
                    "post_id": f"post_{asset['asset_id']}_{idx}",
                    "asset_id": asset["asset_id"] if random.random() > 0.35 else None,
                    "platform": platform,
                    "username": random.choice(["unofficial_fan_page_91", "sports_clipz", "league_official", "viral_goals_now"]),
                    "file_path": str(out),
                    "caption": random.choice(["Best goal from last night", "Unseen highlight", "Match day energy", "Reposted for fans"]),
                    "timestamp": "2026-04-28T09:00:00Z",
                    "provenance_present": authorized and random.random() > 0.5,
                    "known_authorized": authorized,
                    "match_type_hint": kind,
                }
            )
    metadata_path = POST_DIR / "posts.json"
    metadata_path.write_text(json.dumps(posts, indent=2), encoding="utf-8")
    return posts


def load_posts() -> List[Dict]:
    metadata_path = POST_DIR / "posts.json"
    if not metadata_path.exists():
        return []
    return json.loads(metadata_path.read_text(encoding="utf-8"))
