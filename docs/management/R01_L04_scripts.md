# R01 — L04 : scripts d'automatisation (synthétique)

L03 : compilation, imports, forme float32 et sept clés confirmés par la sortie locale transmise. L04 ajoute `scripts/prepare_data.py` et `scripts/freeze_splits.py` sans modifier les configurations ou modules précédents.

Exécuter à la racine du dépôt : `python scripts/prepare_data.py`, `python scripts/freeze_splits.py`, `python scripts/freeze_splits.py --verify`. Sorties JSON exclusivement dans `data/tmp/l04_synthetic/` ; aucun fichier médical lu. Les fixtures restent en mémoire et sont régénérées à chaque préparation. Le manifeste fictif est conservé si identique ; aucun écrasement d'une version différente. Le gel de démonstration contrôle les hashes du manifeste et des trois YAML ; il ne fournit ni signature, ni ACL, ni attestation de confiance, ni gel contractuel des données réelles.

Tests effectués dans un dépôt temporaire avec les archives L01–L03 : préparation 120 fixtures (84 train, 18 val, 18 test interne), premier batch train/val [4,3,224,224], gel et vérification, répétition de la préparation, détection d'une modification du manifeste. Validation Windows locale restante.

Décisions : aucune ratification nouvelle. DQ01–DQ04, références de droits par usage, lecteurs réels, manifestes Parquet et protections des tests restent à résoudre. Ne pas activer le mode réel. Le choix JSON est exclusivement pédagogique et ne change pas Data V1.1.

Après validation : reporter ce bilan dans STATUS.md local sans écraser l'historique ; DECISIONS.md inchangé. Prochain lot L05 : tests unitaires et intégration. Ne pas publier les données, sorties privées ou secrets.
