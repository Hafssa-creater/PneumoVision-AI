"""Etape 36.3 : verifier l'extraction locale des poids du modele gele.

Controle preparatoire et bundle de travail prive NON PROMU.
Aucune release G10, publication, ouverture de Test ou autorisation de service.
"""

import argparse
import hashlib
import io
import json
import subprocess
from datetime import datetime, timezone
import tempfile

import yaml
from pathlib import Path

import torch

from scripts.evaluate_model import ROOT, load_config, load_frozen_model
from scripts.train_model import file_sha256
from pneumovision.models.densenet import DenseNet121Classifier


# Checkpoint selectionne sur Validation, avant evaluation finale.
EXPECTED_SHA = "a87418059a05cd2a7206d0c2112b2bb21869282b6a3c50f7e70366744b63f517"


def require(condition, message):
    """Interrompre le controle si un invariant est viole."""
    if not condition:
        raise RuntimeError(message)


def check_state(actual, reference):
    """Verifier chaque parametre et buffer, sans conversion silencieuse."""
    require(isinstance(actual, dict), "Etat non conforme")
    require(set(actual) == set(reference), "Cles incompatibles")
    for name, expected in reference.items():
        value = actual[name]
        require(isinstance(value, torch.Tensor), "Etat non tensors-only")
        require(value.device.type == "cpu", "Tenseur hors CPU")
        require(value.shape == expected.shape, "Forme incompatible : " + name)
        require(value.dtype == expected.dtype, "Type incompatible : " + name)
        require(not value.is_floating_point() or bool(torch.isfinite(value).all()),
                "Tenseur non fini : " + name)
        require(torch.equal(value, expected), "Valeur incompatible : " + name)


def verify_local():
    """Extraire, relire et comparer les poids en espace temporaire prive."""
    config = load_config()
    selected = config["models"]["fine_tuning"]
    require(config["selection"]["selected_model"] == "fine_tuning",
            "Modele non selectionne")
    require(config["selection"]["split"] == "val" and
            config["selection"]["allow_test_selection"] is False,
            "Selection incompatible")
    require(selected["sha256"] == EXPECTED_SHA and selected["epoch"] == 2,
            "Checkpoint gele incompatible")

    path = (ROOT / selected["checkpoint"]).resolve()
    require(path.is_relative_to((ROOT / "artifacts" / "runs").resolve())
            and path.name == "best.pt", "Chemin checkpoint interdit")
    require(file_sha256(path) == EXPECTED_SHA, "Checkpoint modifie")

    # Reutiliser le chargeur deja valide : architecture, provenance, eval, gel.
    model = load_frozen_model(selected, config, torch.device("cpu"))
    require(file_sha256(path) == EXPECTED_SHA, "Checkpoint modifie pendant lecture")
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    require(file_sha256(path) == EXPECTED_SHA, "Checkpoint modifie pendant lecture")

    # Ne copier que les poids et buffers, sans optimiseur ni historique.
    source_state = checkpoint["model_state_dict"]
    state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    check_state(state, source_state)
    print("Etat source tensors-only : OK")
    del checkpoint, source_state

    # Utiliser un dossier temporaire sous le run prive, jamais artifacts/releases.
    # Le fichier est supprime automatiquement a la fin du controle.
    with tempfile.TemporaryDirectory(prefix=".export_check_", dir=path.parent) as tmp:
        weights_path = Path(tmp) / "model.pth"
        torch.save(state, weights_path)
        digest = file_sha256(weights_path)
        size = weights_path.stat().st_size
        restored = torch.load(weights_path, map_location="cpu", weights_only=True)
        require(file_sha256(weights_path) == digest, "Poids temporaires modifies")
        check_state(restored, state)
        print("Sauvegarde et relecture tensors-only : OK")
        print("Taille temporaire (Mio) :", round(size / 1024**2, 2))

        # Architecture reconstruite sans telecharger les poids ImageNet.
        new_model = DenseNet121Classifier(num_classes=3, weights=None,
                                          phase="fine_tuning")
        # Strict load ne suffit pas a verifier le dtype : le controler avant.
        template = new_model.state_dict()
        require(set(restored) == set(template), "Architecture incompatible")
        for name, value in restored.items():
            require(value.shape == template[name].shape and
                    value.dtype == template[name].dtype,
                    "Forme ou dtype architecture incompatible : " + name)
        new_model.load_state_dict(restored, strict=True)
        new_model.requires_grad_(False)
        new_model.eval()
        check_state(new_model.state_dict(), state)
        print("Reconstruction stricte : OK")

        # Tester les logits sur des tenseurs synthetiques uniquement.
        generator = torch.Generator().manual_seed(42)
        x = torch.randn(2, 3, 224, 224, generator=generator)
        with torch.inference_mode():
            expected = model(x)
            actual = new_model(x)
        require(expected.shape == actual.shape == (2, 3), "Logits invalides")
        require(bool(torch.isfinite(expected).all()) and bool(torch.isfinite(actual).all()),
                "Logits non finis")
        torch.testing.assert_close(actual, expected, rtol=0, atol=0)
        print("Parite exacte des logits : OK")
        check_state(model.state_dict(), state)
        check_state(new_model.state_dict(), state)
        require(all(p.grad is None and not p.requires_grad for p in new_model.parameters()),
                "Modele reconstruit non gele")
        require(all(p.grad is None for p in model.parameters()), "Gradients inattendus")
        print("Poids et buffers inchanges : OK")

    require(not weights_path.exists(), "Fichier temporaire non supprime")
    require(file_sha256(path) == EXPECTED_SHA, "Checkpoint source modifie")
    print("Checkpoint source intact : OK")
    print("Fichier temporaire supprime : OK")
    print("\nPREPARATION EXPORT LOCAL : OK")
    print("Aucune release creee, aucun Test ouvert, aucun poids diffuse.")



# Rapports figes : aucune evaluation n'est relancee.
REPORTS = {
    "val": ("validation_20261212_151129_703922", "baac6ffc9befe3019d9ef31081be8d5b9c8fb21bf2b9bd76e644bcac8c4fe22b"),
    "final": ("final_20261212_155942_918443", "9dac9a37a2099968ad7ae2d5ede8415557fd96620d608a11f499aadf891c9e97"),
}
TRAIN_COMMIT = "a62ae34552b48e48c05fac7864310349053e69e8"
MODEL_VERSION = "densenet121-finetuned-local-draft-01"
DRAFT_SCHEMA = "local-draft-1"


def git(*args):
    """Lire Git sans pager et refuser les erreurs."""
    return subprocess.check_output(["git", "--no-pager", *args], cwd=ROOT,
                                   text=True).strip()


def checked_json(path, expected_hash):
    """Verifier les octets effectivement lus avant de parser le rapport."""
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected_hash,
            "Rapport modifie : " + path.parent.name)
    def invalid(value):
        raise ValueError("Valeur JSON non finie : " + value)
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Cle JSON dupliquee")
            result[key] = value
        return result
    return json.loads(raw, parse_constant=invalid, object_pairs_hook=unique)


def read_reports(config):
    """Extraire uniquement les agregats du modele retenu, sans donnees patient."""
    entries = {}
    for kind, (folder, digest) in REPORTS.items():
        path = ROOT / "artifacts" / "evaluation" / folder / "metrics.json"
        report = checked_json(path, digest)
        require(report["protocol_id"] == config["protocol"]["id"], "Protocole incompatible")
        # Validation peut preceder l'approbation du protocole final.
        # Conserver son digest historique, sans le remplacer par celui du YAML actuel.
        protocol_digest = report["protocol_sha256"]
        require(isinstance(protocol_digest, str) and len(protocol_digest) == 64 and
                all(c in "0123456789abcdef" for c in protocol_digest), "Digest protocole invalide")
        if kind == "final":
            require(protocol_digest == file_sha256(ROOT / "configs/evaluation_local.yaml"),
                    "Configuration evaluation finale differente du rapport")
        selected = report["models"]["fine_tuning"]
        require(selected["checkpoint_sha256"] == EXPECTED_SHA and selected["epoch"] == 2,
                "Rapport non associe au checkpoint gele")
        if kind == "val":
            require(report["split"] == "val", "Rapport Validation attendu")
            splits = {"val": selected["metrics"]}
        else:
            require(report["selected_model"] == "fine_tuning" and
                    report["approval_ref"] == config["protocol"]["approval_ref"] and
                    report["local_exception_ref"] == config["protocol"]["local_exception_ref"],
                    "Protocole final incompatible")
            require(report["reference_protocol_sha256"] == file_sha256(ROOT / "configs/evaluation.yaml"),
                    "Protocole de reference modifie")
            splits = selected["metrics"]
            require(set(splits) == {"test_internal", "test_external"}, "Tests incompatibles")
        for split, result in splits.items():
            require(result["split"] == split, "Partition rapport incompatible")
            agg = result["aggregate"]
            # Liste blanche : aucun identifiant ni prediction individuelle.
            summary = {key: agg[key] for key in ("samples", "accuracy", "macro_f1",
                                                  "roc_auc_ovr_macro", "confusion_matrix")}
            require(summary["samples"] == {"val": 3831, "test_internal": 3831,
                                           "test_external": 131}[split], "Effectif incompatible")
            for key in ("accuracy", "macro_f1", "roc_auc_ovr_macro"):
                require(type(summary[key]) in (float, int) and 0 <= summary[key] <= 1,
                        "Metrique invalide : " + key)
            cm = summary["confusion_matrix"]
            require(isinstance(cm, list) and len(cm) == 3 and
                    all(isinstance(row, list) and len(row) == 3 and
                        all(type(v) is int and v >= 0 for v in row) for row in cm) and
                    sum(map(sum, cm)) == summary["samples"], "Matrice incompatible")
            entries[split] = {"aggregate": summary, "report_sha256": digest,
                              "evaluated_at": report["evaluated_at"],
                              "protocol_sha256": protocol_digest}
    return entries


def write_json(path, data):
    """JSON strict et lisible, jamais de NaN."""
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8")


def draft_local():
    """Creer six fichiers de travail prives; ne jamais les promouvoir."""
    from scripts.academic_local_real import VERSIONS
    from pneumovision.explainability.gradcam import (
        TARGET_LAYER, ACTIVATION_POINT, IMPLEMENTATION_VERSION)
    from pneumovision.explainability.cam_geometry import CONSTANT_TOLERANCE
    from pneumovision.inference.predictor import WARNING

    require(not git("status", "--porcelain"), "Committer les sources avant export")
    commit = git("rev-parse", "HEAD")
    require(not git("diff", TRAIN_COMMIT, commit, "--", "src/pneumovision/models/",
                    "src/pneumovision/inference/candidate_transform.py", "configs/preprocess.yaml"),
            "Architecture ou recette modifiee depuis entrainement")
    config = load_config()
    selected = config["models"]["fine_tuning"]
    require(selected["sha256"] == EXPECTED_SHA and selected["epoch"] == 2,
            "Checkpoint selectionne incompatible")
    path = (ROOT / selected["checkpoint"]).resolve()
    require(path.is_relative_to((ROOT / "artifacts/runs").resolve()) and path.name == "best.pt",
            "Chemin checkpoint invalide")
    dest = path.parent / MODEL_VERSION
    require(not dest.exists(), "Brouillon deja present; aucune reecriture")
    require(subprocess.run(["git", "check-ignore", "-q", "--", str(dest.relative_to(ROOT))],
                           cwd=ROOT).returncode == 0, "Dossier non ignore par Git")
    require(file_sha256(path) == EXPECTED_SHA, "Checkpoint modifie")
    model = load_frozen_model(selected, config, torch.device("cpu"))
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == EXPECTED_SHA, "Checkpoint modifie")
    checkpoint = torch.load(io.BytesIO(raw), map_location="cpu", weights_only=True)
    del raw
    p = checkpoint["provenance"]
    require(p["commit"] == TRAIN_COMMIT, "Commit entrainement incompatible")
    state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    check_state(state, checkpoint["model_state_dict"])
    best_loss = checkpoint["best_val_loss"]
    del checkpoint

    # Garder les labels d'evaluation locale, sans attribuer de symboles officiels.
    labels_path = ROOT / "configs/labels.yaml"
    pre_path = ROOT / "configs/preprocess.yaml"
    labels = yaml.safe_load(labels_path.read_text(encoding="utf-8"))
    pre = yaml.safe_load(pre_path.read_text(encoding="utf-8"))
    require(labels["approval"] == "pending" and labels["class_order"] is None and
            pre["approval"] == "pending", "Etat canonique different : nouvelle revue requise")
    require(file_sha256(pre_path) == p["preprocess_config_sha256"], "Recette modifiee")
    require(VERSIONS["dataset_release_id"] == config["data"]["profile"] and
            VERSIONS["preprocess_version"] == pre["real_recipe"]["implementation"],
            "Versions locales incompatibles")
    entries = read_reports(config)
    common = {"draft_schema_version": DRAFT_SCHEMA, "model_version": MODEL_VERSION,
              "release_approved": False, "serving_allowed": False}
    # Pas de schema canonique 1.1 revendique; le mapping reste un blocage.
    model_config = {**common, "architecture": "densenet121", "phase": "fine_tuning",
                    "num_classes": 3, "input_shape": [None,3,224,224],
                    "input_dtype": "float32", "output_dtype": "float32", "output_type": "logits",
                    "local_class_indices": [0,1,2],
                    "local_class_labels": [config["classes"]["names"][i] for i in range(3)],
                    "canonical_class_order": None, "mapping_version": VERSIONS["mapping_version"],
                    "preprocess_version": VERSIONS["preprocess_version"],
                    "gradcam": {"target_layer": TARGET_LAYER, "activation_point": ACTIVATION_POINT,
                                "implementation_version": IMPLEMENTATION_VERSION,
                                "interpolation": "bilinear", "align_corners": False,
                                "constant_tolerance": CONSTANT_TOLERANCE},
                    "scoring": config["scoring"], "warning": WARNING}
    preprocess = {**common, "preprocess_version": VERSIONS["preprocess_version"],
                  "preprocess_sha256": p["preprocess_config_sha256"],
                  "source_config_snapshot": pre,
                  "local_decoder": {"formats": ["png", "jpeg"], "max_bytes": 16*1024**2,
                                    "max_height": 4096, "max_width": 4096,
                                    "max_decoded_bytes": 64*1024**2, "single_frame_only": True,
                                    "exif_orientation": "reject_non_identity", "icc_profile": "reject",
                                    "alpha": "reject", "rgb": "equal_channels_only"},
                  "approved_web_formats": None}
    metrics = {**common, "protocol_id": config["protocol"]["id"],
               "checkpoint_sha256": EXPECTED_SHA, "class_indices": [0,1,2],
               "scoring": config["scoring"], "entries": entries,
               "limitations": ["Agregats prives du profil local; divulgation non autorisee par ce script.",
                               "Test externe: sous-ensemble reserve de VinBigData, 131 images, pas test officiel.",
                               "Independance patient intersource non etablie; pas de validation clinique.",
                               "Calibration, abstention et latence non validees."]}
    provenance = {**common, "status": "private_unpromoted_draft",
                  "created_at": datetime.now(timezone.utc).isoformat(),
                  "run_id": p["run_id"], "training_code_commit": p["commit"],
                  "export_code_commit": commit, "source_checkpoint_sha256": EXPECTED_SHA,
                  "selected_epoch": 2, "selection_split": "val", "selection_metric": "val_loss",
                  "selected_val_loss": best_loss, "data_versions": dict(VERSIONS),
                  "preprocess_sha256": p["preprocess_config_sha256"],
                  "candidate_labels_yaml_sha256": file_sha256(labels_path),
                  "parent_checkpoint_sha256": p["parent_checkpoint_sha256"],
                  "initial_weights_sha256": p["weights_sha256"],
                  "training_environment": {k: p[k] for k in ("python_version", "torch_version", "torchvision_version", "device", "seed")},
                  "compatibility_ref": "R02-EXPORT-COMPATIBILITY-01",
                  "rights": {"redistribution": "unverified", "cloud": "unverified",
                             "public_demo": "unverified", "metrics_disclosure": "unverified"},
                  "promotion_approval_ref": None,
                  "blockers": ["Canonical mapping pending; class_order null", "Canonical preprocessing pending",
                               "Rights and release approval not verified", "Full G10 schema and integration tests pending"]}

    # Ecrire dans un espace temporaire, valider exactement les octets produits,
    # puis conserver le dossier complet en prive (jamais sous releases).
    with tempfile.TemporaryDirectory(prefix=".draft_export_", dir=path.parent) as tmp:
        stage = Path(tmp) / "bundle"
        stage.mkdir()
        weight_path = stage / "model.pth"
        torch.save(state, weight_path)
        weight_bytes = weight_path.read_bytes()
        digest = hashlib.sha256(weight_bytes).hexdigest()
        restored = torch.load(io.BytesIO(weight_bytes), map_location="cpu", weights_only=True)
        del weight_bytes
        check_state(restored, state)
        fresh = DenseNet121Classifier(num_classes=3, weights=None, phase="fine_tuning")
        template = fresh.state_dict()
        require(set(template) == set(restored), "Cles architecture incompatibles")
        for k, v in restored.items():
            require(v.shape == template[k].shape and v.dtype == template[k].dtype,
                    "Forme ou dtype incompatible : " + k)
        fresh.load_state_dict(restored, strict=True)
        fresh.requires_grad_(False)
        fresh.eval()
        x = torch.randn(2,3,224,224, generator=torch.Generator().manual_seed(42))
        with torch.inference_mode():
            a, b = model(x), fresh(x)
        require(a.shape == b.shape == (2,3) and bool(torch.isfinite(a).all()) and bool(torch.isfinite(b).all()),
                "Logits invalides")
        torch.testing.assert_close(a, b, rtol=0, atol=0)
        check_state(model.state_dict(), state)
        check_state(fresh.state_dict(), state)
        require(all(v.grad is None for v in model.parameters()) and
                all(v.grad is None and not v.requires_grad for v in fresh.parameters()), "Gradients inattendus")
        require(file_sha256(weight_path) == digest, "Poids exportes modifies")
        provenance["export_parity"] = {"synthetic_input_shape": [2,3,224,224],
                                       "seed": 42, "rtol": 0, "atol": 0, "result": "pass",
                                       "model_pth_sha256": digest}
        for name, data in (("model_config.json", model_config), ("preprocess.json", preprocess),
                           ("metrics.json", metrics), ("provenance.json", provenance)):
            write_json(stage / name, data)
        names = ["model.pth", "model_config.json", "preprocess.json", "metrics.json", "provenance.json"]
        checksums = {name: file_sha256(stage / name) for name in names}
        (stage / "checksums.sha256").write_text("".join(f"{d}  {n}\n" for n,d in checksums.items()), encoding="ascii")
        require(set(p.name for p in stage.iterdir()) == set(names) | {"checksums.sha256"}, "Bundle incomplet")
        require(all(file_sha256(stage / n) == d for n,d in checksums.items()), "Integrite bundle invalide")
        require(file_sha256(path) == EXPECTED_SHA, "Checkpoint source modifie")
        require(git("rev-parse", "HEAD") == commit and not git("status", "--porcelain"), "Code modifie pendant export")
        require(not dest.exists(), "Destination existe deja")
        stage.rename(dest)
    print("6 FICHIERS PRIVES GENERES")
    print("Parite exacte, poids et 5 empreintes : OK")
    print("Dossier :", dest)
    print("BUNDLE LOCAL NON PROMU : OK")
    print("Aucune release approuvee, aucun Test ouvert, aucun poids diffuse.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify-local", action="store_true", help="Controle preparatoire temporaire")
    mode.add_argument("--draft-local", action="store_true", help="Creer un brouillon prive non promu")
    args = parser.parse_args()
    if args.verify_local:
        verify_local()
    else:
        draft_local()


if __name__ == "__main__":
    main()
