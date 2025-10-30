import os
import time
from collections import defaultdict, deque
from typing import Dict, List, Tuple

import cv2
import numpy as np
import torch

from .model import CNNLSTM, load_device


def preprocess_frame_bgr(frame_bgr: np.ndarray, size: Tuple[int, int]) -> torch.Tensor:
    w, h = size
    img = cv2.resize(frame_bgr, (w, h))
    # Use cvtColor to avoid negative stride arrays from slicing like [:, :, ::-1]
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    # Ensure contiguous positive-stride memory before torch.from_numpy
    img = np.ascontiguousarray(img)
    ten = torch.from_numpy(img).permute(2, 0, 1).float() / 255.0
    return ten  # [C,H,W]


class SlidingWindowInfer:
    def __init__(self, weights_path: str, window_size: int = 16, device: str = "auto"):
        self.weights_path = weights_path
        self.window_size = window_size
        self.device = load_device(device)
        self.model = CNNLSTM().to(self.device).eval()
        self._last_loaded_mtime = 0.0
        self.reload_if_needed(force=True)
        self.buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=self.window_size))

    def reload_if_needed(self, force: bool = False):
        if not os.path.exists(self.weights_path):
            # No weights yet; keep randomly initialized model (works for pipeline tests)
            return
        mtime = os.path.getmtime(self.weights_path)
        if force or mtime > self._last_loaded_mtime:
            state = torch.load(self.weights_path, map_location=self.device)
            self.model.load_state_dict(state)
            self._last_loaded_mtime = mtime

    @torch.no_grad()
    def step(self, video_id: str, frame_tensor_chw: torch.Tensor) -> Tuple[float, float, bool]:
        buf = self.buffers[video_id]
        buf.append(frame_tensor_chw)
        if len(buf) < self.window_size:
            # not enough frames yet; return neutral probs
            return 0.5, 0.5, False
        clip = torch.stack(list(buf), dim=0)  # [T,C,H,W]
        clip = clip.unsqueeze(0).to(self.device)  # [1,T,C,H,W]
        logits = self.model(clip)
        probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()
        prob_fall = float(probs[1])
        prob_no_fall = float(probs[0])
        is_fall = prob_fall >= 0.6
        return prob_fall, prob_no_fall, is_fall
