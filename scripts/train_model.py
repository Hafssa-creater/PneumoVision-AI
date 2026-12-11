
"""Script principal d'entraînement du CNN baseline."""

import argparse
import json
import random
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
import yaml
from torch import nn

from pneumovision.models.baseline import BaselineCNN
from pneumovision.training.train import run_epoch


# Racine du projet
ROOT = Path(__file__).resolve().parents[1]


def load_config():
    """Charger les hyperparamètres depuis le fichier YAML."""

    path = ROOT / "configs" / "train_baseline.yaml"

    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)


def set_seed(seed):
    """Contrôler les principales sources d'aléatoire."""

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_device():
    """Sélectionner le GPU CUDA si disponible, sinon le CPU."""

    return torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )


def fit(model, train_loader, val_loader, config,
        device, run_dir, epochs, provenance):
    """Coordonner les différentes époques d'entraînement."""

    # Fonction de perte pour les trois classes exclusives
    criterion = nn.CrossEntropyLoss()

    # Initialiser l'optimiseur une seule fois
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config["training"]["learning_rate"],
        weight_decay=config["training"]["weight_decay"]
    )

    # Historique des performances
    history = []

    # Initialiser la meilleure Loss de validation
    best_val_loss = float("inf")

    run_dir.mkdir(parents=True, exist_ok=True)

    # Boucle principale des époques
    for epoch in range(1, epochs + 1):

        print(f"\nEpoch {epoch}/{epochs}", flush=True)
        print("Entrainement en cours...", flush=True)

        # 1. Entraîner le CNN pendant une époque
        train_results = run_epoch(
            model,
            train_loader,
            criterion,
            device,
            optimizer=optimizer,
            expected_split="train"
        )

        print("Validation en cours...", flush=True)

        # 2. Évaluer le CNN sans modifier les poids
        val_results = run_epoch(
            model,
            val_loader,
            criterion,
            device,
            expected_split="val"
        )

        # Vérifier le parcours complet de la validation réelle
        if hasattr(val_loader, "dataset"):
            if val_results["samples"] != len(val_loader.dataset):
                raise RuntimeError("Validation non exhaustive")

        # 3. Enregistrer les résultats de l'époque
        history.append({
            "epoch": epoch,
            "train": train_results,
            "val": val_results
        })

        # 4. Afficher les performances
        print(f"Train Loss : {train_results['loss']:.4f}")
        print(f"Train Accuracy : {train_results['accuracy']:.2%}")
        print(f"Train Macro-F1 : {train_results['macro_f1']}")

        print(f"Val Loss : {val_results['loss']:.4f}")
        print(f"Val Accuracy : {val_results['accuracy']:.2%}")
        print(f"Val Macro-F1 : {val_results['macro_f1']}")

        # 5. Vérifier si le modèle s'est amélioré
        improved = val_results["loss"] < best_val_loss

        if improved:
            best_val_loss = val_results["loss"]

        # 6. Préparer le checkpoint
        checkpoint = {
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "best_val_loss": best_val_loss,
            "config": config,
            "provenance": provenance,
            "history": history
        }

        # Sauvegarder le dernier état du modèle
        torch.save(checkpoint, run_dir / "latest.pt")

        # Sauvegarder uniquement le meilleur état
        if improved:
            torch.save(checkpoint, run_dir / "best.pt")
            print("Meilleur modele sauvegarde.")

        # 7. Sauvegarder l'historique au format JSON
        with open(
            run_dir / "history.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                history, file,
                indent=4,
                allow_nan=False
            )

    print("\nEntrainement termine.")
    print("Meilleure Val Loss :", best_val_loss)

    return history


def main():
    """Initialiser et lancer le pipeline."""

    parser = argparse.ArgumentParser()

    # Le mode réel doit être demandé explicitement
    parser.add_argument("--real", action="store_true")

    # Référence de l'approbation du protocole et des accès
    parser.add_argument("--approval-ref", default=None)

    args = parser.parse_args()

    # Charger la configuration
    config = load_config()

    # Vérifier les choix supportés par cette première version
    if config["model"]["name"] != "cnn_baseline":
        raise ValueError("Architecture non supportee")

    if config["model"]["num_classes"] != 3:
        raise ValueError("Nombre de classes invalide")

    if config["training"]["optimizer"] != "AdamW":
        raise ValueError("Optimiseur non supporte")

    if config["training"]["loss"] != "cross_entropy":
        raise ValueError("Loss non supportee")

    if config["training"]["device"] != "auto":
        raise ValueError("Configuration device non supportee")

    if config["selection"] != {
        "metric": "val_loss",
        "direction": "min"
    }:
        raise ValueError("Critere de selection non supporte")

    # Initialiser l'aléatoire et le périphérique
    set_seed(config["training"]["seed"])
    device = get_device()

    print("Device :", device)

    # Créer notre CNN
    model = BaselineCNN(
        num_classes=config["model"]["num_classes"]
    ).to(device)

    # MODE 1 : test sur données synthétiques
    if not args.real:

        print("MODE TEST SYNTHETIQUE")

        # Créer un batch Train fictif
        train_loader = [(
            torch.randn(4, 3, 224, 224),
            torch.tensor([0, 1, 2, 1]),
            {"split": ["train"] * 4}
        )]

        # Créer un batch Validation distinct
        val_loader = [(
            torch.randn(4, 3, 224, 224),
            torch.tensor([0, 1, 2, 0]),
            {"split": ["val"] * 4}
        )]

        # Tester les sauvegardes dans un dossier temporaire
        with tempfile.TemporaryDirectory() as folder:

            run_dir = Path(folder)

            history = fit(
                model,
                train_loader,
                val_loader,
                config,
                device,
                run_dir,
                epochs=2,
                provenance={"mode": "synthetic"}
            )

            # Vérifier les fichiers générés
            assert (run_dir / "best.pt").is_file()
            assert (run_dir / "latest.pt").is_file()
            assert (run_dir / "history.json").is_file()
            assert len(history) == 2

            # Vérifier la sélection du meilleur checkpoint
            best = torch.load(
                run_dir / "best.pt",
                map_location="cpu",
                weights_only=True
            )

            expected = min(
                record["val"]["loss"]
                for record in history
            )

            assert best["best_val_loss"] == expected

        print("\nTEST PIPELINE REUSSI")
        return

    # MODE 2 : entraînement réel
    # À utiliser seulement après validation effective
    # des droits, du protocole et de l'isolation des tests.

    if not args.approval_ref:
        parser.error("Reference d'approbation obligatoire")

    # Vérifier que le code utilisé est versionné
    status = subprocess.check_output(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        text=True
    ).strip()

    if status:
        raise RuntimeError("Le depot Git doit etre propre")

    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        text=True
    ).strip()

    # Importer uniquement le builder Train/Validation
    from scripts.data_ai import build_loaders

    loaders = build_loaders(
        mode=config["data"]["mode"],
        profile=config["data"]["profile"]
    )

    train_loader = loaders["train"]
    val_loader = loaders["val"]

    # Vérifier la cohérence avec le fichier YAML
    for loader in (train_loader, val_loader):

        if loader.batch_size != config["data"]["batch_size"]:
            raise ValueError("Batch size incompatible")

        if loader.drop_last:
            raise ValueError("Dernier batch ignore")

    print("Images Train :", len(train_loader.dataset))
    print("Images Val :", len(val_loader.dataset))

    # Créer un identifiant unique pour l'expérience
    run_id = datetime.now().strftime(
        "cnn_baseline_%Y%m%d_%H%M%S_%f"
    )

    run_dir = (
        ROOT / config["output"]["directory"] / run_id
    )

    # Informations de traçabilité initiales
    provenance = {
        "mode": "real",
        "commit": commit,
        "approval_ref": args.approval_ref,
        "torch_version": str(torch.__version__),
        "device": str(device),
        "data_profile": config["data"]["profile"]
    }

    # Lancer les époques configurées dans le YAML
    fit(
        model,
        train_loader,
        val_loader,
        config,
        device,
        run_dir,
        epochs=config["training"]["epochs"],
        provenance=provenance
    )

    print("Resultats disponibles dans :", run_dir)


if __name__ == "__main__":
    main()
