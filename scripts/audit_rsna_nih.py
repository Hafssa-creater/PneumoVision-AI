import json
from pathlib import Path

import pandas as pd

root = Path("data/metadata/rsna")
images_dir = Path(
    "data/bronze/rsna/stage_2/stage_2_train_images"
)

# 1. Charger la correspondance RSNA-NIH
with open(
    root / "pneumonia-challenge-dataset-mappings_2018.json",
    encoding="utf-8-sig",
) as file:
    mapping = pd.DataFrame(json.load(file))

# 2. Charger les métadonnées NIH
nih = pd.read_csv(
    root / "Data_Entry_2017_v2020.csv",
    usecols=["Image Index", "Patient ID", "Patient Age"],
    dtype={"Patient ID": "string"},
)

# 3. Recenser les images RSNA locales
rsna = pd.DataFrame({
    "rsna_id": [
        path.stem for path in images_dir.glob("*.dcm")
    ]
})

# 4. Préparer les clés de jointure
mapping["rsna_id"] = mapping["subset_img_id"].map(
    lambda value: Path(value).stem
)

mapping["nih_image"] = mapping["img_id"].map(
    lambda value: Path(value).stem + ".png"
)

# 5. Relier RSNA aux images NIH
joined = rsna.merge(
    mapping[["rsna_id", "nih_image"]],
    on="rsna_id",
    how="left",
    validate="one_to_one",
)

# 6. Récupérer les patients et les âges
joined = joined.merge(
    nih,
    left_on="nih_image",
    right_on="Image Index",
    how="left",
    validate="many_to_one",
)

# 7. Calculer les statistiques
patients = joined["Patient ID"].dropna()
patient_counts = patients.value_counts()

ages = pd.to_numeric(
    joined["Patient Age"], errors="coerce"
)

report = {
    "rsna_images": len(rsna),
    "matched_mapping": int(joined["nih_image"].notna().sum()),
    "matched_nih": int(joined["Image Index"].notna().sum()),
    "missing_patient_id": int(joined["Patient ID"].isna().sum()),
    "unique_patients": int(patients.nunique()),
    "patients_with_multiple_images": int(
        (patient_counts > 1).sum()
    ),
    "adult_candidates": int(ages.between(18, 120).sum()),
    "minor_candidates": int(ages.between(0, 17).sum()),
    "invalid_or_missing_age": int(
        (~ages.between(0, 120)).sum()
    ),
}

print(json.dumps(report, indent=2))