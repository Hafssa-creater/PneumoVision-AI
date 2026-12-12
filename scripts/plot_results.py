
"""Visualisation des résultats d'entraînement de PneumoVision AI."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot_results(run_dir):
    """Générer les figures d'une expérience."""

    run_dir = Path(run_dir)

    # Charger les métriques déjà calculées
    with open(
        run_dir / "history.json",
        encoding="utf-8"
    ) as file:
        history = json.load(file)

    # Créer le dossier de sauvegarde des figures
    output_dir = run_dir / "figures"
    output_dir.mkdir(exist_ok=True)

    # Récupérer les numéros des époques
    epochs = [r["epoch"] for r in history]

    # Sélectionner la meilleure époque
    best = min(
        history,
        key=lambda r: r["val"]["loss"]
    )

    # Noms courts des classes
    classes = [
        "Absence d'anomalie\nannotée",
        "Opacité\ncible",
        "Autres\nanomalies annotées"
    ]

    # ==================================================
    # 1. COURBES D'APPRENTISSAGE
    # ==================================================

    metrics = {
        "loss": "Loss",
        "accuracy": "Accuracy",
        "macro_f1": "Macro-F1"
    }

    for key, title in metrics.items():

        # Extraire les valeurs Train et Validation
        train = [r["train"][key] for r in history]
        val = [r["val"][key] for r in history]

        plt.figure(figsize=(8, 5))

        plt.plot(
            epochs, train,
            marker="o",
            label="Train"
        )

        plt.plot(
            epochs, val,
            marker="s",
            label="Validation"
        )

        # Indiquer l'époque du meilleur checkpoint
        plt.axvline(
            best["epoch"],
            linestyle="--",
            color="gray",
            label="Meilleure époque"
        )

        plt.title(f"Évolution de {title}")
        plt.xlabel("Époque")
        plt.ylabel(title)
        plt.xticks(epochs)
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()

        # Sauvegarder la figure
        plt.savefig(
            output_dir / f"{key}.png",
            dpi=300
        )

    # ==================================================
    # 2. MATRICE DE CONFUSION
    # ==================================================

    matrix = np.array(
        best["val"]["confusion_matrix"]
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    image = ax.imshow(matrix, cmap="Blues")
    fig.colorbar(image, ax=ax)

    # Afficher les effectifs dans chaque cellule
    for i in range(3):
        for j in range(3):

            ax.text(
                j, i,
                str(matrix[i, j]),
                ha="center",
                va="center",
                fontsize=13,
                color=(
                    "white"
                    if matrix[i, j] > matrix.max() / 2
                    else "black"
                )
            )

    ax.set_xticks(range(3))
    ax.set_yticks(range(3))

    ax.set_xticklabels(classes)
    ax.set_yticklabels(classes)

    ax.set_xlabel("Classe prédite")
    ax.set_ylabel("Classe réelle")

    ax.set_title(
        f"Matrice de confusion - Validation\n"
        f"Époque {best['epoch']}"
    )

    fig.tight_layout()

    fig.savefig(
        output_dir / "confusion_matrix.png",
        dpi=300
    )

    # ==================================================
    # 3. PERFORMANCES PAR CLASSE
    # ==================================================

    per_class = best["val"]["per_class"]

    x = np.arange(3)
    width = 0.25

    plt.figure(figsize=(9, 5))

    for i, metric in enumerate(
        ["precision", "recall", "f1"]
    ):

        values = [
            per_class[str(c)][metric]
            for c in range(3)
        ]

        # Les métriques indéfinies restent absentes
        values = [
            v if v is not None else np.nan
            for v in values
        ]

        bars = plt.bar(
            x + (i - 1) * width,
            values,
            width,
            label=metric.capitalize()
        )

        plt.bar_label(bars, fmt="%.2f")

    plt.xticks(x, classes)
    plt.ylim(0, 1.1)
    plt.ylabel("Score")
    plt.title("Performances par classe - Validation")
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        output_dir / "per_class_metrics.png",
        dpi=300
    )

    # ==================================================
    # 4. AFFICHAGE DES FIGURES
    # ==================================================

    print("Figures disponibles dans :", output_dir)

    plt.show()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    # Recevoir le dossier de l'expérience
    parser.add_argument("--run-dir", required=True)

    args = parser.parse_args()

    plot_results(args.run_dir)
