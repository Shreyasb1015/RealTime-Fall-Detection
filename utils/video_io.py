from typing import Tuple
import cv2
import numpy as np


def read_video_meta(path: str) -> Tuple[int, int, float, int]:
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {path}")
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    return width, height, fps, frames


def encode_jpeg(frame_bgr: np.ndarray, quality: int = 80) -> bytes:
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
    ok, buf = cv2.imencode('.jpg', frame_bgr, encode_param)
    if not ok:
        raise RuntimeError("JPEG encoding failed")
    return buf.tobytes()


def resize_frame(frame_bgr: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
    return cv2.resize(frame_bgr, (target_w, target_h), interpolation=cv2.INTER_AREA)
