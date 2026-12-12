"""Visualisations Grad-CAM locales sur Validation uniquement."""
import argparse
import hashlib
import json
import random
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import torch

from scripts.evaluate_model import load_config, load_frozen_model
from scripts.train_model import development_files, hashes, file_sha256
from scripts.data_ai import build_loaders
from pneumovision.data.plan_a_builder import local
from pneumovision.data.validate import audit_pixels
from pneumovision.data.pixel_readers import decode_chexpert_bytes
from pneumovision.inference.preprocessing import decode_rsna_candidate
from pneumovision.inference.candidate_transform import transform_candidate_pixels
from pneumovision.explainability.gradcam import compute_gradcam
from pneumovision.explainability.cam_geometry import project_gradcam

ROOT = Path(__file__).resolve().parents[1]
NAMES = {0: 'Absence d’anomalie annotée', 1: 'Opacité pulmonaire cible',
         2: 'Autres anomalies annotées'}


def select_examples(dataset):
    """Choisir un exemple par (source, classe), sans lire de pixels."""
    # Utiliser uniquement les lignes du Dataset de validation deja valide.
    rows = getattr(dataset, 'rows', None)
    if getattr(dataset, 'split', None) != 'val' or rows is None or len(rows) != len(dataset):
        raise RuntimeError('Interface Dataset local a verifier (rows/split)')
    groups = {}
    for i, row in enumerate(rows):
        if row.get('split') != 'val' or row.get('source') not in ('rsna', 'chexpert'):
            raise PermissionError('Ligne hors Validation autorisee')
        label = row.get('harmonized_label')
        if type(label) is not int or label not in NAMES:
            raise ValueError('Label incompatible')
        groups.setdefault((row['source'], label), []).append(i)
    rng = random.Random(42)
    return [rng.choice(groups[key]) for key in sorted(groups)]


def prepare_example(dataset, index, data_root):
    """Reutiliser le Dataset puis verifier la parite du pretraitement."""
    expected, label, meta = dataset[index]
    row = dataset.rows[index]
    if meta['split'] != 'val' or meta['source'] != row['source'] or meta['image_id'] != row['image_id']:
        raise RuntimeError('Metadonnees incompatibles')
    if int(label.item()) != row['harmonized_label']:
        raise RuntimeError('Label incompatible')
    # Respecter exactement les deux branches du LocalDataset.
    if dataset.split != 'val' or row.get('split') != 'val':
        raise PermissionError('Visualisation hors Validation interdite')
    if Path(dataset.root).resolve() != Path(data_root).resolve():
        raise RuntimeError('Racine Dataset incompatible')
    digest = row['source_sha256']

    if row['source'] == 'rsna':
        # RSNA : le manifeste reference un fichier DICOM individuel.
        path = local(dataset.root, row['image_path'])
        if path.stat().st_size != row['file_size_bytes'] or file_sha256(path) != digest:
            raise RuntimeError('Identite RSNA incompatible')
        pixels, _, _ = decode_rsna_candidate(path)
        # Verifier le fichier une seconde fois apres decodage.
        if path.stat().st_size != row['file_size_bytes'] or file_sha256(path) != digest:
            raise RuntimeError('Fichier RSNA modifie pendant la lecture')

    elif row['source'] == 'chexpert':
        # CheXpert : le hash porte sur les octets de l'image en cache,
        # pas sur le fichier conteneur ni sur sa taille.
        raw = dataset.cache[row['image_id']]
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RuntimeError('Identite CheXpert incompatible')
        pixels = decode_chexpert_bytes(raw)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RuntimeError('Octets CheXpert modifies pendant la lecture')

    else:
        raise PermissionError('Source non autorisee pour la visualisation')

    # Memes controles sur les pixels decodes que dans LocalDataset._sample.
    pixel_hash = audit_pixels(pixels)['pixel_hash']
    if pixel_hash != row['pixel_hash']:
        raise RuntimeError('Empreinte des pixels incompatible')
    if tuple(pixels.shape[:2]) != (row['height'], row['width']):
        raise RuntimeError('Dimensions originales incompatibles')

    # Reutiliser la transformation officielle de notre profil local.
    tensor, geometry = transform_candidate_pixels(pixels, split='val')
    torch.testing.assert_close(tensor, expected, rtol=0, atol=0)
    # Image de reference dans le repere original, sans normalisation ImageNet.
    original = np.asarray(pixels)
    if original.ndim == 3:
        original = original[:, :, 0]
    original = original.astype(np.float32)
    original = (original - original.min()) / (original.max() - original.min())
    h, w = geometry['raw_hw']
    nh, nw = geometry['resized_hw']
    if original.shape != (h, w) or tuple(geometry['model_hw']) != (224, 224):
        raise RuntimeError('Geometrie incompatible')
    return tensor.unsqueeze(0), original, geometry, int(label.item()), meta['source']


def save_example(model, dataset, index, data_root, output, number):
    """Calculer une carte et sauvegarder une figure privee sans identifiant."""
    x, original, g, label, source = prepare_example(dataset, index, data_root)
    with torch.no_grad():
        logits = model(x)
    cam = compute_gradcam(model, x)  # expliquer la classe predite
    torch.testing.assert_close(cam['logits'], logits.cpu(), rtol=1e-5, atol=1e-6)
    pred = int(logits.argmax(dim=1).item())
    if cam['class_index'] != pred or cam['predicted_class'] != pred:
        raise RuntimeError('Classe expliquee incompatible')
    h, w = g['raw_hw']
    nh, nw = g['resized_hw']
    result = project_gradcam(cam['raw_cam_224'], original_height=h, original_width=w,
                             resized_height=nh, resized_width=nw,
                             pad_top=g['top'], pad_left=g['left'])
    # Ne jamais colorer une carte constante ou indisponible.
    fig, axes = plt.subplots(1, 3, figsize=(13, 5), constrained_layout=True)
    try:
        axes[0].imshow(original, cmap='gray', vmin=0, vmax=1)
        axes[0].set_title('Radiographie (pixels décodés)')
        if result['status'] == 'available':
            heatmap = result['heatmap'].numpy()
            mask = result['valid_mask'].numpy()
            heatmap = np.ma.masked_where(~mask, heatmap)
            image = axes[1].imshow(heatmap, cmap='turbo', vmin=0, vmax=1)
            fig.colorbar(image, ax=axes[1], fraction=.046, pad=.04)
            axes[1].set_title('Grad-CAM normalisée')
            axes[2].imshow(original, cmap='gray', vmin=0, vmax=1)
            axes[2].imshow(heatmap, cmap='turbo', vmin=0, vmax=1,
                           alpha=np.where(mask, 0.45 * heatmap.filled(0), 0))
            axes[2].set_title('Superposition')
        else:
            axes[1].text(.5, .5, 'Carte indisponible\n' + str(result['reason']),
                         ha='center', va='center', transform=axes[1].transAxes)
            axes[2].imshow(original, cmap='gray', vmin=0, vmax=1)
            axes[2].set_title('Sans superposition')
        for ax in axes:
            ax.axis('off')
        fig.suptitle(f'Validation – {source.upper()} | Réel : {label} | Prédit : {pred}\n'
                     f'Classe expliquée : {pred} ({NAMES[pred]}) – prototype non clinique', fontsize=12)
        name = f'example_{number:02d}.png'
        fig.savefig(output / name, dpi=300)
    finally:
        plt.close(fig)
    print(f'{name} : {result["status"]} | {source} | reel={label} | predit={pred}')
    return {'figure': name, 'source': source, 'true_class': label, 'predicted_class': pred,
            'explained_class': pred, 'status': result['status'], 'reason': result['reason'],
            'target_layer': cam['target_layer'], 'activation_point': cam['activation_point'],
            'implementation_version': cam['implementation_version']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm-local-visualization', action='store_true',
                        help='Confirmer les droits de visualisation privee des images de Validation')
    args = parser.parse_args()
    if not args.confirm_local_visualization:
        raise PermissionError('Droits de visualisation locale a confirmer')
    config = load_config()
    data_root, preprocess, paths = development_files(config)
    before = hashes(paths)
    device = torch.device('cpu')
    selected = config['selection']['selected_model']
    if selected != 'fine_tuning':
        raise RuntimeError('Modele selectionne incompatible')
    model_config = config['models'][selected]
    model = load_frozen_model(model_config, config, device)
    state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    loaders = build_loaders(mode='real', profile=config['data']['profile'],
                            batch_size=4, data_root=data_root, preprocess_path=preprocess)
    if set(loaders) != {'train', 'val'}:
        raise RuntimeError('Interface de developpement incompatible')
    dataset = loaders['val'].dataset
    indices = select_examples(dataset)
    if not indices:
        raise RuntimeError('Aucun exemple disponible')
    output = ROOT / 'artifacts' / 'gradcam' / datetime.now().strftime('validation_%Y%m%d_%H%M%S_%f')
    output.mkdir(parents=True, exist_ok=False)
    # Aucun score de test ni aucune ligne des partitions reservees ne sont lus.
    results = [save_example(model, dataset, i, data_root, output, n)
               for n, i in enumerate(indices, 1)]
    if any(not torch.equal(v, state[k]) for k, v in model.state_dict().items()):
        raise RuntimeError('Etat modele modifie')
    if any(p.grad is not None for p in model.parameters()):
        raise RuntimeError('Gradient accumule')
    if hashes(paths) != before or file_sha256(ROOT / model_config['checkpoint']) != model_config['sha256']:
        raise RuntimeError('Provenance modifiee')
    # Rapport prive : pas de chemin source, ID patient ou ID image.
    report = {'split': 'val', 'selection_seed': 42, 'selection': 'one_per_source_class',
              'checkpoint_sha256': model_config['sha256'], 'examples': results,
              'limitations': 'Visualisations exploratoires non cliniques; pas de test de localisation.'}
    (output / 'summary.json').write_text(json.dumps(report, indent=2, ensure_ascii=False,
                                                    allow_nan=False), encoding='utf-8')
    print(f'\n{len(results)} FIGURES GENEREES')
    print('Parite, poids et provenance : OK')
    print('Dossier :', output)


if __name__ == '__main__':
    main()
