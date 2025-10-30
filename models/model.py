from typing import Tuple
import torch
import torch.nn as nn
import torchvision.models as models


class CNNLSTM(nn.Module):
    """
    Lightweight CNN (MobileNetV2 features) + LSTM head for sequence classification.
    Input: B x T x C x H x W (T frames per clip)
    Output: logits per class (fall, no_fall)
    """
    def __init__(self, num_classes: int = 2, hidden_size: int = 128, fine_tune: bool = True):
        super().__init__()
        base = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
        self.feature_extractor = base.features
        self.pool = nn.AdaptiveAvgPool2d((1, 1))
        self.feat_dim = 1280
        self.lstm = nn.LSTM(input_size=self.feat_dim, hidden_size=hidden_size, num_layers=1, batch_first=True)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_size, 64),
            nn.ReLU(inplace=True),
            nn.Linear(64, num_classes)
        )

        # Control fine-tuning of CNN backbone
        for p in self.feature_extractor.parameters():
            p.requires_grad = bool(fine_tune)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: B x T x C x H x W
        b, t, c, h, w = x.shape
        x = x.view(b * t, c, h, w)
        feats = self.feature_extractor(x)
        feats = self.pool(feats).view(b * t, self.feat_dim)
        feats = feats.view(b, t, self.feat_dim)
        lstm_out, _ = self.lstm(feats)
        last = lstm_out[:, -1, :]
        logits = self.classifier(last)
        return logits


def load_device(device_str: str = "auto") -> torch.device:
    if device_str == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device_str)
