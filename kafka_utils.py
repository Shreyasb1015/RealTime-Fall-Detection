import base64
import json
import time
from dataclasses import dataclass
from typing import Optional, Dict, Any

from kafka import KafkaProducer, KafkaConsumer


def _json_serializer(data: Dict[str, Any]) -> bytes:
    return json.dumps(data).encode("utf-8")


def _json_deserializer(data: bytes) -> Dict[str, Any]:
    return json.loads(data.decode("utf-8"))


@dataclass
class FrameMessage:
    video_id: str
    frame_index: int
    ts_ms: int
    image_b64: str  # JPEG base64
    fps: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None

    @staticmethod
    def from_image(video_id: str, frame_index: int, image_bytes: bytes, fps: Optional[float] = None,
                   width: Optional[int] = None, height: Optional[int] = None) -> "FrameMessage":
        return FrameMessage(
            video_id=video_id,
            frame_index=frame_index,
            ts_ms=int(time.time() * 1000),
            image_b64=base64.b64encode(image_bytes).decode("ascii"),
            fps=fps,
            width=width,
            height=height,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "video_id": self.video_id,
            "frame_index": self.frame_index,
            "ts_ms": self.ts_ms,
            "image_b64": self.image_b64,
            "fps": self.fps,
            "width": self.width,
            "height": self.height,
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "FrameMessage":
        return FrameMessage(
            video_id=d["video_id"],
            frame_index=int(d["frame_index"]),
            ts_ms=int(d["ts_ms"]),
            image_b64=d["image_b64"],
            fps=d.get("fps"),
            width=d.get("width"),
            height=d.get("height"),
        )


@dataclass
class PredictionMessage:
    video_id: str
    frame_index: int
    ts_ms: int
    prob_fall: float
    prob_no_fall: float
    is_fall: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "video_id": self.video_id,
            "frame_index": self.frame_index,
            "ts_ms": self.ts_ms,
            "prob_fall": self.prob_fall,
            "prob_no_fall": self.prob_no_fall,
            "is_fall": self.is_fall,
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "PredictionMessage":
        return PredictionMessage(
            video_id=d["video_id"],
            frame_index=int(d["frame_index"]),
            ts_ms=int(d["ts_ms"]),
            prob_fall=float(d["prob_fall"]),
            prob_no_fall=float(d["prob_no_fall"]),
            is_fall=bool(d["is_fall"]),
        )


class KafkaClient:
    def __init__(self, bootstrap_servers: str):
        self.bootstrap_servers = bootstrap_servers

    def make_producer(self, retries: int = 20, backoff_sec: float = 1.0) -> KafkaProducer:
        last_err = None
        for i in range(max(1, retries)):
            try:
                return KafkaProducer(
                    bootstrap_servers=self.bootstrap_servers,
                    value_serializer=_json_serializer,
                    retries=3,
                    linger_ms=5,
                )
            except Exception as e:
                last_err = e
                time.sleep(backoff_sec)
        raise last_err

    def make_consumer(self, topic: str, group_id: str, auto_offset_reset: str = "latest",
                      retries: int = 20, backoff_sec: float = 1.0) -> KafkaConsumer:
        last_err = None
        for i in range(max(1, retries)):
            try:
                return KafkaConsumer(
                    topic,
                    bootstrap_servers=self.bootstrap_servers,
                    value_deserializer=_json_deserializer,
                    group_id=group_id,
                    auto_offset_reset=auto_offset_reset,
                    enable_auto_commit=True,
                    consumer_timeout_ms=1000,
                    max_poll_records=32,
                )
            except Exception as e:
                last_err = e
                time.sleep(backoff_sec)
        raise last_err
