"""CNN baseline : 3 blocs Conv-ReLU-MaxPool, pooling global, tête à 3 logits.

Entrée  : [B, 3, 224, 224]  (images prétraitées par le pipeline de données)
Sortie  : [B, 3]            (logits : un score brut par classe 0 / 1 / 2)
"""
import torch
from torch import nn


def conv_block(in_channels: int, out_channels: int) -> nn.Sequential:
    """Un bloc : convolution 3x3 (taille conservée), ReLU, MaxPool 2x2 (taille divisée par 2)."""
    return nn.Sequential(
        nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(kernel_size=2),
    )


class BaselineCNN(nn.Module):
    def __init__(self, num_classes: int = 3):
        super().__init__()
        self.features = nn.Sequential(
            conv_block(3, 16),    # [B,  3, 224, 224] -> [B, 16, 112, 112]
            conv_block(16, 32),   # [B, 16, 112, 112] -> [B, 32,  56,  56]
            conv_block(32, 64),   # [B, 32,  56,  56] -> [B, 64,  28,  28]
        )
        self.pool = nn.AdaptiveAvgPool2d(1)           # [B, 64, 28, 28] -> [B, 64, 1, 1]
        self.classifier = nn.Linear(64, num_classes)  # [B, 64] -> [B, 3]

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        x = self.pool(x)
        x = torch.flatten(x, start_dim=1)
        return self.classifier(x)


if __name__ == "__main__":
    # Test rapide : forme de la sortie et nombre de paramètres
    model = BaselineCNN()
    x = torch.randn(4, 3, 224, 224)
    out = model(x)
    n_params = sum(p.numel() for p in model.parameters())
    print("entrée :", tuple(x.shape), "| sortie :", tuple(out.shape))
    print("paramètres :", n_params)