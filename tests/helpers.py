import numpy as np


def package_arrays():
    rng=np.random.default_rng(73);n,k,t=3,3,16
    a={}
    shapes={'h_temporal':(n,t,256),'composition_affinity':(n,t,16),
      'prototype_vectors':(n,k,256),'primary_similarity':(n,k),'secondary_similarity':(n,k),
      'secondary_rank':(n,k),'semantic_raw':(n,t,772),'X':(n,k,t,109),'context':(n,k,t,7,127)}
    for key,shape in shapes.items():a[key]=rng.normal(0,.2,shape).astype('float32')
    a['draft']=np.zeros((n,k,t),bool);a['draft'][:,0,:]=True
    a['candidate_mask']=np.ones((n,k),bool);a['prototype_present']=np.ones((n,k),bool)
    a['editable']=np.ones((n,k,t),bool);a['context_valid']=rng.random((n,k,t,7))>.2
    a['primary_probability']=rng.uniform(.05,.95,(n,k,t)).astype('float32')
    for key in ['count_probs','primary_count']:
        x=rng.uniform(.1,1,(n,t,4)).astype('float32');a[key]=x/x.sum(-1,keepdims=True)
    a['starts']=np.array([0,7680,15360],np.int64)
    duration=40001
    own=np.zeros((n,t,2),np.int64)
    for i,s in enumerate(a['starts']):
        for j in range(t):
            left=int(s)+j*1920;right=min(left+1920,duration)
            boundary=int(a['starts'][i+1]) if i+1<n else duration
            if left<boundary and right>left:own[i,j]=[left,min(right,boundary)]
    a['owned_intervals']=own
    meta={'schema':'msdwild_editor_v1','recording_id':'synthetic','speaker_ids':['A','B','C'],'sample_rate':16000,'duration_samples':duration}
    return a,meta

