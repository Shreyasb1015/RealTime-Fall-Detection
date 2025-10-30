import os
import argparse
from typing import Tuple

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from tqdm import tqdm

from .dataset import VideoSequenceDataset
from .model import CNNLSTM, load_device


def train(data_root: str, weights_out: str, image_size: Tuple[int, int], seq_len: int = 16,
          epochs: int = 3, batch_size: int = 4, lr: float = 1e-4, num_workers: int = 2,
          device_str: str = "auto", fine_tune: bool = True):
    device = load_device(device_str)
    ds = VideoSequenceDataset(data_root, seq_len=seq_len, image_size=image_size)
    if len(ds) == 0:
        raise RuntimeError(f"No videos found under {data_root}. Expected structure: {data_root}/(fall|no_fall)/*.mp4")

    val_sz = max(1, int(0.1 * len(ds)))
    train_sz = len(ds) - val_sz
    train_ds, val_ds = random_split(ds, [train_sz, val_sz])

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=num_workers)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers)

    model = CNNLSTM(fine_tune=fine_tune).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    best_val = float("inf")
    os.makedirs(os.path.dirname(weights_out), exist_ok=True)

    for epoch in range(1, epochs + 1):
        model.train()
        pbar = tqdm(train_loader, desc=f"Epoch {epoch}/{epochs} [train]")
        running = 0.0
        for clips, labels in pbar:
            clips = clips.to(device)  # [B,T,C,H,W]
            labels = labels.to(device)
            logits = model(clips)
            loss = criterion(logits, labels)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            running += loss.item() * clips.size(0)
            pbar.set_postfix(loss=f"{loss.item():.4f}")

        # validation
        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for clips, labels in tqdm(val_loader, desc=f"Epoch {epoch}/{epochs} [val]"):
                clips = clips.to(device)
                labels = labels.to(device)
                logits = model(clips)
                loss = criterion(logits, labels)
                val_loss += loss.item() * clips.size(0)
        val_loss /= len(val_ds)
        if val_loss < best_val:
            best_val = val_loss
            torch.save(model.state_dict(), weights_out)

    print(f"Training complete. Best val loss: {best_val:.4f}. Weights -> {weights_out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_root", default=os.path.join("data", "videos"))
    ap.add_argument("--weights_out", default=os.path.join("models", "weights", "latest.pt"))
    ap.add_argument("--seq_len", type=int, default=16)
    ap.add_argument("--image_w", type=int, default=160)
    ap.add_argument("--image_h", type=int, default=160)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch_size", type=int, default=4)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--num_workers", type=int, default=2)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--fine_tune", type=int, default=1, help="1 to fine-tune CNN backbone, 0 to freeze")
    args = ap.parse_args()

    train(
        data_root=args.data_root,
        weights_out=args.weights_out,
        image_size=(args.image_w, args.image_h),
        seq_len=args.seq_len,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        num_workers=args.num_workers,
        device_str=args.device,
        fine_tune=bool(args.fine_tune),
    )


if __name__ == "__main__":
    main()
