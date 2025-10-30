import os
import time
import base64
import io
import yaml
import numpy as np
import cv2

from kafka_utils import KafkaClient, FrameMessage, PredictionMessage
from models.inference import SlidingWindowInfer, preprocess_frame_bgr


def load_config(path: str = "config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    # Allow env override for Kafka bootstrap
    bs = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
    if bs:
        cfg.setdefault("kafka", {})
        cfg["kafka"]["bootstrap_servers"] = bs
    return cfg


def b64_to_bgr(img_b64: str):
    data = base64.b64decode(img_b64)
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return img


def main():
    cfg = load_config()
    kafka_cfg = cfg["kafka"]
    model_cfg = cfg["model"]

    client = KafkaClient(kafka_cfg["bootstrap_servers"]) 
    consumer = client.make_consumer(kafka_cfg["frames_topic"], group_id=kafka_cfg["group_infer"], auto_offset_reset="latest")
    producer = client.make_producer()

    infer = SlidingWindowInfer(
        weights_path=model_cfg["weights_path"],
        window_size=int(model_cfg.get("window_size", 16)),
        device=model_cfg.get("device", "auto"),
    )
    image_w, image_h = model_cfg.get("image_size", [160, 160])
    thr = float(model_cfg.get("thresholds", {}).get("fall_prob", 0.6))

    last_reload = 0.0
    print("[infer] Started. Waiting for frames...")
    while True:
        try:
            for msg in consumer:
                d = msg.value
                frame_msg = FrameMessage.from_dict(d)
                frame_bgr = b64_to_bgr(frame_msg.image_b64)
                if frame_bgr is None:
                    continue
                ten = preprocess_frame_bgr(frame_bgr, (image_w, image_h))
                prob_fall, prob_no_fall, _ = infer.step(frame_msg.video_id, ten)
                is_fall = prob_fall >= thr
                pred = PredictionMessage(
                    video_id=frame_msg.video_id,
                    frame_index=frame_msg.frame_index,
                    ts_ms=int(time.time() * 1000),
                    prob_fall=float(prob_fall),
                    prob_no_fall=float(prob_no_fall),
                    is_fall=bool(is_fall),
                )
                producer.send(kafka_cfg["predictions_topic"], pred.to_dict())
                # Periodic model reload
                now = time.time()
                if now - last_reload > 5.0:
                    infer.reload_if_needed()
                    last_reload = now
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[infer] Error: {e}")
            time.sleep(1)


if __name__ == "__main__":
    main()
