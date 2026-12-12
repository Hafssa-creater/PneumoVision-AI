"""Grad-CAM pour DenseNet121 : calcul brut dans le repere du modele.

La projection vers la radiographie d'origine et la normalisation sur
la region valide seront realisees separement. Aucun poids n'est modifie.
"""

import torch
from torch.nn import functional as F


TARGET_LAYER = "network.features.norm5"
ACTIVATION_POINT = "post_relu"
IMPLEMENTATION_VERSION = "densenet121-gradcam-local-v1"


def compute_gradcam(model, image, class_index=None):
    """Calculer Grad-CAM pour une seule image deja pretraitee.

    image : tenseur float32 (1, 3, 224, 224), sur CPU ou GPU.
    class_index : classe 0, 1 ou 2 ; None choisit la classe predite.
    Retour : cartes brutes CPU, logits et classe cible, sans graphe.
    """
    # 1. Verifier l'entree et le mode du modele.
    if torch.is_inference_mode_enabled():
        raise RuntimeError("Grad-CAM interdit dans inference_mode")

    if any(module.training for module in model.modules()):
        raise ValueError("Le modele doit etre en mode eval")

    if not isinstance(image, torch.Tensor):
        raise TypeError("Image non tensorielle")

    if tuple(image.shape) != (1, 3, 224, 224):
        raise ValueError("Image attendue : (1, 3, 224, 224)")

    if image.dtype != torch.float32 or not torch.isfinite(image).all():
        raise ValueError("Image float32 finie attendue")

    if class_index is not None and (
        type(class_index) is not int or class_index not in (0, 1, 2)
    ):
        raise ValueError("Classe cible invalide")

    # Utiliser uniquement le DenseNet de notre modele.
    network = model.network
    device = next(network.parameters()).device

    # 2. Refaire le Forward equivalent avec une ReLU non in-place.
    # L'entree differentiable permet le calcul meme si les poids sont geles.
    with torch.enable_grad():
        x = image.detach().to(device).clone().requires_grad_(True)
        features = network.features(x)
        activations = F.relu(features, inplace=False)

        if tuple(activations.shape) != (1, 1024, 7, 7):
            raise RuntimeError("Dimensions activations incompatibles")
        if not torch.isfinite(activations).all():
            raise RuntimeError("Activations non finies")

        pooled = F.adaptive_avg_pool2d(activations, (1, 1))
        logits = network.classifier(torch.flatten(pooled, 1))

        if tuple(logits.shape) != (1, 3) or not torch.isfinite(logits).all():
            raise RuntimeError("Logits invalides")

        predicted_class = int(logits.detach().argmax(dim=1).item())
        target = predicted_class if class_index is None else class_index

        # 3. Deriver le logit cible par rapport aux vraies activations.
        # autograd.grad ne remplit pas les attributs .grad des parametres.
        gradients, = torch.autograd.grad(
            logits[0, target], activations,
            create_graph=False, retain_graph=False, allow_unused=False
        )

        if gradients.shape != activations.shape:
            raise RuntimeError("Dimensions gradients incompatibles")
        if not torch.isfinite(gradients).all():
            raise RuntimeError("Gradients non finis")

        # 4. Moyenne spatiale des gradients : un poids par canal.
        weights = gradients.detach().float().mean(dim=(2, 3), keepdim=True)

        # 5. Somme ponderee des activations puis ReLU.
        raw_cam = (weights * activations.detach().float()).sum(
            dim=1, keepdim=True
        ).relu()

        # 6. Agrandir la carte brute dans le repere d'entree du modele.
        # Ne pas normaliser ici : la geometrie originale et le padding
        # seront pris en compte avant la normalisation finale.
        resized_cam = F.interpolate(
            raw_cam, size=(224, 224), mode="bilinear", align_corners=False
        )

        if not torch.isfinite(raw_cam).all() or not torch.isfinite(resized_cam).all():
            raise RuntimeError("Carte Grad-CAM non finie")

    return {
        "class_index": target,
        "predicted_class": predicted_class,
        "logits": logits.detach().cpu(),
        "raw_cam_7x7": raw_cam[0, 0].detach().cpu(),
        "raw_cam_224": resized_cam[0, 0].detach().cpu(),
        "target_layer": TARGET_LAYER,
        "activation_point": ACTIVATION_POINT,
        "implementation_version": IMPLEMENTATION_VERSION,
    }
