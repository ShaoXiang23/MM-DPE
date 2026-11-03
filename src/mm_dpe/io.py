"""Small, reference-free RTTM and local-file helpers."""
from pathlib import Path
import hashlib
import re
import numpy as np


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def safe_id(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', value):
        raise ValueError('Recording/speaker IDs must be nonempty ASCII tokens.')
    return value


def rttm_text(recording, speaker_ids, edges, active, sample_rate=16000):
    """Merge adjacent sample intervals without changing physical boundaries."""
    safe_id(recording)
    if sample_rate <= 0:
        raise ValueError('sample_rate must be positive')
    edges = np.asarray(edges)
    active = np.asarray(active, dtype=bool)
    if edges.ndim != 1 or active.shape != (len(edges)-1, len(speaker_ids)):
        raise ValueError('Timeline shape mismatch')
    if not np.isfinite(edges).all() or edges[0] < 0 or not np.all(np.diff(edges) > 0):
        raise ValueError('Timeline edges must be finite, increasing and nonnegative')
    rows=[]
    for j, speaker in enumerate(speaker_ids):
        safe_id(speaker)
        flags=np.r_[False, active[:, j], False].astype(np.int8)
        starts=np.flatnonzero(np.diff(flags)==1)
        ends=np.flatnonzero(np.diff(flags)==-1)
        for a,b in zip(starts,ends):
            start=float(edges[a])/sample_rate
            duration=float(edges[b]-edges[a])/sample_rate
            rows.append((start,speaker,f'SPEAKER {recording} 1 {start:.8f} {duration:.8f} <NA> <NA> {speaker} <NA> <NA>'))
    return '\n'.join(row[2] for row in sorted(rows)) + ('\n' if rows else '')


def write_new(path, text):
    """Do not overwrite an earlier prediction by accident."""
    path=Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)

