"""Recompute the NASWOT ReLU-code kernel on the historical controlled Digits splits."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
root=Path(__file__).resolve().parents[1]
ref=pd.read_csv(root/'benchmarks/data/naswot_reference.csv')
images,labels=load_digits(return_X_y=True)
images=(images.reshape(-1,8,8)/16).astype(np.float32)
out=[]
for split,t in ref.groupby('split'):
    remaining=np.arange(len(labels))
    for step,count in enumerate([900,200]):
        support,remaining=train_test_split(remaining,train_size=count,stratify=labels[remaining],
                                           random_state=810+100*split+step)
    batch=images[support[:64]]
    for r in t.itertuples():
        k=r.k
        w=np.random.default_rng(r.seed).normal(0,np.sqrt(2)/k,(k*k,r.channels)).astype('float32')
        padded=np.pad(batch,[(0,0),(k//2,k//2),(k//2,k//2)])
        windows=np.lib.stride_tricks.sliding_window_view(padded,(k,k),axis=(1,2))
        gates=(np.ascontiguousarray(windows.reshape(64,64,k*k))@w>0).reshape(64,-1)
        # Count equal signs directly, a separate implementation of the activation kernel.
        K=np.stack([(gates==g).sum(axis=1) for g in gates]).astype(float)
        value=np.linalg.slogdet(K+1e-6*np.eye(64))[1]
        out.append([split,k,r.channels,r.seed,value,r.naswot,abs(value-r.naswot)])
result=pd.DataFrame(out,columns=['split','kernel','channels','seed','recomputed','historical','absolute_error'])
result.to_csv(root/'results/raw/naswot_reproduction.csv',index=False)
assert len(result)==81 and result.absolute_error.max()<1e-6
print('NASWOT comparisons',len(result),'max abs error',result.absolute_error.max())
