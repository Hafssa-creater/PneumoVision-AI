
"""DenseNet121 : Transfer Learning et Fine-tuning."""

import torch

from torch import nn
from torchvision.models import densenet121


class DenseNet121Classifier(nn.Module):

    def __init__(
        self,
        num_classes=3,
        weights=None,
        phase="feature_extraction"
    ):

        super().__init__()

        # Construire DenseNet121
        self.network = densenet121(weights=weights)

        # Adapter le classificateur à nos trois classes
        self.network.classifier = nn.Linear(
            self.network.classifier.in_features,
            num_classes
        )

        # Configurer la phase d'apprentissage
        self.set_phase(phase)

    def set_phase(self, phase):
        """Sélectionner les paramètres à entraîner."""

        if phase not in (
            "feature_extraction",
            "fine_tuning"
        ):
            raise ValueError("Phase non supportee")

        self.phase = phase

        # 1. Geler tous les paramètres du backbone
        for param in self.network.features.parameters():
            param.requires_grad = False

        # 2. Toujours entraîner le classificateur
        for param in self.network.classifier.parameters():
            param.requires_grad = True

        # 3. En Fine-tuning, dégeler le dernier Dense Block
        if phase == "fine_tuning":

            for param in (
                self.network.features.denseblock4.parameters()
            ):
                param.requires_grad = True

        # 4. Maintenir toutes les Batch Normalization gelées
        for module in self.network.features.modules():

            if isinstance(module, nn.BatchNorm2d):

                for param in module.parameters():
                    param.requires_grad = False

                module.eval()

        # Appliquer les modes Train/Eval appropriés
        self.train(self.training)

    def train(self, mode=True):
        """Contrôler les modes Train et Evaluation."""

        super().train(mode)

        # Garder les blocs gelés en mode évaluation
        self.network.features.eval()

        # Activer le mode Train du dernier bloc
        # uniquement pendant le Fine-tuning
        if mode and self.phase == "fine_tuning":

            self.network.features.denseblock4.train()

        # Empêcher la modification des statistiques BN
        for module in self.network.features.modules():

            if isinstance(module, nn.BatchNorm2d):
                module.eval()

        return self

    def forward(self, x):
        """Produire trois logits par radiographie."""

        return self.network(x)


# ======================================================
# TESTS TECHNIQUES DES DEUX PHASES
# ======================================================

if __name__ == "__main__":

    # Aucun téléchargement de poids pendant les tests
    model = DenseNet121Classifier(weights=None)

    X = torch.randn(4, 3, 224, 224)

    # ==================================================
    # 1. TEST DU TRANSFER LEARNING
    # ==================================================

    model.set_phase("feature_extraction")

    total = sum(
        p.numel() for p in model.parameters()
    )

    trainable = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print("\n--- TRANSFER LEARNING ---")

    print("Parametres totaux :", total)
    print("Parametres entrainables :", trainable)
    print("Parametres geles :", total - trainable)

    assert total == 6956931
    assert trainable == 3075

    model.train()

    assert not model.network.features.training
    assert model.network.classifier.training

    print("TEST TRANSFER LEARNING : OK")

    # ==================================================
    # 2. TEST DU FINE-TUNING
    # ==================================================

    model.set_phase("fine_tuning")

    trainable = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print("\n--- FINE-TUNING ---")

    print("Parametres totaux :", total)
    print("Parametres entrainables :", trainable)
    print("Parametres geles :", total - trainable)

    assert 3075 < trainable < total

    model.train()

    # Vérifier le mode des blocs
    assert not model.network.features.denseblock1.training
    assert not model.network.features.denseblock2.training
    assert not model.network.features.denseblock3.training
    assert model.network.features.denseblock4.training

    # Vérifier les Batch Normalization
    for module in model.network.features.modules():

        if isinstance(module, nn.BatchNorm2d):

            assert not module.training

            assert all(
                not p.requires_grad
                for p in module.parameters()
            )

    # Vérifier les paramètres des blocs gelés
    for name, param in model.named_parameters():

        if param.requires_grad:

            assert (
                name.startswith(
                    "network.features.denseblock4."
                )
                or name.startswith(
                    "network.classifier."
                )
            )

    # Vérifier le Forward
    model.eval()

    with torch.no_grad():

        logits = model(X)

    assert logits.shape == (4, 3)
    assert torch.isfinite(logits).all()

    print("Entree :", tuple(X.shape))
    print("Sortie :", tuple(logits.shape))

    print("BATCH NORMALIZATION GELEE : OK")
    print("TEST FINE-TUNING : OK")

    print("\nTOUS LES TESTS DENSENET REUSSIS")
