"""Entraînement du CNN baseline et de DenseNet121 (deux phases)."""

import argparse
import hashlib
import json
import math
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

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = {"baseline": "train_baseline.yaml", "densenet": "train_densenet.yaml"}
IMAGENET_SHA256 = "a639ec97d7c33b07ae66f0b5fb7d0192f95a3b11b7576c66c0126c2a727c4395"
IMAGENET_FILE = "densenet121-a639ec97.pth"


# 1. Configuration et utilitaires

def load_config(model_name):
    """Lire le fichier YAML correspondant à l'architecture."""
    with (ROOT / "configs" / CONFIGS[model_name]).open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def set_seed(seed):
    """Contrôler les principales sources d'aléatoire."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def file_sha256(path):
    """Calculer une empreinte sans charger tout le fichier en mémoire."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_config(config, model_name, phase):
    """Refuser les options que le pipeline ne sait pas appliquer."""
    expected = {"baseline": "cnn_baseline", "densenet": "densenet121"}
    m, t, d = config["model"], config["training"], config["data"]
    if m["name"] != expected[model_name] or m["num_classes"] != 3:
        raise ValueError("Architecture ou nombre de classes incompatible")
    if (t["optimizer"], t["loss"], t["device"]) != ("AdamW", "cross_entropy", "auto"):
        raise ValueError("Optimiseur, loss ou device non supporte")
    if config["selection"] != {"metric": "val_loss", "direction": "min"}:
        raise ValueError("Critere de selection incompatible")
    if d["batch_size"] != 4:
        raise ValueError("Le profil local exige un batch size de 4")
    if model_name == "baseline" and phase != "feature_extraction":
        raise ValueError("Fine-tuning disponible seulement pour DenseNet121")
    if model_name == "densenet":
        if m["phase"] != "feature_extraction" or m["weights"] != "IMAGENET1K_V1":
            raise ValueError("Configuration DenseNet de base incompatible")
    settings = t
    lr_keys = ["learning_rate"]
    if phase == "fine_tuning":
        settings = config["fine_tuning"]
        if (settings["phase"] != phase or settings["unfreeze_block"] != "denseblock4"
                or settings["freeze_batchnorm"] is not True
                or settings["freeze_norm5"] is not True):
            raise ValueError("Politique de degel non supportee")
        lr_keys = ["backbone_learning_rate", "classifier_learning_rate"]
    if type(settings["epochs"]) is not int or settings["epochs"] < 1:
        raise ValueError("Nombre d'epoques invalide")
    if any(not math.isfinite(settings[k]) or settings[k] <= 0 for k in lr_keys):
        raise ValueError("Learning rate invalide")
    if not math.isfinite(settings["weight_decay"]) or settings["weight_decay"] < 0:
        raise ValueError("Weight decay invalide")


# 2. Traçabilité des données et du checkpoint parent

def development_files(config):
    """Identifier uniquement les fichiers Train/Validation autorisés."""
    data_root = Path(os.environ.get("DATA_ROOT", str(ROOT / "data"))).resolve()
    release_dir = data_root / "gold" / config["data"]["profile"]
    preprocess = ROOT / "configs" / "preprocess.yaml"
    paths = {
        "release_sha256": release_dir / "release.json",
        "train_manifest_sha256": release_dir / "train.parquet",
        "val_manifest_sha256": release_dir / "val.parquet",
        "preprocess_config_sha256": preprocess,
    }
    return data_root, preprocess, paths


def hashes(paths):
    return {key: file_sha256(path) for key, path in paths.items()}


def imagenet_path():
    """Utiliser seulement les poids déjà téléchargés et identifiés."""
    path = Path(torch.hub.get_dir()) / "checkpoints" / IMAGENET_FILE
    if not path.is_file() or file_sha256(path) != IMAGENET_SHA256:
        raise RuntimeError("Poids ImageNet absents ou empreinte incorrecte")
    return path


def load_parent(config, current_hashes):
    """Vérifier et charger le meilleur checkpoint E2, sans reprendre son AdamW."""
    path = (ROOT / config["fine_tuning"]["parent_checkpoint"]).resolve()
    if not path.is_relative_to((ROOT / "artifacts" / "runs").resolve()) or path.name != "best.pt":
        raise ValueError("Le parent doit etre un best.pt prive dans artifacts/runs")
    digest = file_sha256(path)
    parent = torch.load(path, map_location="cpu", weights_only=True)
    if file_sha256(path) != digest:
        raise RuntimeError("Checkpoint parent modifie pendant la lecture")
    p = parent["provenance"]
    if (parent["config"]["model"]["name"] != "densenet121"
            or p.get("mode") != "real"
            or p.get("phase") != "feature_extraction"
            or p.get("initialization") != "imagenet"
            or p.get("weights_sha256") != IMAGENET_SHA256
            or p.get("data_profile") != config["data"]["profile"]
            or p.get("trainable_parameters") != 3075
            or p.get("backbone_frozen") is not True
            or p.get("batchnorm_frozen") is not True
            or not p.get("approval_ref")):
        raise ValueError("Le parent ne correspond pas au Transfer Learning attendu")
    for key, value in current_hashes.items():
        if p.get(key) != value:
            raise RuntimeError(f"Provenance parent incompatible : {key}")
    # Le best.pt contient l'historique jusqu'à sa propre époque.
    best = min(parent["history"], key=lambda r: r["val"]["loss"])
    if (parent["epoch"] != best["epoch"] or parent["epoch"] != parent["best_epoch"]
            or parent["best_val_loss"] != best["val"]["loss"]):
        raise RuntimeError("Checkpoint parent incoherent")
    # Vérifier aussi la sélection sur l'historique E2 complet.
    with (path.parent / "history.json").open(encoding="utf-8") as f:
        history = json.load(f)
    if [r["epoch"] for r in history] != list(range(1, parent["config"]["training"]["epochs"] + 1)):
        raise RuntimeError("Historique E2 incomplet")
    selected = min(history, key=lambda r: r["val"]["loss"])
    if selected["epoch"] != parent["epoch"] or selected["val"]["loss"] != parent["best_val_loss"]:
        raise RuntimeError("Le parent ne correspond pas au meilleur modele E2")
    provenance = {
        "parent_checkpoint_sha256": digest,
        "parent_run_id": p["run_id"],
        "parent_commit": p["commit"],
        "parent_epoch": parent["epoch"],
        "parent_val_loss": parent["best_val_loss"],
        "parent_approval_ref": p["approval_ref"],
    }
    return parent, provenance, path


# 3. Construction des modèles

def build_model(config, phase, real=False, current_hashes=None):
    """Construire la bonne architecture et appliquer la politique de gel."""
    m = config["model"]
    if m["name"] == "cnn_baseline":
        return BaselineCNN(num_classes=3), {"initialization": "random", "phase": "baseline"}, {}

    import torchvision
    from torchvision.models import DenseNet121_Weights
    from pneumovision.models.densenet import DenseNet121Classifier

    extra_paths = {}
    provenance = {
        "torchvision_version": str(torchvision.__version__),
        "phase": phase,
        "backbone_frozen": phase == "feature_extraction",
        "batchnorm_frozen": True,
        "norm5_frozen": True,
    }
    # E2 réel : partir des poids ImageNet vérifiés dans le cache.
    # E3 et tests : construire sans télécharger de poids.
    weights = None
    if real and phase == "feature_extraction":
        weights = DenseNet121_Weights.IMAGENET1K_V1
        extra_paths["weights_sha256"] = imagenet_path()
        provenance.update({"initialization": "imagenet", "weights": weights.name,
                           "weights_url": weights.url, "weights_sha256": IMAGENET_SHA256})
    else:
        provenance["initialization"] = "random_synthetic"

    model = DenseNet121Classifier(num_classes=3, weights=weights, phase="feature_extraction")
    if phase == "fine_tuning":
        if real:
            # E3 : conserver tous les poids du meilleur E2, y compris la tête.
            path = imagenet_path()
            expected = {**current_hashes, "weights_sha256": file_sha256(path)}
            parent, parent_provenance, parent_path = load_parent(config, expected)
            model.load_state_dict(parent["model_state_dict"], strict=True)
            provenance.update(parent_provenance)
            provenance.update({"initialization": "parent_checkpoint",
                               "weights": parent["provenance"]["weights"],
                               "weights_url": parent["provenance"]["weights_url"],
                               "weights_sha256": IMAGENET_SHA256})
            extra_paths.update({"weights_sha256": path, "parent_checkpoint_sha256": parent_path})
            del parent
        # Les tests synthétiques n'ouvrent pas le checkpoint réel.
        model.set_phase("fine_tuning")
        provenance["unfreeze_block"] = "denseblock4"
    return model, provenance, extra_paths


def build_optimizer(model, config, phase):
    """AdamW avec un groupe ou deux groupes de paramètres distincts."""
    if phase == "fine_tuning":
        ft = config["fine_tuning"]
        backbone = [p for p in model.network.features.denseblock4.parameters() if p.requires_grad]
        head = [p for p in model.network.classifier.parameters() if p.requires_grad]
        groups = [
            {"params": backbone, "lr": ft["backbone_learning_rate"], "name": "denseblock4"},
            {"params": head, "lr": ft["classifier_learning_rate"], "name": "classifier"},
        ]
        # Aucun paramètre gelé, oublié ou dupliqué dans AdamW.
        ids = [id(p) for g in groups for p in g["params"]]
        expected = {id(p) for p in model.parameters() if p.requires_grad}
        if set(ids) != expected or len(ids) != len(expected) or not backbone or not head:
            raise RuntimeError("Groupes de parametres incorrects")
        return torch.optim.AdamW(groups, weight_decay=ft["weight_decay"])
    t = config["training"]
    return torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],
                             lr=t["learning_rate"], weight_decay=t["weight_decay"])


# 4. Boucle commune d'entraînement et sauvegarde

def save_checkpoint(checkpoint, path):
    """Écrire dans un fichier temporaire avant de remplacer le checkpoint."""
    tmp = path.with_suffix(".pt.tmp")
    torch.save(checkpoint, tmp)
    os.replace(tmp, path)


def save_history(history, path):
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(history, f, indent=4, allow_nan=False)
    os.replace(tmp, path)


def fit(model, train_loader, val_loader, config, device, run_dir, epochs, provenance,
        phase="feature_extraction"):
    criterion = nn.CrossEntropyLoss()
    # Nouvel optimiseur pour chaque expérience, notamment pour E3.
    optimizer = build_optimizer(model, config, phase)
    history = []
    best_val_loss = float("inf")
    best_epoch = None
    run_dir.mkdir(parents=True, exist_ok=True)
    for epoch in range(1, epochs + 1):
        print("\n" + "=" * 50)
        print(f"Epoch {epoch}/{epochs}", flush=True)
        print("=" * 50)
        print("Entrainement en cours...", flush=True)
        train = run_epoch(model, train_loader, criterion, device, optimizer=optimizer,
                          expected_split="train")
        print("Validation en cours...", flush=True)
        val = run_epoch(model, val_loader, criterion, device, expected_split="val")
        for name, result, loader in [("Train", train, train_loader), ("Val", val, val_loader)]:
            if hasattr(loader, "dataset") and result["samples"] != len(loader.dataset):
                raise RuntimeError(f"Partition {name} non exhaustive")
            if not math.isfinite(result["loss"]):
                raise RuntimeError(f"Loss {name} non finie")
            print(f"\n--- {name.upper()} ---")
            print(f"{name} Loss : {result['loss']:.4f}")
            print(f"{name} Accuracy : {result['accuracy']:.2%}")
            print(f"{name} Macro-F1 : {result['macro_f1']}")
            print(f"Images {name} : {result['samples']}")
        history.append({"epoch": epoch, "train": train, "val": val})
        improved = val["loss"] < best_val_loss
        if improved:
            best_val_loss, best_epoch = val["loss"], epoch
        checkpoint = {"epoch": epoch, "model_state_dict": model.state_dict(),
                      "optimizer_state_dict": optimizer.state_dict(), "best_val_loss": best_val_loss,
                      "best_epoch": best_epoch, "config": config, "provenance": provenance,
                      "history": history}
        save_checkpoint(checkpoint, run_dir / "latest.pt")
        if improved:
            save_checkpoint(checkpoint, run_dir / "best.pt")
            print("\nMeilleur modele sauvegarde.")
        save_history(history, run_dir / "history.json")
    print("\nENTRAINEMENT TERMINE")
    print("Meilleure epoque :", best_epoch)
    print("Meilleure Val Loss :", best_val_loss)
    return history


# 5. Tests sans radiographies ni poids réels

def test_pipeline(model, config, device, phase):
    print("\nMODE TEST SYNTHETIQUE")
    train_loader = [(torch.randn(4, 3, 224, 224), torch.tensor([0, 1, 2, 1]),
                     {"split": ["train"] * 4})]
    val_loader = [(torch.randn(4, 3, 224, 224), torch.tensor([0, 1, 2, 0]),
                   {"split": ["val"] * 4})]
    # Capturer tous les paramètres et buffers pour vérifier les modifications.
    before = {n: t.detach().cpu().clone() for n, t in model.state_dict().items()}
    trainable = {n for n, p in model.named_parameters() if p.requires_grad}
    model.train()
    is_dense = config["model"]["name"] == "densenet121"
    if is_dense:
        assert all(not m.training for m in model.modules() if isinstance(m, nn.BatchNorm2d))
        assert model.network.classifier.training
        assert model.network.features.denseblock4.training == (phase == "fine_tuning")
    with tempfile.TemporaryDirectory() as folder:
        run_dir = Path(folder)
        test_file = run_dir / "hash_test.txt"
        test_file.write_bytes(b"abc")
        assert file_sha256(test_file) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        history = fit(model, train_loader, val_loader, config, device, run_dir, 2,
                      {"mode": "synthetic", "phase": phase}, phase=phase)
        best = torch.load(run_dir / "best.pt", map_location="cpu", weights_only=True)
        latest = torch.load(run_dir / "latest.pt", map_location="cpu", weights_only=True)
        expected = min(history, key=lambda r: r["val"]["loss"])
        assert best["epoch"] == expected["epoch"]
        assert best["best_val_loss"] == expected["val"]["loss"]
        assert latest["epoch"] == 2 and len(history) == 2
        assert (run_dir / "history.json").is_file()
        after = model.state_dict()
        changed = {n for n, t in before.items() if not torch.equal(t, after[n].detach().cpu())}
        if is_dense:
            assert changed <= trainable, "Un poids ou buffer gele a change"
            assert "network.classifier.weight" in changed
            assert all(p.grad is None for p in model.parameters() if not p.requires_grad)
            print("PARAMETRES GELES INCHANGES : OK")
            print("BATCH NORMALIZATION GELEE : OK")
            print("CLASSIFICATEUR MIS A JOUR : OK")
            if phase == "fine_tuning":
                assert any(n.startswith("network.features.denseblock4.") for n in changed)
                groups = latest["optimizer_state_dict"]["param_groups"]
                assert len(groups) == 2
                assert groups[0]["lr"] == config["fine_tuning"]["backbone_learning_rate"]
                assert groups[1]["lr"] == config["fine_tuning"]["classifier_learning_rate"]
                print("DENSE BLOCK 4 MIS A JOUR : OK")
                print("DEUX LEARNING RATES : OK")
    print("\nTEST PIPELINE REUSSI")


# 6. Point d'entrée

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["baseline", "densenet"], default="baseline")
    parser.add_argument("--phase", choices=["feature_extraction", "fine_tuning"],
                        default="feature_extraction")
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--approval-ref", default=None)
    args = parser.parse_args()
    config = load_config(args.model)
    validate_config(config, args.model, args.phase)
    paths, initial_hashes = {}, {}
    if args.real:
        # Une référence ne remplace pas les autorisations effectives.
        if not args.approval_ref or not args.approval_ref.strip():
            parser.error("Reference d'approbation obligatoire")
        if config["data"]["mode"] != "real" or config["data"]["profile"] != "academic_local_real_v1":
            raise ValueError("Profil reel non supporte")
        if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
            raise RuntimeError("Le depot Git doit etre propre")
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        data_root, preprocess, paths = development_files(config)
        initial_hashes = hashes(paths)

    set_seed(config["training"]["seed"])
    device = get_device()
    model, provenance, extra_paths = build_model(config, args.phase, args.real, initial_hashes)
    model = model.to(device)
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    expected = (23779, 23779) if args.model == "baseline" else (6956931, 2132995 if args.phase == "fine_tuning" else 3075)
    if (total, trainable) != expected:
        raise RuntimeError("Nombre de parametres inattendu")
    print("Modele :", config["model"]["name"])
    print("Phase :", provenance["phase"])
    print("Device :", device)
    print("Parametres totaux :", total)
    print("Parametres entrainables :", trainable)
    print("Parametres geles :", total - trainable)
    if not args.real:
        test_pipeline(model, config, device, args.phase)
        return

    # Vérifier une nouvelle fois les fichiers avant le lancement réel.
    paths.update(extra_paths)
    data_hashes = hashes(paths)
    if any(data_hashes[k] != v for k, v in initial_hashes.items()):
        raise RuntimeError("Fichiers Data modifies pendant la preparation")
    for key in extra_paths:
        if data_hashes[key] != provenance[key]:
            raise RuntimeError(f"Fichier modifie pendant le chargement : {key}")

    from scripts.data_ai import build_loaders
    loaders = build_loaders(mode=config["data"]["mode"], profile=config["data"]["profile"],
                            batch_size=config["data"]["batch_size"], data_root=data_root,
                            preprocess_path=preprocess)
    if set(loaders) != {"train", "val"}:
        raise RuntimeError("Partitions inattendues")
    train_loader, val_loader = loaders["train"], loaders["val"]
    for loader in (train_loader, val_loader):
        if loader.batch_size != 4 or loader.drop_last:
            raise ValueError("Configuration DataLoader incompatible")
    if (len(train_loader.dataset), len(val_loader.dataset)) != (17882, 3831):
        raise RuntimeError("Effectifs differents du profil local de reference")
    settings = config["fine_tuning"] if args.phase == "fine_tuning" else config["training"]
    print("\nMODE ENTRAINEMENT REEL")
    print("Images Train :", len(train_loader.dataset))
    print("Images Val :", len(val_loader.dataset))
    print("Batches Train :", len(train_loader))
    print("Batches Val :", len(val_loader))
    print("Nombre d'epoques :", settings["epochs"])
    if args.phase == "fine_tuning":
        print("Epoque parent :", provenance["parent_epoch"])
        print("LR backbone :", settings["backbone_learning_rate"])
        print("LR classifier :", settings["classifier_learning_rate"])

    # Utiliser un dossier distinct : ne jamais écraser les résultats E1/E2.
    prefix = "densenet121_finetuned" if args.phase == "fine_tuning" else config["model"]["name"]
    run_id = prefix + "_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    run_dir = ROOT / config["output"]["directory"] / run_id
    if not run_dir.resolve().is_relative_to((ROOT / "artifacts" / "runs").resolve()):
        raise ValueError("Dossier de sortie non autorise")
    if run_dir.exists():
        raise RuntimeError("Dossier de l'experience deja existant")
    provenance.update({"mode": "real", "run_id": run_id, "model": config["model"]["name"],
                       "commit": commit, "approval_ref": args.approval_ref,
                       "python_version": platform.python_version(), "torch_version": str(torch.__version__),
                       "numpy_version": str(np.__version__), "platform": platform.platform(),
                       "device": str(device), "seed": config["training"]["seed"],
                       "data_profile": config["data"]["profile"], "train_samples": len(train_loader.dataset),
                       "val_samples": len(val_loader.dataset), "total_parameters": total,
                       "trainable_parameters": trainable, "created_at": datetime.now().astimezone().isoformat()})
    provenance.update(data_hashes)
    fit(model, train_loader, val_loader, config, device, run_dir, settings["epochs"], provenance,
        phase=args.phase)
    if hashes(paths) != data_hashes:
        raise RuntimeError("Fichiers modifies pendant l'experience : resultats non validables")
    print("PROVENANCE FINALE VERIFIEE")
    print("\nResultats disponibles dans :", run_dir)


if __name__ == "__main__":
    main()
