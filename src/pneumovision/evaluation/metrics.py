
"""Calcul des métriques de classification de PneumoVision AI."""

import torch


def safe_divide(a, b):
    """Éviter les divisions par zéro."""

    # None signifie que la métrique est indéfinie
    return a / b if b != 0 else None


def confusion_matrix(y_true, y_pred, num_classes=3):
    """Construire la matrice de confusion."""

    # Convertir les données en tenseurs CPU
    y_true = torch.as_tensor(y_true).cpu()
    y_pred = torch.as_tensor(y_pred).cpu()

    # Vérifier les dimensions
    if y_true.ndim != 1 or y_true.shape != y_pred.shape:
        raise ValueError("Dimensions incompatibles")

    # Vérifier le type des classes
    if y_true.dtype != torch.int64 or y_pred.dtype != torch.int64:
        raise ValueError("Les classes doivent être int64")

    # Vérifier que les classes sont autorisées
    for values in (y_true, y_pred):
        if ((values < 0) | (values >= num_classes)).any():
            raise ValueError("Classe invalide")

    # Identifier chaque combinaison réel/prédit
    indices = y_true * num_classes + y_pred

    # Compter les occurrences et former la matrice
    return torch.bincount(
        indices,
        minlength=num_classes ** 2
    ).reshape(num_classes, num_classes)


def compute_metrics(matrix):
    """Calculer les métriques à partir de la matrice."""

    matrix = torch.as_tensor(matrix).cpu()

    # Vérifier la validité de la matrice
    if matrix.shape != (3, 3):
        raise ValueError("Dimensions de la matrice invalides")

    if matrix.dtype != torch.int64 or (matrix < 0).any():
        raise ValueError("Effectifs invalides")

    # Nombre total d'images évaluées
    total = matrix.sum().item()

    if total == 0:
        raise ValueError("Aucune prédiction disponible")

    per_class = {}

    # Calculer les métriques pour chaque classe
    for c in range(3):

        # Vrais positifs
        tp = matrix[c, c].item()

        # Faux positifs
        fp = matrix[:, c].sum().item() - tp

        # Faux négatifs
        fn = matrix[c, :].sum().item() - tp

        # Vrais négatifs
        tn = total - tp - fp - fn

        # Enregistrer les métriques de la classe
        per_class[str(c)] = {
            "support": tp + fn,
            "precision": safe_divide(tp, tp + fp),
            "recall": safe_divide(tp, tp + fn),
            "specificity": safe_divide(tn, tn + fp),
            "f1": safe_divide(
                2 * tp, 2 * tp + fp + fn
            )
        }

    # Récupérer les F1-scores des trois classes
    f1_scores = [
        values["f1"] for values in per_class.values()
    ]

    # Calculer le Macro-F1 uniquement si tous les F1 sont définis
    macro_f1 = (
        sum(f1_scores) / 3
        if all(v is not None for v in f1_scores)
        else None
    )

    # Retourner les résultats globaux
    return {
        "accuracy": matrix.trace().item() / total,
        "macro_f1": macro_f1,
        "per_class": per_class,
        "confusion_matrix": matrix.tolist(),
        "samples": total
    }


if __name__ == "__main__":

    # Labels réels fictifs
    y_true = torch.tensor([0, 1, 2, 1])

    # Prédictions fictives du CNN
    y_pred = torch.tensor([0, 1, 1, 1])

    # Construire la matrice de confusion
    matrix = confusion_matrix(y_true, y_pred)

    # Calculer les métriques
    metrics = compute_metrics(matrix)

    print("Matrice de confusion :")
    print(matrix)

    print("Accuracy :", metrics["accuracy"])
    print("Macro-F1 :", metrics["macro_f1"])
    print("Metriques par classe :", metrics["per_class"])

    # Vérifier les résultats attendus
    assert metrics["accuracy"] == 0.75
    assert metrics["samples"] == 4
    assert abs(metrics["macro_f1"] - 0.6) < 1e-8

    print("TEST REUSSI")


def compute_roc_auc_ovr(y_true, probabilities):
    """Calculer les ROC et AUC pour les trois classes."""

    import numpy as np

    from sklearn.metrics import roc_curve, auc

    # Convertir les donnees en tableaux NumPy
    y_true = np.asarray(y_true)
    probabilities = np.asarray(
        probabilities,
        dtype=np.float64
    )

    # Ordre officiel des classes
    classes = [0, 1, 2]

    # ==================================================
    # 1. VERIFIER LES ENTREES
    # ==================================================

    # Les labels doivent avoir la forme (N,)
    if y_true.ndim != 1 or len(y_true) == 0:
        raise ValueError("Labels invalides")

    # Les labels doivent etre des entiers
    if not np.issubdtype(y_true.dtype, np.integer):
        raise ValueError("Labels non entiers")

    # Les scores doivent avoir la forme (N, 3)
    if probabilities.shape != (len(y_true), 3):
        raise ValueError("Dimensions des scores invalides")

    # Verifier les classes
    if not np.isin(y_true, classes).all():
        raise ValueError("Classe inconnue")

    # Rejeter NaN et Inf
    if not np.isfinite(probabilities).all():
        raise ValueError("Scores non finis")

    # Verifier que les scores sont entre 0 et 1
    if np.any(probabilities < 0) or np.any(probabilities > 1):
        raise ValueError("Scores hors intervalle [0, 1]")

    # Verifier la somme des scores Softmax
    if not np.allclose(
        probabilities.sum(axis=1),
        1.0,
        atol=1e-6,
        rtol=0
    ):
        raise ValueError("Somme des scores invalide")

    # ==================================================
    # 2. CALCULER LES ROC ET AUC PAR CLASSE
    # ==================================================

    auc_per_class = {}
    roc_curves = {}
    undefined_reasons = {}

    for c in classes:

        key = str(c)

        # One-vs-Rest : classe cible = 1, autres = 0
        binary_labels = (y_true == c).astype(int)

        # Recuperer les scores de la classe cible
        scores = probabilities[:, c]

        # Verifier la presence de positifs et de negatifs
        positives = int(binary_labels.sum())
        negatives = len(binary_labels) - positives

        if positives == 0 or negatives == 0:

            auc_per_class[key] = None
            roc_curves[key] = None

            undefined_reasons[key] = (
                "Absence de positifs ou de negatifs"
            )

            continue

        # Calculer les points de la courbe ROC
        fpr, tpr, _ = roc_curve(
            binary_labels,
            scores,
            drop_intermediate=False
        )

        # Calculer l'aire sous la courbe
        auc_per_class[key] = float(auc(fpr, tpr))

        # Conserver les points pour les figures
        roc_curves[key] = {
            "fpr": fpr.tolist(),
            "tpr": tpr.tolist()
        }

    # ==================================================
    # 3. CALCULER L'AUC MACRO
    # ==================================================

    values = list(auc_per_class.values())

    # Politique stricte : toutes les AUC doivent etre definies
    if all(value is not None for value in values):

        macro_auc = float(np.mean(values))

    else:

        macro_auc = None

    # ==================================================
    # 4. RETOURNER LES RESULTATS
    # ==================================================

    return {
        "roc_auc_ovr_macro": macro_auc,
        "roc_auc_ovr_per_class": auc_per_class,
        "roc_curves": roc_curves,
        "undefined_reasons": undefined_reasons
    }
