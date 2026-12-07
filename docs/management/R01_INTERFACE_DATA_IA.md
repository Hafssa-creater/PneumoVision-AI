# R01 — Interface Data–IA unique

Date : 7 décembre 2026. Base connue : commit `976a3e2` (rapport utilisateur). Ce complément ajoute une interface de consommation ; il ne remplace ni les contrats Data/IA ni les modules existants.

## Utilisation sur le poste Data

Depuis la racine du dépôt et dans `.venv` :

```powershell
python scripts/data_ai.py
python -m pytest tests/data/test_data_ai.py -q
```

La première commande vérifie l'interface sur une fixture synthétique (un batch par partition) et l'identité SHA-256 des deux Parquet déjà créés dans `data/gold/candidate_v1/`. Elle ne relit aucune radiographie, ne refait pas le splitting, n'écrit aucun Gold réel et ne lit pas les fichiers de test. Si les fichiers Gold sont modifiés ou une nouvelle version est créée, ne pas modifier les empreintes en aveugle : utiliser une version de référence documentée.

Sur un clone sans données privées, `python scripts/data_ai.py --skip-candidate` crée si nécessaire la fixture synthétique dans `data/tmp/academic_local_synthetic_v1` et contrôle l'interface.

## Utilisation par M2 (depuis la racine)

```python
from scripts.data_ai import build_loaders

loaders = build_loaders(mode="synthetic")
X, y, metadata = next(iter(loaders["train"]))
```

Exécuter au préalable `python scripts/data_ai.py --skip-candidate` sur un clone neuf. `X` : float32 CPU `[B,3,224,224]` ; `y` : int64 `[B]`, valeurs 0–2 ; `metadata` : dictionnaire des sept champs contractuels. Batch size 4, workers 0, dernier batch conservé. Mode synthétique : classes artificielles toy_a/b/c, aucune métrique médicale. Les tests interne et externe ne sont pas accessibles via cette interface.

Le mode `real` utilise le lecteur canonique existant sans modification. Il exige les arguments nommés `view_dir`, `data_root`, `mapping_path`, `preprocess_path`, `public_key`, `fingerprint`, `grant_path`, `environment_ref`, issus de la release et des accès réellement établis. Aucun fallback automatique vers synthétique ou candidat. Le Gold candidat ne contient pas les chemins d'images ni le schéma de vue canonique et n'est donc pas une entrée d'entraînement de cette fonction. Les fichiers et rapports médicaux restent privés. Pour une release réelle autorisée, l'acceptation complète reste `python scripts/verify_data_delivery.py loaders` avec les arguments correspondants. Ne pas fabriquer les arguments manquants.

## Résultats et limites

Rapports locaux antérieurs : 25 675 candidats (RSNA 25 362, CheXpert 182, VinBigData 131), 0 échec pixel QC, 0 collision exacte normalisée détectée ; train 17 882, val 3 831, test interne 3 831, externe 131. 5 429 batches candidats validés. Indépendance patient intersources et absence de quasi-copies non démontrées. Gold candidat matérialisé, aucune release canonique réelle ni lecteur canonique réel validés à ce jour.

Dans le conteneur de préparation : 10 nouveaux tests réussis, commande `python scripts/data_ai.py --skip-candidate` réussie sur fixtures. Aucune donnée réelle accessible ici ; pas de test de l'identité des vrais fichiers, pas de test du lecteur réel dans cette session (PyArrow/pydicom absents). Aucun entraînement. Le profil synthétique et le contrôle d'empreintes simulé sont les seuls nouveaux résultats.

## Continuité

Fichiers ajoutés : `scripts/data_ai.py`, `tests/data/test_data_ai.py`, présent document. Aucun fichier existant à remplacer. Ajouter à STATUS.md : interface unifiée créée, mode synthétique testé ici (10 tests), validation locale à consigner après exécution. DECISIONS.md : choix d'une interface unique avec modes explicites et aucun accès aux tests ; aucun changement aux contrats, aux classes, aux partitions, aux droits ou aux gardes. Critère d'acceptation de cette livraison de code : tests locaux et commande d'intégration réussis, fichiers suivis dans Git après revue. Clôture médicale réelle : non acquise ; lecteur opérationnel à valider sur la release effective. Prochaine action : exécuter les deux commandes, transmettre uniquement le code et les instructions après revue du contenu.
