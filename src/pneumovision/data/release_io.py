"""Manifest I/O primitives. No automatic admission or operational release creation."""
import hashlib
from pathlib import Path
from .manifest_schema import schemas


def sha256_file(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def checked_table(rows, kind):
    import pyarrow as pa
    schema = schemas()[kind]
    if not rows or any(set(r) != set(schema.names) for r in rows):
        raise ValueError('Empty table or incomplete schema')
    table = pa.Table.from_pylist(rows, schema=schema)
    def check(value, field):
        if value is None:
            if not field.nullable:
                raise ValueError('Missing required field: ' + field.name)
            return
        if pa.types.is_struct(field.type):
            for f in field.type:
                check(value[f.name], f)
        elif pa.types.is_list(field.type):
            for item in value:
                check(item, field.type.value_field)
    for row in table.to_pylist():
        for field in schema:
            check(row[field.name], field)
    if kind != 'access' and len(set(table['image_id'].to_pylist())) != table.num_rows:
        raise ValueError('Duplicate image')
    return table


def write_fixture_manifest(rows, kind, path):
    """Write only fictitious manifests, never promote actual worklist rows."""
    import pyarrow.parquet as pq
    if kind not in ('bronze', 'silver', 'gold'):
        raise ValueError('Fixture image manifest expected')
    if any(r.get('source') != 'toy_internal' or not str(r.get('image_id', '')).startswith('toy-') for r in rows):
        raise PermissionError('Real manifest generation requires approved provenance and release audit')
    table = checked_table(rows, kind)
    path = Path(path)
    if path.suffix != '.parquet':
        raise ValueError('Parquet required')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        pq.write_table(table, stream)
    return sha256_file(path)


def verify_digest(path, expected):
    if not isinstance(expected, str) or len(expected) != 64 or sha256_file(path) != expected:
        raise ValueError('SHA256 mismatch')
