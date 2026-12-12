"""Moteur d'inference academique local, sur pixels ou octets PNG/JPEG.

Le chargement d'une release et le transport HTTP restent separes.
Ce module n'autorise pas un usage clinique ni un deploiement public.
"""

from threading import RLock
from uuid import uuid4

import torch

from .preprocessing import prepare_local_pixels
from ..explainability.gradcam import compute_gradcam
from ..explainability.cam_geometry import project_gradcam


WARNING = (
    "Prototype academique non valide cliniquement. "
    "Scores Softmax non calibres; Grad-CAM ne localise pas une lesion."
)


class LocalPredictor:
    """Reutiliser un DenseNet121 deja charge, gele et verifie."""

    def __init__(self, model, *, class_labels, model_version,
                 mapping_version, preprocess_version):
        # Les versions et les labels proviennent d'une configuration fiable,
        # jamais d'une requete utilisateur. L'ordre des trois classes est fixe.
        if not isinstance(class_labels, (list, tuple)):
            raise ValueError("Ordre des classes invalide")
        if len(class_labels) != 3 or any(
            not isinstance(v, str) or not v.strip() for v in class_labels
        ) or len(set(class_labels)) != 3:
            raise ValueError("Trois labels distincts attendus")
        versions = (model_version, mapping_version, preprocess_version)
        if any(not isinstance(v, str) or not v.strip() for v in versions):
            raise ValueError("Versions manquantes")

        self._model = model
        self._labels = tuple(class_labels)
        self._versions = {
            "model_version": model_version,
            "mapping_version": mapping_version,
            "preprocess_version": preprocess_version,
        }
        # Eviter que deux appels utilisent le modele simultanement.
        self._lock = RLock()
        self._check_model()

    def _check_model(self):
        # Le modele doit deja etre en eval et completement gele.
        if any(m.training for m in self._model.modules()):
            raise RuntimeError("Modele non evalue")
        params = list(self._model.parameters())
        if not params or any(p.requires_grad for p in params):
            raise RuntimeError("Modele non gele")
        if any(p.grad is not None for p in params):
            raise RuntimeError("Gradients de parametres presents")
        if any(t.device.type != "cpu" for t in
               list(params) + list(self._model.buffers())):
            raise RuntimeError("Ce prototype local utilise le CPU")

    def predict_bytes(self, content, *, include_gradcam=False,
                      class_index=None):
        """Predire a partir du contenu binaire PNG ou JPEG local."""
        from .preprocessing import decode_local_image_bytes

        # 1. Decoder et verifier le fichier avec la recette existante.
        pixels = decode_local_image_bytes(content)

        # 2. Reutiliser le pipeline valide, sans dupliquer le pretraitement.
        return self.predict_pixels(
            pixels,
            include_gradcam=include_gradcam,
            class_index=class_index,
        )

    def predict_pixels(self, pixels, *, include_gradcam=False, class_index=None):
        """Preparer une seule image et retourner prediction et XAI facultative.

        pixels : tableau interne deja decode et autorise, pas un upload HTTP.
        class_index : classe a expliquer, ou None pour la classe predite.
        La carte et son masque restent des tenseurs internes CPU.
        """
        if type(include_gradcam) is not bool:
            raise ValueError("Option Grad-CAM invalide")
        if class_index is not None and (
            not include_gradcam or type(class_index) is not int
            or class_index not in (0, 1, 2)
        ):
            raise ValueError("Classe cible invalide")
        if include_gradcam and torch.is_inference_mode_enabled():
            raise RuntimeError("Grad-CAM exige un contexte hors inference_mode")

        with self._lock:
            self._check_model()

            # 1. Preparer UNE SEULE FOIS l'image. La meme entree sert
            # a la prediction classique et a la passe Grad-CAM.
            prepared = prepare_local_pixels(pixels)
            tensor = prepared["tensor"]
            geometry = prepared["geometry"]
            context_id = uuid4().hex

            # 2. Calculer les logits et les scores sans gradients.
            with torch.no_grad():
                logits = self._model(tensor)
                if (logits.shape != (1, 3) or logits.dtype != torch.float32
                        or not torch.isfinite(logits).all()):
                    raise RuntimeError("Logits invalides")
                scores = torch.softmax(logits, dim=1)
                if not torch.isfinite(scores).all():
                    raise RuntimeError("Scores invalides")
                index = int(logits.argmax(dim=1).item())

            prediction = {
                "status": "ok",
                "logits": logits[0].tolist(),
                "scores": [
                    {"class_index": i, "class_label": self._labels[i],
                     "score": float(scores[0, i])}
                    for i in range(3)
                ],
                "predicted_class": self._labels[index],
                "predicted_index": index,
                **self._versions,
                "context_id": context_id,
                "score_method": "softmax",
                "abstention_reason": None,
                "warning": WARNING,
            }

            # 3. Grad-CAM est une seconde passe, avec autograd.
            # Une carte indisponible ne rend pas la prediction fictive.
            explanation = None
            if include_gradcam:
                target = index if class_index is None else class_index
                explanation = self._explain(
                    tensor, geometry, logits, target, context_id
                )

            self._check_model()
            return {"prediction": prediction, "gradcam": explanation}

    def _explain(self, tensor, geometry, logits, target, context_id):
        # Conserver les memes versions et le meme contexte de requete.
        common = {
            "class_index": target,
            "class_label": self._labels[target],
            **self._versions,
            "context_id": context_id,
            "geometry": geometry,
            "warning": WARNING,
        }

        def unavailable(reason):
            return {**common, "status": "unavailable", "error_code": reason,
                    "pass_logits": None, "heatmap": None, "valid_mask": None}

        # Calculer la carte brute, sans modifier les poids.
        try:
            cam = compute_gradcam(self._model, tensor, class_index=target)
        except (ValueError, TypeError, RuntimeError):
            return unavailable("CAM_COMPUTATION")

        # Comparer les deux passes avant de livrer une carte.
        try:
            if cam["class_index"] != target:
                return unavailable("CAM_PARITY")
            torch.testing.assert_close(cam["logits"], logits.detach().cpu(),
                                       rtol=1e-5, atol=1e-6)
        except (AssertionError, KeyError, TypeError):
            return unavailable("CAM_PARITY")

        # Projeter la carte sur l'image originale, hors padding.
        # prepare_local_pixels garantit un letterbox sans rotation/crop.
        try:
            h, w = geometry["canonical_hw"]
            left, top, right, bottom = geometry["model_valid_rect"]
            projection = project_gradcam(
                cam["raw_cam_224"], original_height=h, original_width=w,
                resized_height=bottom-top, resized_width=right-left,
                pad_top=top, pad_left=left
            )
        except (ValueError, TypeError, RuntimeError, KeyError):
            return unavailable("CAM_GEOMETRY")

        if projection["status"] != "available":
            return unavailable(projection["reason"])

        return {
            **common,
            "status": "ok",
            "pass_logits": cam["logits"][0].tolist(),
            "heatmap": projection["heatmap"],
            "valid_mask": projection["valid_mask"],
            "error_code": None,
        }
