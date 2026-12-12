"""Figures du protocole R02, a partir des rapports JSON deja mesures."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Sauvegarder les figures sans ouvrir de fenetres.
import matplotlib.pyplot as plt
import numpy as np


MODELS = {
    "baseline": "CNN baseline",
    "transfer_learning": "Transfer Learning",
    "fine_tuning": "Fine-tuning",
}
SPLITS = {
    "val": "Validation",
    "test_internal": "Test interne",
    "test_external": "Test externe",
}
CLASSES = ["0", "1", "2"]
METRICS = {
    "accuracy": "Accuracy",
    "macro_f1": "Macro-F1",
    "roc_auc_ovr_macro": "ROC-AUC macro",
}


def load_reports(val_dir, final_dir):
    """Lire uniquement les rapports agreges; aucun modele ni DataLoader."""
    val = json.loads((val_dir / "metrics.json").read_text(encoding="utf-8"))
    final = json.loads((final_dir / "metrics.json").read_text(encoding="utf-8"))
    if val["split"] != "val" or val["protocol_id"] != final["protocol_id"]:
        raise ValueError("Rapports incompatibles")
    if final["selected_model"] != "fine_tuning":
        raise ValueError("Selection gelee incompatible")
    if set(val["models"]) != set(MODELS) or set(final["models"]) != set(MODELS):
        raise ValueError("Liste des modeles incompatible")

    results = {split: {} for split in SPLITS}
    for name in MODELS:
        v, f = val["models"][name], final["models"][name]
        # Les trois partitions doivent utiliser exactement les memes poids.
        if any(v[key] != f[key] for key in ("checkpoint_sha256", "epoch")):
            raise ValueError(f"Checkpoint incompatible : {name}")
        entries = {"val": v["metrics"], **f["metrics"]}
        if set(entries) != set(SPLITS):
            raise ValueError("Partitions manquantes ou inattendues")
        for split, entry in entries.items():
            if entry["split"] != split:
                raise ValueError("Partition incorrecte")
            result = entry["aggregate"]
            matrix = np.asarray(result["confusion_matrix"])
            if matrix.shape != (3, 3) or (matrix < 0).any() or matrix.sum() != result["samples"]:
                raise ValueError("Matrice de confusion incoherente")
            if not np.isclose(np.trace(matrix) / matrix.sum(), result["accuracy"]):
                raise ValueError("Accuracy incoherente")
            results[split][name] = result
    # Tous les modeles doivent etre compares sur les memes effectifs par classe.
    for split, entries in results.items():
        supports = [np.asarray(m["confusion_matrix"]).sum(axis=1).tolist() for m in entries.values()]
        if any(s != supports[0] for s in supports):
            raise ValueError(f"Supports incompatibles : {split}")
    return results


def save(fig, output, name):
    """Enregistrer une figure PNG a 300 DPI puis liberer la memoire."""
    path = output / f"{name}.png"
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(path.name, ": OK")


def plot_roc(entries, split, output):
    """Comparer les vraies courbes ROC OvR des trois modeles par classe."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained")
    for c, ax in zip(CLASSES, axes):
        ax.plot([0, 1], [0, 1], "--", color="gray", label="AUC = 0,5")
        for name, label in MODELS.items():
            result = entries[name]
            curve = result["roc_curves"][c]
            auc = result["per_class"][c]["roc_auc_ovr"]
            # Une classe sans positifs ou negatifs n'a pas de ROC definie.
            if curve is None and auc is None:
                ax.plot([], [], label=f"{label} : non definie")
                continue
            if curve is None or auc is None:
                raise ValueError("ROC/AUC incoherentes")
            ax.plot(curve["fpr"], curve["tpr"], label=f"{label} ({auc:.3f})")
        ax.set(title=f"Classe {c} vs reste", xlabel="Taux de faux positifs", ylabel="Taux de vrais positifs", xlim=(0, 1), ylim=(0, 1.03))
        ax.legend(fontsize=8, loc="lower right")
        ax.grid(alpha=.2)
    fig.suptitle(f"Courbes ROC OvR — {SPLITS[split]}")
    save(fig, output, f"{split}_roc")


def plot_confusions(entries, split, output, normalized=False):
    """Afficher les effectifs ou les proportions par classe reelle."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), layout="constrained")
    vmax = 1 if normalized else max(np.max(r["confusion_matrix"]) for r in entries.values())
    for (name, label), ax in zip(MODELS.items(), axes):
        matrix = np.asarray(entries[name]["confusion_matrix"])
        if normalized:
            supports = matrix.sum(axis=1, keepdims=True)
            values = np.divide(matrix, supports, out=np.zeros_like(matrix, dtype=float), where=supports != 0)
        else:
            values = matrix
        image = ax.imshow(values, cmap="Blues", vmin=0, vmax=vmax)
        for i in range(3):
            for j in range(3):
                if normalized and supports[i, 0] == 0:
                    text = "N/A"
                else:
                    text = f"{values[i, j]:.1%}" if normalized else str(matrix[i, j])
                ax.text(j, i, text, ha="center", va="center", color="white" if values[i, j] > vmax / 2 else "black")
        ax.set(title=label, xlabel="Classe predite", ylabel="Classe reelle", xticks=range(3), yticks=range(3))
    fig.colorbar(image, ax=axes, shrink=.72)
    suffix = "normalized" if normalized else "counts"
    fig.suptitle(f"Matrices de confusion — {SPLITS[split]} ({'proportions par ligne' if normalized else 'effectifs'})")
    save(fig, output, f"{split}_confusion_{suffix}")


def plot_comparison(results, output, target_recall=False):
    """Comparer les trois partitions pour chaque modele, sans resélection."""
    metrics = {"recall": "Recall classe 1"} if target_recall else METRICS
    fig, axes = plt.subplots(1, len(metrics), figsize=(6 * len(metrics), 5), squeeze=False, layout="constrained")
    x = np.arange(len(MODELS))
    width = .25
    for ax, (key, title) in zip(axes[0], metrics.items()):
        for i, (split, split_label) in enumerate(SPLITS.items()):
            values = []
            for model in MODELS:
                r = results[split][model]
                value = r["per_class"]["1"][key] if target_recall else r[key]
                values.append(value)
            # Ne pas remplacer une metrique indefinie par un faux zero.
            bars = ax.bar(x + (i - 1) * width, [np.nan if v is None else 100 * v for v in values], width, label=split_label)
            for bar, value in zip(bars, values):
                ax.text(bar.get_x() + bar.get_width()/2, 1 if value is None else 100*value+1, "N/A" if value is None else f"{100*value:.1f}", ha="center", va="bottom", fontsize=8)
        ax.set(title=title, ylabel="Pourcentage (%)", ylim=(0, 108), xticks=x, xticklabels=["CNN", "Transfer", "Fine-tuning"])
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=.2)
    save(fig, output, "target_recall_comparison" if target_recall else "global_comparison")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation-dir", type=Path, required=True)
    parser.add_argument("--final-dir", type=Path, required=True)
    args = parser.parse_args()
    results = load_reports(args.validation_dir, args.final_dir)
    output = args.final_dir / "figures"
    output.mkdir(exist_ok=True)
    for split, entries in results.items():
        plot_roc(entries, split, output)
        plot_confusions(entries, split, output)
        plot_confusions(entries, split, output, normalized=True)
    plot_comparison(results, output)
    plot_comparison(results, output, target_recall=True)
    print("\n11 FIGURES GENEREES")
    print("Dossier :", output.resolve())


if __name__ == "__main__":
    main()
