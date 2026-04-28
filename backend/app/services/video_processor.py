from pathlib import Path
from typing import Dict, List

import cv2

from .config import UPLOAD_DIR


def extract_keyframes(video_path: str, every_seconds: int = 3, max_frames: int = 12) -> List[Dict[str, object]]:
    capture = cv2.VideoCapture(video_path)
    if not capture.isOpened():
        return []

    fps = capture.get(cv2.CAP_PROP_FPS) or 25
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, int(fps * every_seconds))
    out_dir = UPLOAD_DIR / "keyframes" / Path(video_path).stem
    out_dir.mkdir(parents=True, exist_ok=True)

    frames = []
    index = 0
    while len(frames) < max_frames and index < frame_count:
        capture.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, frame = capture.read()
        if not ok:
            break
        timestamp = round(index / fps, 2)
        frame_path = out_dir / f"frame_{len(frames):03d}.jpg"
        cv2.imwrite(str(frame_path), frame)
        frames.append({"frame_path": str(frame_path), "timestamp": timestamp})
        index += step

    capture.release()
    return frames


def video_metadata(video_path: str) -> Dict[str, object]:
    capture = cv2.VideoCapture(video_path)
    if not capture.isOpened():
        return {"duration": 0, "frame_count": 0, "fps": 0}
    fps = capture.get(cv2.CAP_PROP_FPS) or 0
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = round(frame_count / fps, 2) if fps else 0
    capture.release()
    return {"duration": duration, "frame_count": frame_count, "fps": round(fps, 2)}
