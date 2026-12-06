# Correctif L07 — reprise CheXpert

46 tests locaux réussis (8,78 s). Première worklist : RSNA 25 362 candidats, CheXpert 0 ; 1 803 échecs de lecture. Le lecteur imposait ndim=2 contrairement au notebook. Cause exacte sur les données locales encore à confirmer. Le correctif accepte PNG/JPEG gris ou RGB, conserve la forme originale pour le hash, produit des compteurs de causes sans identifiants. Aucun changement du mapping. Les empreintes de pixels RGB et gris ne sont pas directement équivalentes ; une revue de comparabilité intersource reste nécessaire.

Conserver v1 et clé privée, créer worklist_v2.jsonl par reprise CheXpert seulement ; réévaluer les doublons sur les empreintes RSNA existantes et CheXpert nouvelles. Vérifier que les données RSNA et la table privée n'ont pas changé depuis la première exécution. Ne pas envoyer les tables, hashes individuels ou clé. Aucun Gold, pas d'admission, pas de test externe. Les paramètres de droits et le mapping restent à ratifier.

Commandes : git check-ignore data/tmp/l07_private_worklist/worklist_v2.jsonl ; python -m pytest tests/data tests/integration/test_data_pipeline.py -q ; python scripts/retry_l07_chexpert.py --confirm-private-derived-audit.

STATUS : L07.2 reprise technique en cours. DECISIONS : aucun changement canonique ; acceptation technique RGB candidate, recette finale à valider. Tests réels de reprise non exécutés ici.
