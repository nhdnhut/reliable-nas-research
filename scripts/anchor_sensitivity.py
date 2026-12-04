"""Nested history sensitivity with candidate IDs held fixed at their primary values."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from reliable_nas.panel import draw,panels
from reliable_nas.search import sweep,Oracle
rows=[]
for p in panels(ROOT):
    n={'timm':96,'fresh_digits':32}.get(p.dataset,24)
    m=len(p.names)
    for seed in range(42000,42040):
        a,ids=draw(p,seed,8,n)
        reserved=set(p.families[np.r_[a,ids]])
        extra=[]
        for i in np.random.default_rng(seed+2222).permutation(len(p.ids)):
            if p.families[i] not in reserved:
                extra.append(i)
                reserved.add(p.families[i])
            if len(extra)==8:break
        hist=np.r_[a,np.array(extra,dtype=int)]
        for h in sorted(set([2,4,8,len(hist)])):
            for k in [1,2]:
                for method in ['dp','hard']:
                    o=Oracle(p.scores[ids])
                    cells=sum(1 for _ in sweep(o,p.scores[hist[:h]],k,method,seed,[1]*m))
                    rows.append(dict(dataset=p.dataset,split=p.split,seed=seed,k=k,h=h,method=method,
                                 online_cells=cells,cold_cells=cells+h*m))
pd.DataFrame(rows).to_csv(ROOT/'results/raw/nested_anchors.csv.gz',index=False,compression={'method':'gzip','mtime':0})
