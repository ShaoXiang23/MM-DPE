"""Validate a reference-free, expanded per-recording Editor feature package."""
from pathlib import Path
import json
import numpy as np
from .io import safe_id

FIELDS = ('draft', 'candidate_mask', 'h_temporal', 'count_probs',
          'composition_affinity', 'prototype_vectors', 'prototype_present',
          'primary_similarity', 'secondary_similarity', 'secondary_rank',
          'semantic_raw', 'editable', 'X', 'context', 'context_valid',
          'primary_probability')
BOOL_FIELDS={'draft','candidate_mask','prototype_present','editable','context_valid'}
EXTRA={'starts','owned_intervals','primary_count'}


def validate_arrays(a, meta):
    if set(a)!=set(FIELDS)|EXTRA:
        raise ValueError(f'Unexpected or missing fields: {set(a) ^ (set(FIELDS)|EXTRA)}')
    if set(meta) != {'schema','recording_id','speaker_ids','sample_rate','duration_samples'}:
        raise ValueError('Metadata must contain exactly the documented five fields')
    if meta['schema']!='msdwild_editor_v1' or meta['sample_rate']!=16000:
        raise ValueError('This adapter supports the frozen MSDWild 16 kHz schema only')
    if type(meta['duration_samples']) is not int or meta['duration_samples']<=0:
        raise ValueError('duration_samples must be a positive integer')
    safe_id(meta['recording_id'])
    if a['draft'].ndim!=3:
        raise ValueError('draft must have shape [N,K,16]')
    n,k,t=a['draft'].shape
    if n<1 or not 1<=k<=12 or t!=16:
        raise ValueError('Expected N>=1, 1<=K<=12 and T=16')
    speakers=meta['speaker_ids']
    if not isinstance(speakers,list) or len(speakers)!=k or len(set(speakers))!=k:
        raise ValueError('speaker_ids must match the unique candidate order')
    for speaker in speakers:safe_id(speaker)
    shapes={'draft':(n,k,16),'candidate_mask':(n,k),'h_temporal':(n,16,256),
      'count_probs':(n,16,4),'composition_affinity':(n,16,16),
      'prototype_vectors':(n,k,256),'prototype_present':(n,k),
      'primary_similarity':(n,k),'secondary_similarity':(n,k),'secondary_rank':(n,k),
      'semantic_raw':(n,16,772),'editable':(n,k,16),'X':(n,k,16,109),
      'context':(n,k,16,7,127),'context_valid':(n,k,16,7),
      'primary_probability':(n,k,16),'primary_count':(n,16,4),
      'starts':(n,), 'owned_intervals':(n,16,2)}
    for name,shape in shapes.items():
        x=a[name]
        if x.shape!=shape or x.dtype.kind not in 'bifu' or not np.isfinite(x).all():
            raise ValueError(f'Invalid shape, type or nonfinite values: {name}, expected {shape}')
        if name in BOOL_FIELDS and x.dtype!=np.bool_:
            raise ValueError(f'{name} must have Boolean dtype')
        if name not in BOOL_FIELDS|{'starts','owned_intervals'} and x.dtype!=np.float32:
            raise ValueError(f'{name} must have float32 dtype')
    if a['starts'].dtype.kind not in 'iu' or a['owned_intervals'].dtype.kind not in 'iu':
        raise ValueError('Geometry uses integer samples, not seconds or float indices')
    if not a['candidate_mask'].all():
        raise ValueError('Unpadded recording packages require all K candidates present')
    for name in ['count_probs','primary_count']:
        if (a[name]<0).any() or not np.allclose(a[name].sum(-1),1,atol=1e-5):
            raise ValueError(f'{name} must contain normalized count probabilities')
    if (a['primary_probability']<0).any() or (a['primary_probability']>1).any():
        raise ValueError('Primary activity probabilities must be in [0,1]')
    starts=a['starts'];own=a['owned_intervals'];duration=meta['duration_samples']
    if starts[0]!=0 or (np.diff(starts)<=0).any() or (starts>=duration).any():
        raise ValueError('Starts must increase from zero within the recording')
    present=own[...,1]>own[...,0]
    if not present.any() or (own<0).any() or (own>duration).any() or (own[...,1]<own[...,0]).any():
        raise ValueError('Invalid owned intervals')
    left=starts[:,None]+np.arange(16)[None]*1920
    right=np.minimum(left+1920,np.minimum(starts[:,None]+30720,duration))
    if ((own[...,0]<left)&present).any() or ((own[...,1]>right)&present).any():
        raise ValueError('Owned intervals must lie within their physical view cell')
    spans=own[present];spans=spans[np.argsort(spans[:,0])]
    if (spans[1:,0]<spans[:-1,1]).any():
        raise ValueError('Owned intervals overlap')
    # Physical views must cover the whole recording; no reference-VAD cropping.
    end=0
    for s in starts:
        if s>end:raise ValueError('Physical view coverage contains a gap')
        end=max(end,min(int(s)+30720,duration))
    if end!=duration:raise ValueError('Physical views do not reach the end')
    forced=a['draft']&~a['editable']
    if (forced.sum(1)>3).any():
        raise ValueError('Immutable draft exceeds the frozen decoder capacity of three')
    return {'windows':n,'candidates':k,'duration_seconds':duration/16000,'reference_fields':False}


def load_package(path, metadata):
    with np.load(Path(path),allow_pickle=False) as data:
        arrays={k:data[k] for k in data.files}
    meta=json.loads(Path(metadata).read_text(encoding='utf-8'))
    validate_arrays(arrays,meta)
    return arrays,meta

