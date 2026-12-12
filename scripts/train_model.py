
"""Entraînement du CNN baseline et de DenseNet121."""

import argparse
import hashlib
import json
import os
import platform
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


# ==========================================================
# 1. CONFIGURATION DU PROJET
# ==========================================================

ROOT = Path(__file__).resolve().parents[1]

# Configurations disponibles
CONFIGS = {
    "baseline": "train_baseline.yaml",
    "densenet": "train_densenet.yaml"
}

# Empreinte complète des poids ImageNet téléchargés
IMAGENET_SHA256 = (
    "a639ec97d7c33b07ae66f0b5fb7d0192"
    "f95a3b11b7576c66c0126c2a727c4395"
)


def load_config(model_name):
    """Charger la configuration correspondant au modèle."""

    path = ROOT / "configs" / CONFIGS[model_name]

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
    """Sélectionner automatiquement le CPU ou le GPU."""

    return torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )


def file_sha256(path):
    """Calculer l'empreinte SHA-256 d'un fichier."""

    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(block)

    return digest.hexdigest()


# ==========================================================
# 2. CONSTRUCTION DU MODELE
# ==========================================================

def build_model(config, real=False):
    """Construire le modèle sélectionné dans le YAML."""

    model_config = config["model"]

    name = model_config["name"]
    num_classes = model_config["num_classes"]

    provenance = {}
    weights_path = None

    # ------------------------------------------------------
    # A. CNN BASELINE
    # ------------------------------------------------------

    if name == "cnn_baseline":

        model = BaselineCNN(
            num_classes=num_classes
        )

        provenance["initialization"] = "random"

    # ------------------------------------------------------
    # B. DENSENET121
    # ------------------------------------------------------

    elif name == "densenet121":

        import torchvision

        from torchvision.models import DenseNet121_Weights
        from pneumovision.models.densenet import (
            DenseNet121Classifier
        )

        if model_config["phase"] != "feature_extraction":
            raise ValueError("Phase non supportee")

        if model_config["weights"] != "IMAGENET1K_V1":
            raise ValueError("Version des poids non supportee")

        # Aucun téléchargement pour les tests synthétiques
        weights = None

        if real:

            # Sélection explicite des poids préentraînés
            weights = DenseNet121_Weights.IMAGENET1K_V1

            # Localiser les poids déjà téléchargés
            weights_path = (
                Path(torch.hub.get_dir())
                / "checkpoints"
                / "densenet121-a639ec97.pth"
            )

            if not weights_path.is_file():
                raise FileNotFoundError(
                    "Poids ImageNet absents du cache"
                )

            # Vérifier les poids avant leur chargement
            digest = file_sha256(weights_path)

            if digest != IMAGENET_SHA256:
                raise RuntimeError(
                    "Empreinte des poids ImageNet invalide"
                )

            # Enregistrer la provenance du préentraînement
            provenance.update({
                "initialization": "imagenet",
                "weights": weights.name,
                "weights_url": weights.url,
                "weights_sha256": digest
            })

        else:
            provenance["initialization"] = "random_synthetic"

        # Construire DenseNet et remplacer son classificateur
        model = DenseNet121Classifier(
            num_classes=num_classes,
            weights=weights
        )

        provenance.update({
            "torchvision_version": torchvision.__version__,
            "phase": "feature_extraction",
            "backbone_frozen": True,
            "batchnorm_frozen": True
        })

    else:

        raise ValueError(
            f"Architecture non supportee : {name}"
        )

    return model, provenance, weights_path


# ==========================================================
# 3. ORCHESTRATION DE L'ENTRAINEMENT
# ==========================================================

def fit(
    model,
    train_loader,
    val_loader,
    config,
    device,
    run_dir,
    epochs,
    provenance
):
    """Coordonner les époques d'entraînement."""

    # Fonction de perte pour les trois classes exclusives
    criterion = nn.CrossEntropyLoss()

    # Sélectionner uniquement les paramètres entraînables
    trainable_params = [
        p for p in model.parameters()
        if p.requires_grad
    ]

    if not trainable_params:
        raise RuntimeError("Aucun parametre entrainable")

    # Initialiser l'optimiseur une seule fois
    optimizer = torch.optim.AdamW(
        trainable_params,
        lr=config["training"]["learning_rate"],
        weight_decay=config["training"]["weight_decay"]
    )

    history = []

    best_val_loss = float("inf")
    best_epoch = None

    run_dir.mkdir(parents=True, exist_ok=True)

    # Boucle principale des époques
    for epoch in range(1, epochs + 1):

        print("\n" + "=" * 50)
        print(f"Epoch {epoch}/{epochs}", flush=True)
        print("=" * 50)

        # --------------------------------------------------
        # A. ENTRAINEMENT
        # --------------------------------------------------

        print("Entrainement en cours...", flush=True)

        train_results = run_epoch(
            model,
            train_loader,
            criterion,
            device,
            optimizer=optimizer,
            expected_split="train"
        )

        # Vérifier que toutes les images ont été traitées
        if hasattr(train_loader, "dataset"):

            if train_results["samples"] != len(
                train_loader.dataset
            ):
                raise RuntimeError(
                    "Entrainement non exhaustif"
                )

        # --------------------------------------------------
        # B. VALIDATION
        # --------------------------------------------------

        print("Validation en cours...", flush=True)

        val_results = run_epoch(
            model,
            val_loader,
            criterion,
            device,
            expected_split="val"
        )

        if hasattr(val_loader, "dataset"):

            if val_results["samples"] != len(
                val_loader.dataset
            ):
                raise RuntimeError(
                    "Validation non exhaustive"
                )

        # --------------------------------------------------
        # C. HISTORIQUE ET AFFICHAGE
        # --------------------------------------------------

        history.append({
            "epoch": epoch,
            "train": train_results,
            "val": val_results
        })

        # Afficher les performances des deux partitions
        for name, results in [
            ("Train", train_results),
            ("Val", val_results)
        ]:

            print(f"\n--- {name.upper()} ---")

            print(
                f"{name} Loss : {results['loss']:.4f}"
            )

            print(
                f"{name} Accuracy : "
                f"{results['accuracy']:.2%}"
            )

            print(
                f"{name} Macro-F1 : "
                f"{results['macro_f1']}"
            )

            print(
                f"Images {name} :",
                results["samples"]
            )

        # --------------------------------------------------
        # D. SELECTION DU MEILLEUR MODELE
        # --------------------------------------------------

        improved = val_results["loss"] < best_val_loss

        if improved:

            best_val_loss = val_results["loss"]
            best_epoch = epoch

        # --------------------------------------------------
        # E. SAUVEGARDE DES CHECKPOINTS
        # --------------------------------------------------

        checkpoint = {
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "best_val_loss": best_val_loss,
            "best_epoch": best_epoch,
            "config": config,
            "provenance": provenance,
            "history": history
        }

        # Sauvegarder le dernier état
        torch.save(
            checkpoint,
            run_dir / "latest.pt"
        )

        # Sauvegarder le meilleur état
        if improved:

            torch.save(
                checkpoint,
                run_dir / "best.pt"
            )

            print("\nMeilleur modele sauvegarde.")

        # Sauvegarder les métriques
        with open(
            run_dir / "history.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                history,
                file,
                indent=4,
                allow_nan=False
            )

    print("\n" + "=" * 50)
    print("ENTRAINEMENT TERMINE")
    print("=" * 50)

    print("Meilleure epoque :", best_epoch)
    print("Meilleure Val Loss :", best_val_loss)

    return history


# ==========================================================
# 4. TEST SYNTHETIQUE
# ==========================================================

def test_pipeline(model, config, device):
    """Vérifier le pipeline sans utiliser les données réelles."""

    print("\nMODE TEST SYNTHETIQUE")

    # Simuler quatre images d'entraînement
    train_loader = [(
        torch.randn(4, 3, 224, 224),
        torch.tensor([0, 1, 2, 1]),
        {"split": ["train"] * 4}
    )]

    # Simuler quatre images de validation distinctes
    val_loader = [(
        torch.randn(4, 3, 224, 224),
        torch.tensor([0, 1, 2, 0]),
        {"split": ["val"] * 4}
    )]

    is_densenet = (
        config["model"]["name"] == "densenet121"
    )

    # Conserver les paramètres et buffers du backbone gelé
    if is_densenet:

        model.train()

        assert not model.network.features.training
        assert model.network.classifier.training

        frozen_before = {
            name: tensor.detach().clone()
            for name, tensor in
            model.network.features.state_dict().items()
        }

        classifier_before = (
            model.network.classifier.weight.detach().clone()
        )

    # Les checkpoints synthétiques sont temporaires
    with tempfile.TemporaryDirectory() as folder:

        run_dir = Path(folder)

        # Tester le calcul de l'empreinte SHA-256
        test_file = run_dir / "hash_test.txt"
        test_file.write_bytes(b"abc")

        assert file_sha256(test_file) == (
            "ba7816bf8f01cfea414140de5dae2223"
            "b00361a396177a9cb410ff61f20015ad"
        )

        # Exécuter deux époques synthétiques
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

        # Vérifier les résultats générés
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

        expected_best = min(
            history,
            key=lambda record: record["val"]["loss"]
        )

        assert (
            best["best_val_loss"]
            == expected_best["val"]["loss"]
        )

        assert (
            best["epoch"]
            == expected_best["epoch"]
        )

        # Vérifier le gel effectif de DenseNet121
        if is_densenet:

            frozen_after = (
                model.network.features.state_dict()
            )

            for name, tensor in frozen_before.items():

                assert torch.equal(
                    tensor,
                    frozen_after[name]
                ), f"Backbone modifie : {name}"

            # Vérifier que le classificateur a appris
            assert not torch.equal(
                classifier_before,
                model.network.classifier.weight
            )

            print("BACKBONE INCHANGE : OK")
            print("BATCH NORMALIZATION GELEE : OK")
            print("CLASSIFICATEUR MIS A JOUR : OK")

    print("\nTEST PIPELINE REUSSI")


# ==========================================================
# 5. FONCTION PRINCIPALE
# ==========================================================

def main():
    """Sélectionner et entraîner le modèle demandé."""

    parser = argparse.ArgumentParser()

    # Choisir l'architecture à entraîner
    parser.add_argument(
        "--model",
        choices=["baseline", "densenet"],
        default="baseline"
    )

    # Autoriser explicitement le mode réel
    parser.add_argument(
        "--real",
        action="store_true"
    )

    # Référence d'une approbation effective
    parser.add_argument(
        "--approval-ref",
        default=None
    )

    args = parser.parse_args()

    config = load_config(args.model)

    # ------------------------------------------------------
    # A. VERIFICATION DE LA CONFIGURATION
    # ------------------------------------------------------

    expected_model = {
        "baseline": "cnn_baseline",
        "densenet": "densenet121"
    }[args.model]

    if config["model"]["name"] != expected_model:
        raise ValueError("Architecture incompatible")

    if config["model"]["num_classes"] != 3:
        raise ValueError("Nombre de classes invalide")

    if config["training"]["optimizer"] != "AdamW":
        raise ValueError("Optimiseur non supporte")

    if config["training"]["loss"] != "cross_entropy":
        raise ValueError("Loss non supportee")

    if config["training"]["device"] != "auto":
        raise ValueError("Device non supporte")

    if config["training"]["epochs"] < 1:
        raise ValueError("Nombre d'epoques invalide")

    if config["selection"] != {
        "metric": "val_loss",
        "direction": "min"
    }:
        raise ValueError("Selection non supportee")

    # ------------------------------------------------------
    # B. CONDITIONS DU MODE REEL
    # ------------------------------------------------------

    if args.real:

        if not args.approval_ref or not args.approval_ref.strip():

            parser.error(
                "Reference d'approbation obligatoire"
            )

        if config["data"]["mode"] != "real":
            raise ValueError("Mode reel non configure")

        if config["data"]["profile"] != "academic_local_real_v1":
            raise ValueError("Profil non supporte")

        # Vérifier que le dépôt Git est propre
        status = subprocess.check_output(
            ["git", "status", "--porcelain"],
            cwd=ROOT,
            text=True
        ).strip()

        if status:
            raise RuntimeError(
                "Le depot Git doit etre propre"
            )

        # Identifier la version du code utilisée
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True
        ).strip()

    # ------------------------------------------------------
    # C. INITIALISATION DU MODELE
    # ------------------------------------------------------

    set_seed(config["training"]["seed"])

    device = get_device()

    model, model_provenance, weights_path = build_model(
        config,
        real=args.real
    )

    model = model.to(device)

    # Compter les paramètres
    total_parameters = sum(
        p.numel() for p in model.parameters()
    )

    trainable_parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print("Modele :", config["model"]["name"])
    print("Device :", device)
    print("Parametres totaux :", total_parameters)
    print("Parametres entrainables :", trainable_parameters)

    print(
        "Parametres geles :",
        total_parameters - trainable_parameters
    )

    if args.model == "densenet":

        assert total_parameters == 6956931
        assert trainable_parameters == 3075

    # ------------------------------------------------------
    # D. MODE SYNTHETIQUE
    # ------------------------------------------------------

    if not args.real:

        test_pipeline(model, config, device)

        return

    # ======================================================
    # 6. MODE REEL
    # ======================================================

    # Identifier les données locales
    data_root = Path(
        os.environ.get(
            "DATA_ROOT",
            str(ROOT / "data")
        )
    ).resolve()

    release_dir = (
        data_root
        / "gold"
        / config["data"]["profile"]
    )

    preprocess_path = (
        ROOT / "configs" / "preprocess.yaml"
    )

    # Fichiers nécessaires à la traçabilité
    source_files = {
        "release_sha256": release_dir / "release.json",
        "train_manifest_sha256": release_dir / "train.parquet",
        "val_manifest_sha256": release_dir / "val.parquet",
        "preprocess_config_sha256": preprocess_path
    }

    # Ajouter les poids ImageNet pour DenseNet
    if weights_path is not None:

        source_files["weights_sha256"] = weights_path

    # Calculer les empreintes avant l'entraînement
    data_hashes = {
        name: file_sha256(path)
        for name, path in source_files.items()
    }

    if weights_path is not None:

        if data_hashes["weights_sha256"] != IMAGENET_SHA256:
            raise RuntimeError("Poids ImageNet modifies")

    # ------------------------------------------------------
    # A. CHARGEMENT DES DATA LOADERS
    # ------------------------------------------------------

    from scripts.data_ai import build_loaders

    loaders = build_loaders(
        mode=config["data"]["mode"],
        profile=config["data"]["profile"],
        batch_size=config["data"]["batch_size"],
        data_root=data_root,
        preprocess_path=preprocess_path
    )

    # Les données de test ne doivent pas être accessibles
    # par cette interface d'entraînement
    if set(loaders) != {"train", "val"}:

        raise RuntimeError("Partitions inattendues")

    train_loader = loaders["train"]
    val_loader = loaders["val"]

    # Vérifier la configuration des DataLoaders
    for loader in (train_loader, val_loader):

        if loader.batch_size != config["data"]["batch_size"]:
            raise ValueError("Batch size incompatible")

        if loader.drop_last:
            raise ValueError("Dernier batch ignore")

    print("\nMODE ENTRAINEMENT REEL")

    print("Images Train :", len(train_loader.dataset))
    print("Images Val :", len(val_loader.dataset))

    print("Batches Train :", len(train_loader))
    print("Batches Val :", len(val_loader))

    print(
        "Nombre d'epoques :",
        config["training"]["epochs"]
    )

    # ------------------------------------------------------
    # B. DOSSIER DES RESULTATS
    # ------------------------------------------------------

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    run_id = (
        f"{config['model']['name']}_{timestamp}"
    )

    run_dir = (
        ROOT
        / config["output"]["directory"]
        / run_id
    )

    # ------------------------------------------------------
    # C. TRACABILITE
    # ------------------------------------------------------

    provenance = {
        "mode": "real",
        "run_id": run_id,
        "model": config["model"]["name"],
        "commit": commit,
        "approval_ref": args.approval_ref,
        "python_version": platform.python_version(),
        "torch_version": str(torch.__version__),
        "numpy_version": str(np.__version__),
        "platform": platform.platform(),
        "device": str(device),
        "seed": config["training"]["seed"],
        "data_profile": config["data"]["profile"],
        "train_samples": len(train_loader.dataset),
        "val_samples": len(val_loader.dataset),
        "total_parameters": total_parameters,
        "trainable_parameters": trainable_parameters,
        "created_at": datetime.now().astimezone().isoformat()
    }

    # Ajouter la provenance propre à l'architecture
    provenance.update(model_provenance)

    # Ajouter les empreintes des fichiers utilisés
    provenance.update(data_hashes)

    # ------------------------------------------------------
    # D. LANCEMENT DE L'ENTRAINEMENT
    # ------------------------------------------------------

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

    # Vérifier que les fichiers n'ont pas changé
    final_hashes = {
        name: file_sha256(path)
        for name, path in source_files.items()
    }

    if final_hashes != data_hashes:

        raise RuntimeError(
            "Fichiers modifies pendant l'experience. "
            "Resultats non validables."
        )

    print("\nResultats disponibles dans :", run_dir)


# ==========================================================
# 7. POINT D'ENTREE
# ==========================================================

if __name__ == "__main__":
    main()
