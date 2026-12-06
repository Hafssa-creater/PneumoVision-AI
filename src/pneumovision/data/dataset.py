"""Dataset et DataLoader de démonstration : fixtures en mémoire uniquement."""
import hashlib
from copy import deepcopy
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from .ingest import require_synthetic
from ..inference.preprocessing import transform_fixture

SIZE = 224
METADATA_KEYS = ("image_id", "source", "dataset_release_id", "mapping_version", "split_version", "preprocess_version", "split")

class FixtureDataset(Dataset):
    def __init__(self, table, images, split, data_config, preprocess_config, seed=42):
        require_synthetic(data_config)
        self.data_config = deepcopy(data_config)
        self.preprocess_config = deepcopy(preprocess_config)
        if split not in {"train", "val"}:
            raise ValueError("Seuls train et val fictifs sont autorisés")
        if table.empty or not table.source.eq("toy_internal").all() or not table.image_id.map(lambda x: isinstance(x, str) and x.startswith("toy-")).all():
            raise ValueError("Vue fictive obligatoire")
        if not table.split.isin(["train", "val"]).all():
            raise ValueError("Vue de développement uniquement")
        if table.image_id.duplicated().any():
            raise ValueError("Identifiant dupliqué")
        for key in ("patient_group_id", "source_sha256"):
            if not table[key].map(lambda x: isinstance(x, str) and bool(x.strip())).all() or table.groupby(key).split.nunique().gt(1).any():
                raise ValueError("Groupe absent ou fuite entre splits")
        for key in METADATA_KEYS:
            if not table[key].map(lambda value: isinstance(value, str) and bool(value)).all():
                raise ValueError("Métadonnée invalide")
        for key in ("dataset_release_id", "mapping_version", "split_version", "preprocess_version"):
            if table[key].nunique() != 1:
                raise ValueError("Versions incompatibles")
        if not table.preprocess_version.eq(preprocess_config.get("preprocess_version")).all():
            raise ValueError("Version preprocessing différente de la configuration")
        if not (table.quality_status.eq("pass").all()
                and table.label_status.eq("confirmed").all()
                and table.exclusion_reason.map(lambda value: isinstance(value, list) and not value).all()
                and table.harmonized_label.map(lambda value: isinstance(value, (int, np.integer)) and not isinstance(value, bool) and 0 <= value < 3).all()):
            raise ValueError("Occurrence non admissible")
        for key in ("study_id", "duplicate_cluster_id"):
            if key in table and table.dropna(subset=[key]).groupby(key).split.nunique().gt(1).any():
                raise ValueError("Fuite entre groupes connus")
        if "external_test_locked" not in table or not table.external_test_locked.map(lambda x: isinstance(x, (bool, np.bool_)) and not x).all():
            raise PermissionError("Occurrence externe ou statut inconnu")
        self.rows = table.loc[table.split.eq(split)].reset_index(drop=True).copy()
        if self.rows.empty:
            raise ValueError("Split vide")
        self.images = images
        self.split = split
        self.generator = torch.Generator().manual_seed(seed)

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        if isinstance(index, (bool, np.bool_)) or not isinstance(index, (int, np.integer)) or not 0 <= index < len(self):
            raise IndexError("Index hors limites")
        row = self.rows.iloc[index]
        try:
            png = self.images[row.image_id]
        except KeyError:
            raise ValueError("Fixture absente") from None
        if hashlib.sha256(png).hexdigest() != row.source_sha256:
            raise ValueError("Empreinte incohérente")
        image, _ = transform_fixture(png, self.split, self.data_config, self.preprocess_config, self.generator)
        if image.shape != (3, SIZE, SIZE) or image.dtype != torch.float32 or not torch.isfinite(image).all():
            raise ValueError("Tenseur invalide")
        target = torch.tensor(int(row.harmonized_label), dtype=torch.long)
        metadata = {key: row[key] for key in METADATA_KEYS}
        return image, target, metadata

def make_loader(dataset, batch_size=4, seed=42):
    """Chargement CPU, sans workers multiples, sans perdre le dernier batch."""
    if not isinstance(dataset, FixtureDataset):
        raise TypeError("FixtureDataset attendu")
    if type(batch_size) is not int or batch_size <= 0:
        raise ValueError("Batch size invalide")
    return DataLoader(dataset, batch_size=batch_size, shuffle=dataset.split == "train",
                      num_workers=0, drop_last=False,
                      generator=torch.Generator().manual_seed(seed))
