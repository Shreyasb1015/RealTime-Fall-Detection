import os
from typing import Tuple

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(ROOT, os.pardir))


def project_path(*parts: str) -> str:
    return os.path.join(PROJECT_ROOT, *parts)


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def data_paths() -> Tuple[str, str, str]:
    data_root = project_path("data")
    dataset_videos = project_path("data", "videos")
    user_videos = project_path("data", "user_videos")
    return data_root, dataset_videos, user_videos
