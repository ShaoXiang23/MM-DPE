"""Actual frozen Editor forward and physical-view decoding, without training imports."""
from pathlib import Path
import json
import numpy as np
import torch
from .inputs import FIELDS, load_package
from .io import sha256, rttm_text, write_new
from .models.editor import ConfidenceEditor
from .decoding import geometry, posterior_moments, pool_views


@torch.inference_mode()
def infer(package, metadata, checkpoint, checkpoint_sha256, output, device='cpu', batch_centers=24):
    if batch_centers<1:raise ValueError('batch_centers must be positive')
    if Path(output).exists() or Path(str(output)+'.json').exists():
        raise FileExistsError('Choose an unused prediction output path')
    if sha256(checkpoint)!=checkpoint_sha256:
        raise ValueError('Checkpoint SHA256 does not match the selected scheme')
    arrays,meta=load_package(package,metadata)
    cpu={k:torch.from_numpy(v) for k,v in arrays.items()}
    n,k,t=cpu['draft'].shape
    net=ConfidenceEditor().to(device).eval().requires_grad_(False)
    saved=torch.load(checkpoint,map_location='cpu',weights_only=True)
    state=saved['model'] if isinstance(saved,dict) and 'model' in saved else saved
    net.load_state_dict(state,strict=True)
    for name,buffer in net.named_buffers():
        if not torch.isfinite(buffer).all() or (name.endswith('_std') and (buffer<=0).any()):
            raise ValueError('Invalid frozen normalization buffer: '+name)
    d={'draft':cpu['draft'],'editable':cpu['editable'],'candidate_mask':cpu['candidate_mask'],
       'arrays':{'starts':arrays['starts']},
       'prediction':{'owned_intervals':cpu['owned_intervals']}}
    geo=geometry(d,meta['duration_samples'])
    margins=torch.empty(n,k,t)
    for lo in range(0,n,batch_centers):
        centers=np.arange(lo,min(n,lo+batch_centers))
        padded=np.pad(centers,(0,batch_centers-len(centers)),mode='edge')
        ix=(padded[:,None]+np.arange(-1,2)[None]).clip(0,n-1).reshape(-1)
        batch={name:cpu[name][ix].to(device) for name in FIELDS}
        batch['editable']=geo['editable'][ix].to(device)
        margin,_=net(batch)
        if not torch.isfinite(margin).all():raise ValueError('Nonfinite neural outputs')
        margins[lo:lo+len(centers)]=margin[1::3][:len(centers)].cpu()
    valid=cpu['candidate_mask'][:,None].expand(-1,t,-1).reshape(-1,k)
    draft=cpu['draft'].transpose(1,2).reshape(-1,k)
    editable=geo['editable'].transpose(1,2).reshape(-1,k)
    prior=cpu['primary_count'].clamp_min(1e-6).log().reshape(-1,4)
    m=margins.transpose(1,2).reshape(-1,k)
    ips,cps=[],[]
    for lo in range(0,len(m),512):
        ip,cp=posterior_moments(m[lo:lo+512],valid[lo:lo+512],prior[lo:lo+512],draft[lo:lo+512],editable[lo:lo+512])
        ips.append(ip.numpy());cps.append(cp.numpy())
    edges,pred,stats=pool_views(geo,np.concatenate(ips),np.concatenate(cps),d)
    if not (stats['coverage']>0).all():raise ValueError('Uncovered physical time')
    write_new(output,rttm_text(meta['recording_id'],meta['speaker_ids'],edges,pred))
    receipt={'schema':meta['schema'],'checkpoint_sha256':checkpoint_sha256,
             'package_sha256':sha256(package),'metadata_sha256':sha256(metadata),
             'prediction_sha256':sha256(output),'windows':n,'candidates':k,
             'decoder':'original physical-view capacity3 unit-DER Bayes risk',
             'reference_reads':0,'training':False}
    write_new(str(output)+'.json',json.dumps(receipt,indent=2)+'\n')
    return receipt

