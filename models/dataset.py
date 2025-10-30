import os
from typing import List, Tuple
import random
import cv2
import torch
from torch.utils.data import Dataset
import numpy as np


LABEL_DIRS = {
    "fall": 1,
    "no_fall": 0,
}


class VideoSequenceDataset(Dataset):
    def __init__(self, root_dir: str, seq_len: int = 16, image_size: Tuple[int, int] = (160, 160)):
        self.samples: List[Tuple[str, int]] = []
        self.seq_len = seq_len
        self.w, self.h = image_size

        for label_name, label in LABEL_DIRS.items():
            cls_dir = os.path.join(root_dir, label_name)
            if not os.path.isdir(cls_dir):
                continue
            for fn in os.listdir(cls_dir):
                if fn.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
                    path = os.path.join(cls_dir, fn)
                    if self._is_valid_video(path):
                        self.samples.append((path, label))
        random.shuffle(self.samples)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx: int):
        path, label = self.samples[idx]
        frames = self._read_uniform_clip(path, self.seq_len, (self.w, self.h))
        # to tensor [C,T,H,W] or [T,C,H,W]? We'll use [T,C,H,W] then batch to [B,T,C,H,W]
        frames = torch.from_numpy(frames).permute(0, 3, 1, 2).float() / 255.0
        return frames, torch.tensor(label, dtype=torch.long)

    @staticmethod
    def _read_uniform_clip(path: str, seq_len: int, size: Tuple[int, int]) -> np.ndarray:
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            # return zeros to avoid crashing; caller can train anyway
            return np.zeros((seq_len, size[1], size[0], 3), dtype=np.uint8)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total <= 0:
            total = seq_len
        idxs = np.linspace(0, max(total - 1, 0), num=seq_len, dtype=np.int32)
        idx_set = set(idxs.tolist())
        frames = []
        cur = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if cur in idx_set:
                try:
                    frame = cv2.resize(frame, size)
                except Exception:
                    frame = np.zeros((size[1], size[0], 3), dtype=np.uint8)
                frames.append(frame)
            cur += 1
            if len(frames) >= seq_len:
                break
        cap.release()
        # pad if needed
        while len(frames) < seq_len:
            frames.append(frames[-1] if frames else np.zeros((size[1], size[0], 3), dtype=np.uint8))
        return np.stack(frames, axis=0)

    @staticmethod
    def _is_valid_video(path: str) -> bool:
        try:
            cap = cv2.VideoCapture(path)
            if not cap.isOpened():
                return False
            # Try to read a couple frames
            for _ in range(2):
                ok, _ = cap.read()
                if not ok:
                    cap.release()
                    return False
            cap.release()
            return True
        except Exception:
            return False
