import argparse
import os
import time
import yaml
import cv2

from kafka_utils import KafkaClient, FrameMessage
from utils.video_io import read_video_meta, encode_jpeg, resize_frame


def load_config(path: str = "config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    bs = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
    if bs:
        cfg.setdefault("kafka", {})
        cfg["kafka"]["bootstrap_servers"] = bs
    return cfg


def stream_video(video_path: str, video_id: str, image_w: int, image_h: int, bootstrap_servers: str,
                 frames_topic: str, fps_override: float | None = None):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    if fps_override:
        fps = fps_override
    delay = 1.0 / max(fps, 1e-3)

    client = KafkaClient(bootstrap_servers)
    producer = client.make_producer()

    idx = 0
    print(f"[producer] Streaming {video_path} as {video_id} at ~{fps:.2f} fps")
    last = time.time()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if (image_w and image_h):
                frame = resize_frame(frame, image_w, image_h)
            jpg = encode_jpeg(frame, quality=80)
            msg = FrameMessage.from_image(video_id, idx, jpg, fps=fps, width=width, height=height)
            producer.send(frames_topic, msg.to_dict())
            idx += 1
            # throttle to approximate real-time
            now = time.time()
            sleep_for = delay - (now - last)
            if sleep_for > 0:
                time.sleep(sleep_for)
            last = time.time()
    finally:
        cap.release()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--video_id", default=None)
    ap.add_argument("--image_w", type=int, default=160)
    ap.add_argument("--image_h", type=int, default=160)
    ap.add_argument("--fps", type=float, default=None)
    args = ap.parse_args()

    cfg = load_config()
    kafka_cfg = cfg["kafka"]

    video_id = args.video_id or os.path.splitext(os.path.basename(args.video))[0]
    stream_video(
        video_path=args.video,
        video_id=video_id,
        image_w=args.image_w,
        image_h=args.image_h,
        bootstrap_servers=kafka_cfg["bootstrap_servers"],
        frames_topic=kafka_cfg["frames_topic"],
        fps_override=args.fps,
    )


if __name__ == "__main__":
    main()
