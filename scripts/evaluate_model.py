"""Orchestration de l'evaluation des modeles de PneumoVision AI.

Par defaut : controle des checkpoints sur des tenseurs synthetiques.
--validation : evaluation sur la partition de validation.
--final-test : evaluation reservee a un evaluateur habilite, apres gel.
"""

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

import torch
import yaml
from torch.utils.data import SequentialSampler

from pneumovision.models.baseline import BaselineCNN
from pneumovision.models.densenet import DenseNet121Classifier
from pneumovision.evaluation.evaluate import evaluate_split
from scripts.train_model import file_sha256, development_files, hashes

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs" / "evaluation_local.yaml"
REFERENCE_PATH = ROOT / "configs" / "evaluation.yaml"
MODEL_NAMES = {"baseline", "transfer_learning", "fine_tuning"}
TEST_SPLITS = ("test_internal", "test_external")


# ==========================================================
# 1. CHARGEMENT ET VERIFICATION DE LA CONFIGURATION
# ==========================================================

def load_config():
    """Charger le protocole local sans lire les donnees de Test."""
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if config["classes"]["order"] != [0, 1, 2]:
        raise ValueError("Ordre des classes invalide")
    if config["data"]["profile"] != "academic_local_real_v1":
        raise ValueError("Profil Data incompatible")
    if config["data"]["batch_size"] != 4:
        raise ValueError("Batch size incompatible")
    if config["data"]["preprocess_config"] != "configs/preprocess.yaml":
        raise ValueError("Configuration de pretraitement incompatible")
    if set(config["data"]["splits"]) != {"val", *TEST_SPLITS}:
        raise ValueError("Partitions configurees incompatibles")
    if set(config["models"]) != MODEL_NAMES:
        raise ValueError("Liste des modeles incompatible")

    # Conserver la methode de scoring fixee avant le Test.
    if config["scoring"] != {
        "method": "softmax", "prediction": "argmax",
        "calibration": None, "abstention": None
    }:
        raise ValueError("Strategie de prediction incompatible")

    selection = config["selection"]
    if (selection["split"] != "val"
        or selection["metric"] != "val_loss"
        or selection["direction"] != "min"
        or selection["selected_model"] != "fine_tuning"
        or selection["allow_test_selection"] is not False):
        raise ValueError("Regles de selection incompatibles")

    execution = config["execution"]
    for key in ("allow_training", "allow_weight_download",
                "gradients_enabled", "shuffle", "drop_last"):
        if execution[key] is not False:
            raise ValueError(f"Configuration incompatible : {key}")
    for key in ("verify_checkpoint_hash", "strict_checkpoint_loading",
                "require_final_evaluation_approval"):
        if execution[key] is not True:
            raise ValueError(f"Controle obligatoire : {key}")
    if execution["device"] != "cpu":
        raise ValueError("Device incompatible avec le protocole")
    if config["output"]["save_individual_predictions"] is not False:
        raise ValueError("Export individuel interdit")
    if config["metrics"]["macro_policy"] != "strict":
        raise ValueError("Politique macro incompatible")

    return config


# ==========================================================
# 2. CHARGEMENT DES MODELES GELES
# ==========================================================

def load_frozen_model(model_config, config, device):
    """Verifier et charger les poids locaux sans telechargement."""
    path = (ROOT / model_config["checkpoint"]).resolve()
    allowed_root = (ROOT / "artifacts" / "runs").resolve()
    if not path.is_relative_to(allowed_root) or path.name != "best.pt":
        raise ValueError("Emplacement checkpoint interdit")

    expected_hash = model_config["sha256"]
    if file_sha256(path) != expected_hash:
        raise RuntimeError("Checkpoint modifie")

    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    if file_sha256(path) != expected_hash:
        raise RuntimeError("Checkpoint modifie pendant la lecture")

    architecture = model_config["architecture"]
    if checkpoint["config"]["model"]["name"] != architecture:
        raise ValueError("Architecture incompatible")
    if checkpoint["epoch"] != model_config["epoch"]:
        raise ValueError("Epoque incompatible")
    if checkpoint["best_epoch"] != model_config["epoch"]:
        raise ValueError("Meilleur checkpoint incompatible")

    # Reutiliser les controles de provenance du moteur d'entrainement.
    provenance = checkpoint["provenance"]
    if provenance["mode"] != "real":
        raise ValueError("Checkpoint non reel")
    if provenance["data_profile"] != config["data"]["profile"]:
        raise ValueError("Profil Data incompatible")
    _, _, paths = development_files(config)
    for key, digest in hashes(paths).items():
        if provenance.get(key) != digest:
            raise RuntimeError(f"Provenance incompatible : {key}")

    # Reconstruire exactement les architectures deja entrainees.
    if architecture == "cnn_baseline":
        model = BaselineCNN(num_classes=3)
        expected_total = 23779
    elif architecture == "densenet121":
        phase = model_config["phase"]
        if provenance.get("phase") != phase:
            raise ValueError("Phase incompatible")
        model = DenseNet121Classifier(num_classes=3, weights=None, phase=phase)
        expected_total = 6956931
    else:
        raise ValueError("Architecture inconnue")

    # Restaurer strictement tous les poids et buffers.
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    for value in model.state_dict().values():
        if value.is_floating_point() and not torch.isfinite(value).all():
            raise RuntimeError("Poids ou buffers non finis")

    model.requires_grad_(False)
    model = model.to(device)
    model.eval()
    total = sum(p.numel() for p in model.parameters())
    if total != expected_total:
        raise RuntimeError("Nombre de parametres incorrect")

    print("Architecture :", architecture)
    print("Epoque :", checkpoint["epoch"])
    print("Parametres :", total)
    print("Checkpoint et provenance : OK")
    return model


# ==========================================================
# 3. TEST SYNTHETIQUE ET CONTROLE DES LOADERS
# ==========================================================

def check_model(model, device):
    """Verifier le Forward sans utiliser de radiographies."""
    X = torch.zeros(4, 3, 224, 224, device=device)
    with torch.inference_mode():
        logits = model(X)
    if logits.shape != (4, 3) or not torch.isfinite(logits).all():
        raise RuntimeError("Sortie du modele invalide")
    if any(p.requires_grad for p in model.parameters()):
        raise RuntimeError("Parametres non geles")
    if any(m.training for m in model.modules()):
        raise RuntimeError("Modele en mode Train")
    print("Sortie :", tuple(logits.shape))
    print("Mode evaluation : OK")
    print("TEST MODELE REUSSI")


def check_loader(loader):
    """Verifier une evaluation exhaustive, dans un ordre stable."""
    if loader.drop_last:
        raise RuntimeError("Dernier batch ignore")
    if not isinstance(loader.sampler, SequentialSampler):
        raise RuntimeError("Loader non sequentiel")
    if len(loader.dataset) == 0:
        raise RuntimeError("Partition vide")


def check_checkpoint(model_config):
    """Verifier que le fichier des poids reste inchange."""
    if file_sha256(ROOT / model_config["checkpoint"]) != model_config["sha256"]:
        raise RuntimeError("Checkpoint modifie")


def evaluate_unchanged(model, loader, device, split):
    """Verifier egalement que les poids et buffers en RAM restent inchanges."""
    before = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    results = evaluate_split(model, loader, device, expected_split=split)
    after = model.state_dict()
    if any(not torch.equal(v, after[k].detach().cpu()) for k, v in before.items()):
        raise RuntimeError("Poids ou buffers modifies pendant evaluation")
    return results


# ==========================================================
# 4. EVALUATION SUR VALIDATION
# ==========================================================

def evaluate_validation(model, config, device):
    """Utiliser uniquement l'interface Train/Validation deja validee."""
    from scripts.data_ai import build_loaders

    data_root, preprocess, paths = development_files(config)
    before = hashes(paths)
    loaders = build_loaders(
        mode="real", profile=config["data"]["profile"],
        batch_size=config["data"]["batch_size"],
        data_root=data_root, preprocess_path=preprocess
    )
    if set(loaders) != {"train", "val"}:
        raise RuntimeError("Partitions inattendues")
    loader = loaders["val"]
    check_loader(loader)
    if len(loader.dataset) != 3831:
        raise RuntimeError("Effectif Validation incorrect")
    print("Images Validation :", len(loader.dataset))
    print("Evaluation en cours...", flush=True)
    results = evaluate_unchanged(model, loader, device, "val")
    if hashes(paths) != before:
        raise RuntimeError("Fichiers Data modifies")
    return results


# ==========================================================
# 5. SAUVEGARDE PRIVEE DES RESULTATS
# ==========================================================

def output_root(config):
    """Limiter les sorties au dossier prive d'evaluation."""
    path = (ROOT / config["output"]["directory"]).resolve()
    if path != (ROOT / "artifacts" / "evaluation").resolve():
        raise ValueError("Dossier de sortie interdit")
    return path


def save_report(config, prefix, report):
    """Sauvegarder un rapport complet, sans NaN ni scores individuels."""
    run_id = datetime.now().strftime(f"{prefix}_%Y%m%d_%H%M%S_%f")
    folder = output_root(config) / run_id
    # Serialiser avant de creer le dossier final.
    content = json.dumps(report, indent=4, allow_nan=False)
    folder.mkdir(parents=True, exist_ok=False)
    tmp = folder / "metrics.json.tmp"
    tmp.write_text(content + "\n", encoding="utf-8")
    tmp.replace(folder / "metrics.json")
    print("Resultats disponibles dans :", folder)


def print_metrics(metrics):
    print("Images :", metrics["samples"])
    print("Accuracy :", metrics["accuracy"])
    print("Macro-F1 :", metrics["macro_f1"])
    print("ROC-AUC Macro :", metrics["roc_auc_ovr_macro"])


# ==========================================================
# 6. CONTROLES AVANT TOUT ACCES AUX TESTS
# ==========================================================

def check_final_approval(config, approval_ref):
    """Controle logique uniquement, pas un mecanisme d'habilitation OS."""
    protocol = config["protocol"]
    if protocol["status"] != "approved":
        raise PermissionError("Protocole evaluation non approuve")
    if (not isinstance(approval_ref, str) or not approval_ref.strip()
        or approval_ref != protocol["approval_ref"]):
        raise PermissionError("Reference approbation invalide")
    if config["execution"]["require_final_evaluation_approval"] is not True:
        raise PermissionError("Approbation obligatoire")
    if protocol["model_freeze_ref"] != "R02-MODEL-FREEZE-01":
        raise PermissionError("Reference de gel incompatible")

    # Le protocole R01 est conserve, sans modification retroactive.
    reference_path = (ROOT / protocol["reference_protocol"]).resolve()
    if reference_path != REFERENCE_PATH.resolve():
        raise PermissionError("Protocole Data inattendu")
    with reference_path.open(encoding="utf-8") as file:
        reference = yaml.safe_load(file)
    if (reference["test_selection_locked"] is not True
        or reference["evaluation_after_model_freeze"] is not True
        or set(reference["reserved_splits"]) != set(TEST_SPLITS)
        or reference["external_source"] != "vinbigdata"):
        raise PermissionError("Regles Data incompatibles")

    # Un protocole canonique en attente n'autorise pas le Test local.
    # Une exception locale doit etre reelle, documentee et approuvee par M1/M2.
    # Cette reference est une attestation, pas une preuve d'identite ou de droits.
    canonical_approved = (
        reference.get("approval") == "approved"
        and isinstance(reference.get("approval_ref"), str)
        and bool(reference["approval_ref"].strip())
    )
    exception_ref = protocol.get("local_exception_ref")
    local_exception = isinstance(exception_ref, str) and bool(exception_ref.strip())
    if not canonical_approved and not local_exception:
        raise PermissionError("Autorisation Data ou exception locale documentee requise")

    return reference_path


def clean_git_commit():
    """Identifier exactement le code utilise pour le Test final."""
    status = subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=ROOT, text=True
    ).strip()
    if status:
        raise RuntimeError("Depot Git non propre")
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()


# ==========================================================
# 7. EVALUATION FINALE SUR LES TESTS RESERVES
# ==========================================================

def evaluate_final_tests(config, device, approval_ref):
    """Evaluer les trois modeles apres les controles prealables."""
    reference_path = check_final_approval(config, approval_ref)
    protocol = config["protocol"]
    commit = clean_git_commit()
    config_hash = file_sha256(CONFIG_PATH)
    reference_hash = file_sha256(reference_path)
    data_root, preprocess, paths = development_files(config)
    before = hashes(paths)

    # Eviter un second cycle final accidentel.
    if any(output_root(config).glob("final_*")):
        raise RuntimeError("Cycle final deja present : revue de l'evaluateur requise")

    # Tous les checkpoints sont controles avant ouverture du Test.
    models = {}
    for name, model_config in config["models"].items():
        print("\nVerification :", name)
        model = load_frozen_model(model_config, config, device)
        check_model(model, device)
        models[name] = model

    # Ne pas ouvrir les tests si le protocole ou le code a change.
    if (file_sha256(CONFIG_PATH) != config_hash
        or file_sha256(reference_path) != reference_hash
        or hashes(paths) != before
        or clean_git_commit() != commit):
        raise RuntimeError("Gel modifie avant evaluation finale")

    # Cette interface est reservee a une personne effectivement habilitee.
    # Le booléen confirme ses droits; il ne les cree pas.
    from scripts.data_ai import build_test_loaders
    loaders = build_test_loaders(
        data_root=data_root, preprocess_path=preprocess,
        batch_size=config["data"]["batch_size"],
        confirm_final_evaluation=True
    )
    if set(loaders) != set(TEST_SPLITS):
        raise RuntimeError("Partitions Test incompatibles")
    for loader in loaders.values():
        check_loader(loader)

    # Aucun resultat de Test ne sert a changer les modeles.
    all_results = {}
    for name, model in models.items():
        model_config = config["models"][name]
        all_results[name] = {
            "checkpoint_sha256": model_config["sha256"],
            "epoch": model_config["epoch"], "metrics": {}
        }
        for split in TEST_SPLITS:
            print(f"Evaluation : {name} / {split}", flush=True)
            results = evaluate_unchanged(model, loaders[split], device, split)
            all_results[name]["metrics"][split] = results
        check_checkpoint(model_config)

    # Controles finaux avant publication du rapport prive.
    if hashes(paths) != before:
        raise RuntimeError("Provenance Data modifiee")
    if file_sha256(CONFIG_PATH) != config_hash:
        raise RuntimeError("Protocole local modifie")
    if file_sha256(reference_path) != reference_hash:
        raise RuntimeError("Protocole Data modifie")
    if clean_git_commit() != commit:
        raise RuntimeError("Code evaluation modifie")
    for model_config in config["models"].values():
        check_checkpoint(model_config)

    report = {
        "protocol_id": protocol["id"], "approval_ref": approval_ref,
        "local_exception_ref": protocol.get("local_exception_ref"),
        "protocol_sha256": config_hash,
        "reference_protocol_sha256": reference_hash,
        "evaluation_code_commit": commit,
        "evaluated_at": datetime.now().astimezone().isoformat(),
        "selected_model": config["selection"]["selected_model"],
        "models": all_results
    }
    save_report(config, "final", report)
    # Afficher uniquement apres le cycle complet et les controles finaux.
    for name, values in all_results.items():
        for split in TEST_SPLITS:
            print(f"\n{name} / {split}")
            print_metrics(values["metrics"][split]["aggregate"])
    print("\nEVALUATION FINALE TERMINEE")
    print("PROVENANCE DE DEVELOPPEMENT ET CHECKPOINTS VERIFIES")


# ==========================================================
# 8. POINT D'ENTREE DU SCRIPT
# ==========================================================

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--validation", action="store_true",
                       help="Evaluer les trois modeles sur Validation")
    modes.add_argument("--final-test", action="store_true",
                       help="Evaluation finale autorisee")
    parser.add_argument("--approval-ref", type=str, default=None)
    args = parser.parse_args()
    if args.approval_ref is not None and not args.final_test:
        parser.error("--approval-ref necessite --final-test")

    config = load_config()
    device = torch.device("cpu")
    if args.final_test:
        evaluate_final_tests(config, device, args.approval_ref)
        return

    # Mode par defaut : test synthetique; mode Validation : evaluation reelle.
    config_hash = file_sha256(CONFIG_PATH)
    all_results = {}
    for name, model_config in config["models"].items():
        print("\n" + "=" * 50)
        print("MODELE :", name)
        print("=" * 50)
        model = load_frozen_model(model_config, config, device)
        check_model(model, device)
        if args.validation:
            results = evaluate_validation(model, config, device)
            print_metrics(results["aggregate"])
            all_results[name] = {
                "checkpoint_sha256": model_config["sha256"],
                "epoch": model_config["epoch"], "metrics": results
            }
        check_checkpoint(model_config)
        del model

    if file_sha256(CONFIG_PATH) != config_hash:
        raise RuntimeError("Protocole modifie")
    if args.validation:
        report = {
            "protocol_id": config["protocol"]["id"],
            "protocol_sha256": config_hash,
            "evaluated_at": datetime.now().astimezone().isoformat(),
            "split": "val", "models": all_results
        }
        save_report(config, "validation", report)
    else:
        print("\nTOUS LES CHECKPOINTS SONT VALIDES")


if __name__ == "__main__":
    main()
