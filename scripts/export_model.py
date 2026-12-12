"""Etape 36.3 : verifier l'extraction locale des poids du modele gele.

Ce script est un controle preparatoire, PAS un export de release G10.
Il ne publie aucun poids, ne charge aucun Test et ne cree pas de bundle.
"""

import argparse
import tempfile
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-local", action="store_true",
                        help="Confirmer le controle preparatoire local uniquement")
    args = parser.parse_args()
    if not args.verify_local:
        parser.error("--verify-local requis; aucune publication disponible")
    verify_local()


if __name__ == "__main__":
    main()
