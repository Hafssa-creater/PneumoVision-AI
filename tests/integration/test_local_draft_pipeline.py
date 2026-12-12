"""Tests d'integration prives R02 : bundle local non promu.

Aucune radiographie reelle, aucun checkpoint de recherche, aucun reseau.
Les alterations sont effectuees uniquement sur des copies temporaires.
"""
import hashlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from PIL import Image

from pneumovision.inference.loader import load_local_draft, read_bundle, LIMITS
from pneumovision.inference.preprocessing import decode_local_image_bytes


# Empreinte observee lors du chargement reussi du 12/12/2026.
# Elle est fixee avant les tests, et non recalculee a partir d'un bundle altere.
MANIFEST_SHA = 'd746607353419cef0b1796b00049706f726974e8a0b496a922c53855a2b6042e'
VERSION = 'densenet121-finetuned-local-draft-01'
ROOT = Path(__file__).resolve().parents[2]
BUNDLE = (ROOT / 'artifacts' / 'runs'
          / 'densenet121_finetuned_20261212_092102_523752' / VERSION)


def encode(pixels, fmt):
    """Encoder en memoire une image synthetique."""
    buffer = io.BytesIO()
    Image.fromarray(pixels).save(buffer, format=fmt)
    return buffer.getvalue()


class LocalDraftPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Charger une seule fois le bundle local connu, sur CPU.
        cls.predictor = load_local_draft(
            BUNDLE, expected_manifest_sha256=MANIFEST_SHA,
            confirm_private_local=True)
        cls.pixels = np.random.default_rng(42).integers(
            0, 256, size=(400, 200), dtype=np.uint8)
        # Acces interne reserve au test : verifier l'invariance des poids.
        cls.initial_state = {k: v.clone() for k, v in
                             cls.predictor._model.state_dict().items()}

    @classmethod
    def tearDownClass(cls):
        # S'assurer que le bundle original n'a pas ete modifie.
        read_bundle(BUNDLE, MANIFEST_SHA)
        model = cls.predictor._model
        if any(not torch.equal(v, cls.initial_state[k])
               for k, v in model.state_dict().items()):
            raise AssertionError('Poids ou buffers modifies')
        if any(p.grad is not None or p.requires_grad for p in model.parameters()):
            raise AssertionError('Modele non gele ou gradients presents')
        if any(m.training for m in model.modules()):
            raise AssertionError('Modele hors eval')

    def check_prediction(self, result):
        # Contrat de sortie local : trois scores ordonnes et logits finis.
        prediction = result['prediction']
        self.assertEqual(prediction['status'], 'ok')
        self.assertEqual(prediction['model_version'], VERSION)
        self.assertEqual(prediction['mapping_version'], 'plan-a-scientific-local-v1')
        self.assertEqual(prediction['preprocess_version'], 'candidate_transform_v1')
        self.assertEqual(prediction['score_method'], 'softmax')
        self.assertIsNone(prediction['abstention_reason'])
        self.assertTrue(prediction['context_id'])
        self.assertTrue(prediction['warning'])
        scores = prediction['scores']
        self.assertEqual([s['class_index'] for s in scores], [0, 1, 2])
        self.assertEqual([s['class_label'] for s in scores], [
            "Absence d'anomalie annotee", 'Opacite pulmonaire cible',
            'Autres anomalies annotees'])
        logits = torch.tensor(prediction['logits'], dtype=torch.float32)
        self.assertEqual(tuple(logits.shape), (3,))
        self.assertTrue(bool(torch.isfinite(logits).all()))
        probabilities = torch.tensor([s['score'] for s in scores])
        self.assertTrue(bool(((probabilities >= 0) & (probabilities <= 1)).all()))
        self.assertAlmostEqual(float(probabilities.sum()), 1.0, places=6)
        torch.testing.assert_close(probabilities, logits.softmax(dim=0), rtol=1e-6, atol=1e-7)
        index = int(logits.argmax())
        self.assertEqual(prediction['predicted_index'], index)
        self.assertEqual(prediction['predicted_class'], scores[index]['class_label'])
        return prediction

    def test_01_png_jpeg_gradcam(self):
        # Comparer chaque format a ses propres pixels decodes (JPEG est avec perte).
        for fmt in ('PNG', 'JPEG'):
            with self.subTest(format=fmt):
                content = encode(self.pixels, fmt)
                result = self.predictor.predict_bytes(content, include_gradcam=True)
                prediction = self.check_prediction(result)
                reference = self.predictor.predict_pixels(decode_local_image_bytes(content))
                self.assertEqual(prediction['logits'], reference['prediction']['logits'])
                self.assertNotEqual(prediction['context_id'], reference['prediction']['context_id'])
                self.assertIsNone(reference['gradcam'])
                cam = result['gradcam']
                self.assertEqual(cam['status'], 'ok')  # fixtures deja validees sur ce modele
                self.assertIsNone(cam['error_code'])
                self.assertEqual(cam['class_index'], prediction['predicted_index'])
                self.assertEqual(cam['class_label'], prediction['predicted_class'])
                for key in ('context_id', 'model_version', 'mapping_version', 'preprocess_version'):
                    self.assertEqual(cam[key], prediction[key])
                torch.testing.assert_close(torch.tensor(cam['pass_logits']),
                                           torch.tensor(prediction['logits']), rtol=1e-5, atol=1e-6)
                self.assertEqual(cam['geometry']['canonical_hw'], (400, 200))
                self.assertEqual(cam['geometry']['model_valid_rect'], (56, 0, 168, 224))
                heatmap, mask = cam['heatmap'], cam['valid_mask']
                self.assertEqual(tuple(heatmap.shape), (400, 200))
                self.assertEqual(heatmap.dtype, torch.float32)
                self.assertTrue(bool(torch.isfinite(heatmap).all()))
                self.assertTrue(bool(((heatmap >= 0) & (heatmap <= 1)).all()))
                self.assertEqual(tuple(mask.shape), (400, 200))
                self.assertEqual(mask.dtype, torch.bool)
                self.assertTrue(bool(mask.all()))

    def test_02_reproductibilite_et_contextes(self):
        content = encode(self.pixels, 'PNG')
        first = self.predictor.predict_bytes(content)
        second = self.predictor.predict_bytes(content)
        a, b = self.check_prediction(first), self.check_prediction(second)
        self.assertEqual(a['logits'], b['logits'])
        self.assertEqual(a['scores'], b['scores'])
        self.assertNotEqual(a['context_id'], b['context_id'])
        self.assertIsNone(first['gradcam'])
        self.assertIsNone(second['gradcam'])

    def test_03_entrees_invalides(self):
        for content in (b'', b'invalid_image', encode(self.pixels, 'TIFF'),
                        encode(np.zeros((200, 200), dtype=np.uint8), 'PNG'),
                        encode(np.stack([self.pixels, np.zeros_like(self.pixels),
                                         self.pixels], axis=-1), 'PNG')):
            with self.assertRaises((ValueError, OSError)):
                self.predictor.predict_bytes(content)
        with self.assertRaises(ValueError):
            self.predictor.predict_pixels(self.pixels, include_gradcam=True, class_index=3)

    def assert_bundle_rejected(self, bundle, expected_hash=MANIFEST_SHA, confirm=True):
        # Aucun chargement de poids ne doit etre tente pour ces erreurs.
        with patch('pneumovision.inference.loader.torch.load',
                   side_effect=AssertionError('Deserialisation prematuree')) as load:
            with self.assertRaises((ValueError, OSError)):
                load_local_draft(bundle, expected_manifest_sha256=expected_hash,
                                 confirm_private_local=confirm)
            load.assert_not_called()

    def test_04_autorisation_locale_et_digest(self):
        self.assert_bundle_rejected(BUNDLE, confirm=False)
        self.assert_bundle_rejected(BUNDLE, expected_hash='0' * 64)

    def test_05_bundle_incomplet_ou_supplementaire(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / VERSION
            shutil.copytree(BUNDLE, copy)
            missing = copy / 'preprocess.json'
            original = missing.read_bytes()
            missing.unlink()
            self.assert_bundle_rejected(copy)
            missing.write_bytes(original)
            (copy / 'extra.txt').write_text('test', encoding='utf-8')
            self.assert_bundle_rejected(copy)

    def test_06_alteration_json_et_poids(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / VERSION
            shutil.copytree(BUNDLE, copy)
            config = copy / 'model_config.json'
            original = config.read_bytes()
            config.write_bytes(original + b' ')
            self.assert_bundle_rejected(copy)
            config.write_bytes(original)
            # Modifier un octet du poids sans changer sa taille.
            with (copy / 'model.pth').open('r+b') as file:
                first = file.read(1)
                self.assertEqual(len(first), 1)
                file.seek(0)
                file.write(bytes([first[0] ^ 1]))
            self.assert_bundle_rejected(copy)

    def test_07_integrite_original(self):
        raw, checks = read_bundle(BUNDLE, MANIFEST_SHA)
        self.assertEqual(set(raw), set(LIMITS) - {'checksums.sha256'})
        self.assertEqual(len(checks), 5)
        for name, content in raw.items():
            self.assertEqual(hashlib.sha256(content).hexdigest(), checks[name])


if __name__ == '__main__':
    unittest.main(verbosity=2)
