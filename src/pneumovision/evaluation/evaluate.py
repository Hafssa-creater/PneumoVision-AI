
"""Moteur d'evaluation des modeles de PneumoVision AI."""

import numpy as np
import torch

from pneumovision.evaluation.metrics import (
    compute_metrics,
    compute_roc_auc_ovr
)


# ==========================================================
# 1. CALCULER LES METRIQUES COMPLETES
# ==========================================================

def compute_evaluation_metrics(
    labels,
    predictions,
    probabilities
):
    """Calculer les metriques de classification et ROC-AUC."""

    # Construire la matrice de confusion 3 x 3
    # Lignes : classes reelles
    # Colonnes : classes predites
    matrix = torch.bincount(
        labels * 3 + predictions,
        minlength=9
    ).reshape(3, 3)

    # Reutiliser les metriques deja implementees
    results = compute_metrics(matrix)

    # Calculer les ROC-AUC
    roc_results = compute_roc_auc_ovr(
        labels.numpy(),
        probabilities.numpy()
    )

    # Ajouter l'AUC Macro
    results["roc_auc_ovr_macro"] = (
        roc_results["roc_auc_ovr_macro"]
    )

    # Ajouter l'AUC de chaque classe
    for c in ["0", "1", "2"]:

        results["per_class"][c]["roc_auc_ovr"] = (
            roc_results["roc_auc_ovr_per_class"][c]
        )

    # Conserver les points necessaires aux figures ROC
    results["roc_curves"] = roc_results["roc_curves"]

    results["undefined_auc_reasons"] = (
        roc_results["undefined_reasons"]
    )

    return results


# ==========================================================
# 2. EVALUER UN MODELE SUR UNE PARTITION
# ==========================================================

def evaluate_split(
    model,
    loader,
    device,
    expected_split
):
    """Evaluer un modele sans modifier ses poids."""

    # Autoriser uniquement les partitions d'evaluation
    allowed_splits = (
        "val",
        "test_internal",
        "test_external"
    )

    if expected_split not in allowed_splits:
        raise ValueError("Partition non autorisee")

    # Ne pas ignorer le dernier batch
    if getattr(loader, "drop_last", False):
        raise ValueError("Dernier batch ignore")

    # Passer le modele en mode evaluation
    model.eval()

    # Stocker temporairement les resultats en RAM
    all_labels = []
    all_predictions = []
    all_probabilities = []
    all_sources = []

    # Verifier l'absence d'images dupliquees
    seen_images = set()

    # Desactiver completement les gradients
    with torch.inference_mode():

        for images, labels, metadata in loader:

            # ----------------------------------------------
            # A. VERIFIER LES DONNEES
            # ----------------------------------------------

            if (
                images.ndim != 4
                or tuple(images.shape[1:]) != (3, 224, 224)
                or images.shape[0] == 0
            ):
                raise ValueError("Dimensions images invalides")

            batch_size = images.shape[0]

            if images.dtype != torch.float32:
                raise ValueError("Type images invalide")

            if not torch.isfinite(images).all():
                raise ValueError("Images non finies")

            if labels.shape != (batch_size,):
                raise ValueError("Dimensions labels invalides")

            if labels.dtype != torch.long:
                raise ValueError("Type labels invalide")

            if not ((labels >= 0) & (labels <= 2)).all():
                raise ValueError("Labels invalides")

            # Verifier les metadonnees du batch
            for key in ["split", "source", "image_id"]:

                if key not in metadata:
                    raise ValueError(
                        f"Metadonnee absente : {key}"
                    )

                if len(metadata[key]) != batch_size:
                    raise ValueError(
                        "Metadonnees incompatibles"
                    )

            # Empecher le melange des partitions
            if any(
                s != expected_split
                for s in metadata["split"]
            ):
                raise ValueError("Partition incorrecte")

            # Verifier les identifiants et les sources
            for source, image_id in zip(
                metadata["source"],
                metadata["image_id"]
            ):

                if not isinstance(source, str) or not source:
                    raise ValueError("Source invalide")

                if not isinstance(image_id, str) or not image_id:
                    raise ValueError("Identifiant invalide")

                key = (source, image_id)

                if key in seen_images:
                    raise ValueError("Image dupliquee")

                seen_images.add(key)

            # ----------------------------------------------
            # B. FORWARD PASS
            # ----------------------------------------------

            images = images.to(device)

            # Calculer les logits
            logits = model(images)

            if logits.shape != (batch_size, 3):
                raise ValueError("Dimensions logits invalides")

            if not torch.isfinite(logits).all():
                raise ValueError("Logits non finis")

            # ----------------------------------------------
            # C. PREDICTIONS ET SCORES
            # ----------------------------------------------

            # Classe ayant le plus grand logit
            predictions = logits.argmax(dim=1)

            # Transformer les logits en scores Softmax
            probabilities = torch.softmax(
                logits,
                dim=1
            )

            # Conserver les resultats sur CPU
            all_labels.append(labels.cpu())

            all_predictions.append(
                predictions.cpu()
            )

            all_probabilities.append(
                probabilities.cpu()
            )

            all_sources.extend(metadata["source"])

    # ======================================================
    # 3. REGROUPER LES RESULTATS
    # ======================================================

    if not all_labels:
        raise ValueError("Partition vide")

    # Regrouper les batches
    labels = torch.cat(all_labels)

    predictions = torch.cat(all_predictions)

    probabilities = torch.cat(all_probabilities)

    sources = np.asarray(all_sources)

    # Verifier que toutes les images ont ete traitees
    if hasattr(loader, "dataset"):

        if len(labels) != len(loader.dataset):
            raise RuntimeError(
                "Evaluation non exhaustive"
            )

    # ======================================================
    # 4. METRIQUES GLOBALES
    # ======================================================

    aggregate = compute_evaluation_metrics(
        labels,
        predictions,
        probabilities
    )

    # ======================================================
    # 5. METRIQUES PAR SOURCE
    # ======================================================

    by_source = {}

    for source in sorted(set(all_sources)):

        # Selectionner les images de cette source
        mask = torch.from_numpy(
            sources == source
        )

        by_source[source] = (
            compute_evaluation_metrics(
                labels[mask],
                predictions[mask],
                probabilities[mask]
            )
        )

    # Verifier la coherence des effectifs
    assert sum(
        results["samples"]
        for results in by_source.values()
    ) == aggregate["samples"]

    # Retourner uniquement les resultats regroupes
    # Aucun identifiant ni score individuel n'est exporte
    return {
        "split": expected_split,
        "aggregate": aggregate,
        "by_source": by_source
    }
