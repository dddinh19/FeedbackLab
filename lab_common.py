"""Small shared utilities for reproducible experiments and safe local artifacts."""
from __future__ import annotations
import csv
import hashlib
import json
import platform
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    tmp.replace(path)


def read_json(path):
    return json.loads(Path(path).read_text())


def write_csv(path, rows, columns=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    if not rows and not columns:
        raise ValueError('Empty CSV requires explicit columns')
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def file_hash(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def manifest(project, paths, config, data_kind):
    source = {str(p.relative_to(ROOT)): file_hash(p) for p in
              sorted((ROOT / project).glob('*.py'))}
    source['lab_common.py'] = file_hash(ROOT / 'lab_common.py')
    return {'project': project, 'data_kind': data_kind, 'config': config,
            'input_sha256': {Path(p).name: file_hash(p) for p in paths},
            'source_sha256': source, 'python': platform.python_version(),
            'numpy': np.__version__,
            'hardware': platform.platform(), 'seed': config.get('seed', 42)}


def render_table(rows, columns):
    out = ['| ' + ' | '.join(columns) + ' |', '| ' + ' | '.join(['---'] * len(columns)) + ' |']
    for row in rows:
        out.append('| ' + ' | '.join(f'{row[c]:.4f}' if isinstance(row[c], float)
                                    else str(row[c]) for c in columns) + ' |')
    return '\n'.join(out)


def load_table(path):
    """CSV is dependency-free; Parquet requires a compatible optional PyArrow."""
    path = Path(path)
    if path.suffix == '.parquet':
        try:
            import pyarrow.parquet as pq
            return pq.read_table(path).to_pylist()
        except (ImportError, ValueError, AttributeError) as exc:
            raise ValueError('Parquet needs a NumPy-compatible pyarrow installation; use CSV or install pyarrow>=18 in an isolated environment.') from exc
    with path.open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f'Invalid or duplicate CSV headers in {path}')
        rows = list(reader)
        if any(None in row or any(v is None for v in row.values()) for row in rows):
            raise ValueError(f'Malformed CSV rows in {path}')
        return rows
