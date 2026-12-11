
"""Script principal d'entraînement du CNN baseline de PneumoVision AI."""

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

# Identifier le dossier racine du projet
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


# ==========================================================
# 2. TRAÇABILITÉ DES DONNÉES
# ==========================================================

def file_sha256(path):
    """Calculer l'empreinte SHA-256 d'un fichier."""

    # Initialiser le calcul de l'empreinte
    digest = hashlib.sha256()

    # Lire progressivement le fichier pour économiser la mémoire
    with open(path, "rb") as file:

        for block in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(block)

    return digest.hexdigest()


# ==========================================================
# 3. ORCHESTRATION DE L'ENTRAÎNEMENT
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
    """Coordonner les différentes époques d'entraînement."""

    # Fonction de perte non pondérée pour les trois classes
    criterion = nn.CrossEntropyLoss()

    # Initialiser l'optimiseur une seule fois
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config["training"]["learning_rate"],
        weight_decay=config["training"]["weight_decay"]
    )

    # Historique des performances
    history = []

    # Initialiser le critère de sélection du meilleur modèle
    best_val_loss = float("inf")
    best_epoch = None

    # Créer le dossier des résultats
    run_dir.mkdir(parents=True, exist_ok=True)

    # Boucle principale des époques
    for epoch in range(1, epochs + 1):

        print("\n" + "=" * 50)
        print(f"Epoch {epoch}/{epochs}", flush=True)
        print("=" * 50)

        # --------------------------------------------------
        # A. ENTRAÎNEMENT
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

        # Vérifier que toutes les images Train ont été traitées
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

        # Vérifier que toutes les images Val ont été traitées
        if hasattr(val_loader, "dataset"):

            if val_results["samples"] != len(
                val_loader.dataset
            ):
                raise RuntimeError(
                    "Validation non exhaustive"
                )

        # --------------------------------------------------
        # C. HISTORIQUE DES PERFORMANCES
        # --------------------------------------------------

        history.append({
            "epoch": epoch,
            "train": train_results,
            "val": val_results
        })

        # Afficher les résultats de l'époque
        print("\n--- TRAIN ---")

        print(
            f"Train Loss : {train_results['loss']:.4f}"
        )

        print(
            f"Train Accuracy : "
            f"{train_results['accuracy']:.2%}"
        )

        print(
            f"Train Macro-F1 : "
            f"{train_results['macro_f1']}"
        )

        print(
            "Images Train :", train_results["samples"]
        )

        print("\n--- VALIDATION ---")

        print(
            f"Val Loss : {val_results['loss']:.4f}"
        )

        print(
            f"Val Accuracy : "
            f"{val_results['accuracy']:.2%}"
        )

        print(
            f"Val Macro-F1 : "
            f"{val_results['macro_f1']}"
        )

        print(
            "Images Val :", val_results["samples"]
        )

        # --------------------------------------------------
        # D. SÉLECTION DU MEILLEUR MODÈLE
        # --------------------------------------------------

        # Vérifier si la Validation Loss s'est améliorée
        improved = val_results["loss"] < best_val_loss

        if improved:

            best_val_loss = val_results["loss"]
            best_epoch = epoch

        # --------------------------------------------------
        # E. SAUVEGARDE DES CHECKPOINTS
        # --------------------------------------------------

        # Conserver les informations de l'entraînement
        checkpoint = {

            "epoch": epoch,

            # Poids et biais appris par le CNN
            "model_state_dict": model.state_dict(),

            # État interne de l'optimiseur
            "optimizer_state_dict": optimizer.state_dict(),

            # Informations sur le meilleur modèle
            "best_val_loss": best_val_loss,
            "best_epoch": best_epoch,

            # Hyperparamètres utilisés
            "config": config,

            # Traçabilité de l'expérience
            "provenance": provenance,

            # Historique des performances
            "history": history
        }

        # Sauvegarder systématiquement le dernier état
        torch.save(
            checkpoint,
            run_dir / "latest.pt"
        )

        # Sauvegarder uniquement le meilleur état
        if improved:

            torch.save(
                checkpoint,
                run_dir / "best.pt"
            )

            print("\nMeilleur modele sauvegarde.")

        # --------------------------------------------------
        # F. SAUVEGARDE DE L'HISTORIQUE
        # --------------------------------------------------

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

    # Afficher le bilan de l'entraînement
    print("\n" + "=" * 50)
    print("ENTRAINEMENT TERMINE")
    print("=" * 50)

    print("Meilleure epoque :", best_epoch)
    print("Meilleure Val Loss :", best_val_loss)

    return history


# ==========================================================
# 4. FONCTION PRINCIPALE
# ==========================================================

def main():
    """Initialiser et lancer le pipeline d'entraînement."""

    parser = argparse.ArgumentParser()

    # Le mode réel doit être demandé explicitement
    parser.add_argument(
        "--real",
        action="store_true"
    )

    # Référence d'une approbation réellement établie
    parser.add_argument(
        "--approval-ref",
        default=None
    )

    args = parser.parse_args()

    # ------------------------------------------------------
    # A. CHARGER LA CONFIGURATION
    # ------------------------------------------------------

    config = load_config()

    # Vérifier l'architecture
    if config["model"]["name"] != "cnn_baseline":
        raise ValueError("Architecture non supportee")

    # Vérifier le nombre de classes
    if config["model"]["num_classes"] != 3:
        raise ValueError("Nombre de classes invalide")

    # Vérifier l'optimiseur
    if config["training"]["optimizer"] != "AdamW":
        raise ValueError("Optimiseur non supporte")

    # Vérifier la fonction de perte
    if config["training"]["loss"] != "cross_entropy":
        raise ValueError("Loss non supportee")

    # Vérifier le périphérique configuré
    if config["training"]["device"] != "auto":
        raise ValueError(
            "Configuration device non supportee"
        )

    # Vérifier le nombre d'époques
    if config["training"]["epochs"] < 1:
        raise ValueError("Nombre d'epoques invalide")

    # Vérifier le critère de sélection
    if config["selection"] != {
        "metric": "val_loss",
        "direction": "min"
    }:
        raise ValueError(
            "Critere de selection non supporte"
        )

    # ------------------------------------------------------
    # B. INITIALISATION
    # ------------------------------------------------------

    # Initialiser les sources d'aléatoire
    set_seed(config["training"]["seed"])

    # Sélectionner le CPU ou le GPU
    device = get_device()

    print("Device :", device)

    # Construire notre CNN baseline
    model = BaselineCNN(
        num_classes=config["model"]["num_classes"]
    ).to(device)

    # Compter les paramètres entraînables
    trainable_parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print(
        "Parametres entrainables :",
        trainable_parameters
    )

    # ======================================================
    # 5. MODE SYNTHÉTIQUE
    # ======================================================

    # Tester le pipeline sans utiliser les radiographies
    if not args.real:

        print("\nMODE TEST SYNTHETIQUE")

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

        # Utiliser un dossier temporaire pour les tests
        with tempfile.TemporaryDirectory() as folder:

            run_dir = Path(folder)

            # Tester également la fonction SHA-256
            test_file = run_dir / "hash_test.txt"
            test_file.write_bytes(b"abc")

            assert file_sha256(test_file) == (
                "ba7816bf8f01cfea414140de5dae2223"
                "b00361a396177a9cb410ff61f20015ad"
            )

            # Tester l'entraînement pendant deux époques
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

            # Vérifier le nombre d'époques exécutées
            assert len(history) == 2

            # Charger le meilleur checkpoint du test
            best = torch.load(
                run_dir / "best.pt",
                map_location="cpu",
                weights_only=True
            )

            # Déterminer la meilleure époque attendue
            expected_best = min(
                history,
                key=lambda record: record["val"]["loss"]
            )

            # Vérifier la sélection du meilleur modèle
            assert (
                best["best_val_loss"]
                == expected_best["val"]["loss"]
            )

            assert (
                best["epoch"]
                == expected_best["epoch"]
            )

        print("\nTEST PIPELINE REUSSI")

        return

    # ======================================================
    # 6. MODE RÉEL
    # ======================================================

    # L'utilisation du mode réel nécessite une approbation
    # effective du protocole, des droits et des accès.
    # La référence seule ne constitue pas une autorisation.

    if not args.approval_ref or not args.approval_ref.strip():

        parser.error(
            "Reference d'approbation obligatoire"
        )

    if config["data"]["mode"] != "real":

        raise ValueError(
            "Mode reel absent de la configuration"
        )

    if config["data"]["profile"] != "academic_local_real_v1":

        raise ValueError(
            "Profil de donnees non supporte"
        )

    # ------------------------------------------------------
    # A. VÉRIFIER L'ÉTAT DU DÉPÔT GIT
    # ------------------------------------------------------

    status = subprocess.check_output(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        text=True
    ).strip()

    if status:

        raise RuntimeError(
            "Le depot Git doit etre propre"
        )

    # Identifier le commit utilisé pour l'expérience
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        text=True
    ).strip()

    # ------------------------------------------------------
    # B. IDENTIFIER LES DONNÉES DE DÉVELOPPEMENT
    # ------------------------------------------------------

    data_root = Path(
        os.environ.get(
            "DATA_ROOT",
            str(ROOT / "data")
        )
    ).resolve()

    # Dossier Gold Train/Validation
    release_dir = (
        data_root
        / "gold"
        / config["data"]["profile"]
    )

    # Configuration du prétraitement
    preprocess_path = (
        ROOT / "configs" / "preprocess.yaml"
    )

    # Identifier uniquement les fichiers de développement
    source_files = {
        "release_sha256": release_dir / "release.json",
        "train_manifest_sha256": release_dir / "train.parquet",
        "val_manifest_sha256": release_dir / "val.parquet",
        "preprocess_config_sha256": preprocess_path
    }

    # Calculer les empreintes avant l'entraînement
    data_hashes = {
        name: file_sha256(path)
        for name, path in source_files.items()
    }

    # ------------------------------------------------------
    # C. CHARGER LES VÉRITABLES DONNÉES
    # ------------------------------------------------------

    # Importer uniquement l'interface Train/Validation
    from scripts.data_ai import build_loaders

    loaders = build_loaders(
        mode=config["data"]["mode"],
        profile=config["data"]["profile"],
        batch_size=config["data"]["batch_size"],
        data_root=data_root,
        preprocess_path=preprocess_path
    )

    # Vérifier que seules les deux partitions sont retournées
    if set(loaders) != {"train", "val"}:

        raise RuntimeError(
            "Partitions inattendues"
        )

    train_loader = loaders["train"]
    val_loader = loaders["val"]

    # Vérifier la cohérence des DataLoaders
    for loader in (train_loader, val_loader):

        if loader.batch_size != config["data"]["batch_size"]:

            raise ValueError(
                "Batch size incompatible"
            )

        if loader.drop_last:

            raise ValueError(
                "Dernier batch ignore"
            )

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
    # D. CRÉER LE DOSSIER DE L'EXPÉRIENCE
    # ------------------------------------------------------

    # Générer un identifiant unique pour chaque entraînement
    run_id = datetime.now().strftime(
        "cnn_baseline_%Y%m%d_%H%M%S_%f"
    )

    run_dir = (
        ROOT
        / config["output"]["directory"]
        / run_id
    )

    # ------------------------------------------------------
    # E. TRAÇABILITÉ DE L'EXPÉRIENCE
    # ------------------------------------------------------

    provenance = {

        # Identification de l'expérience
        "mode": "real",
        "run_id": run_id,

        # Version du code utilisé
        "commit": commit,

        # Référence de l'approbation externe
        "approval_ref": args.approval_ref,

        # Environnement d'exécution
        "python_version": platform.python_version(),
        "torch_version": str(torch.__version__),
        "numpy_version": str(np.__version__),
        "platform": platform.platform(),
        "device": str(device),

        # Configuration de l'aléatoire
        "seed": config["training"]["seed"],

        # Profil Data Engineering
        "data_profile": config["data"]["profile"],

        # Effectifs des partitions
        "train_samples": len(train_loader.dataset),
        "val_samples": len(val_loader.dataset),

        # Nombre de paramètres entraînables
        "trainable_parameters": trainable_parameters,

        # Date de l'expérience
        "created_at": datetime.now().astimezone().isoformat()
    }

    # Ajouter les empreintes des manifestes
    # et de la configuration du prétraitement
    provenance.update(data_hashes)

    # ------------------------------------------------------
    # F. LANCER L'ENTRAÎNEMENT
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

    # Vérifier que les fichiers de référence n'ont pas changé
    final_hashes = {
        name: file_sha256(path)
        for name, path in source_files.items()
    }

    if final_hashes != data_hashes:

        raise RuntimeError(
            "Les fichiers Data ont change pendant "
            "l'experience. Resultats non validables."
        )

    print("\nResultats disponibles dans :", run_dir)


# ==========================================================
# 7. POINT D'ENTRÉE DU SCRIPT
# ==========================================================

if __name__ == "__main__":
    main()
