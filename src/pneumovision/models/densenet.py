
"""Modèle DenseNet121 pour PneumoVision AI."""

import torch
from torch import nn
from torchvision.models import densenet121


class DenseNet121Classifier(nn.Module):

    def __init__(self, num_classes=3, weights=None):

        super().__init__()

        # Construire l'architecture officielle DenseNet121
        self.network = densenet121(weights=weights)

        # Récupérer le nombre de caractéristiques : 1024
        in_features = self.network.classifier.in_features

        # Remplacer le classificateur ImageNet
        # par un classificateur adapté à nos trois classes
        self.network.classifier = nn.Linear(
            in_features,
            num_classes
        )

        # Geler l'extracteur de caractéristiques
        for param in self.network.features.parameters():
            param.requires_grad = False

        # Autoriser l'apprentissage du nouveau classificateur
        for param in self.network.classifier.parameters():
            param.requires_grad = True

        # Maintenir le backbone en mode évaluation
        self.network.features.eval()

    def train(self, mode=True):
        """Contrôler le mode Train sans modifier le backbone gelé."""

        # Configurer normalement le mode du modèle
        super().train(mode)

        # Empêcher notamment la modification des statistiques
        # des couches Batch Normalization du backbone
        self.network.features.eval()

        return self

    def forward(self, x):
        """Transformer les radiographies en trois logits."""

        return self.network(x)


if __name__ == "__main__":

    # Construire le modèle sans télécharger les poids ImageNet
    model = DenseNet121Classifier(weights=None)

    # Simuler quatre radiographies
    X = torch.randn(4, 3, 224, 224)

    # Tester les dimensions de sortie
    model.eval()

    with torch.no_grad():
        logits = model(X)

    # Compter tous les paramètres
    total = sum(
        p.numel() for p in model.parameters()
    )

    # Compter uniquement les paramètres entraînables
    trainable = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print("Entree :", tuple(X.shape))
    print("Sortie :", tuple(logits.shape))
    print("Parametres totaux :", total)
    print("Parametres entrainables :", trainable)
    print("Parametres geles :", total - trainable)

    # Vérifier les dimensions et le nombre de paramètres
    assert logits.shape == (4, 3)
    assert trainable == 3075

    # Vérifier le gel du backbone en mode Train
    model.train()

    assert not model.network.features.training
    assert model.network.classifier.training

    assert all(
        not p.requires_grad
        for p in model.network.features.parameters()
    )

    print("TEST DENSENET REUSSI")
