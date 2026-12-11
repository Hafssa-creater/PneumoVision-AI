"""Exploration du jeu de données réel (train/val) : classes, sources, un lot d'images."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
import pyarrow.parquet as pq
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scripts.data_ai import build_loaders

GOLD = ROOT / "data" / "gold" / "academic_local_real_v1"
OUT = ROOT / "data" / "tmp"   # dans data/ : ignoré par Git (images médicales privées)

# 1) Classes et sources : lecture des manifestes, sans lire les images
for split in ("train", "val"):
    df = pq.read_table(GOLD / f"{split}.parquet").to_pandas()
    print(f"\n=== {split} : {len(df)} images")
    print(pd.crosstab(df["source"], df["harmonized_label"], margins=True))
    print((df["harmonized_label"].value_counts(normalize=True).sort_index() * 100).round(1))

# 2) Un lot réel : forme, valeurs et images
loaders = build_loaders(mode="real", profile="academic_local_real_v1")
X, y, meta = next(iter(loaders["train"]))
print("\nX :", tuple(X.shape), X.dtype, "| y :", y.tolist())
print(f"valeurs : min={X.min():.2f} max={X.max():.2f} moyenne={X.mean():.2f} écart-type={X.std():.2f}")

# 3) Dé-normaliser (inverse de la normalisation ImageNet) pour afficher
mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
img = (X * std + mean).clamp(0, 1)

fig, axes = plt.subplots(1, 4, figsize=(14, 4))
for i, ax in enumerate(axes):
    ax.imshow(img[i, 0], cmap="gray")
    ax.set_title(f"classe {int(y[i])}")
    ax.axis("off")
OUT.mkdir(exist_ok=True)
fig.savefig(OUT / "explore_batch.png", dpi=100, bbox_inches="tight")
print("\nFigure enregistrée :", OUT / "explore_batch.png")