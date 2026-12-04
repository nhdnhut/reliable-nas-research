"""Independent trace checks and packed-distribution invariants using a separate cap oracle."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from reliable_nas.panel import panels,draw,SCALE

def direct(scores,size,k):
    values=np.sort(scores,axis=1)[:,:k].sum(axis=1)
    return np.array([np.max(values[size<=b]) for b in np.unique(size)])

def main():
    raw=ROOT/'results/raw'
    x=pd.read_csv(raw/'main_runs.csv.gz')
    tr=pd.read_csv(raw/'example_cell_traces.csv.gz')
    assert len(x)==16000 and x.exact.all()
    unique=['dataset','split','seed','h','k','method','weighted']
    assert not x.duplicated(unique).any()
    assert ((x.cold_cost-x.history_cost)==x.online_cost).all()
    ntrace=0
    for p in panels(ROOT):
        n={'timm':96,'fresh_digits':32}.get(p.dataset,24)
        q=tr[(tr.dataset==p.dataset)&(tr.split==p.split)]
        for (seed,k,method),tt in q.groupby(['seed','k','method']):
            # Traces contain h=2,4,8,max. Reconstruct their contiguous blocks by finite run lengths.
            a=x[(x.dataset==p.dataset)&(x.split==p.split)&(x.seed==seed)&(x.k==k)&(x.method==method)&(~x.weighted)].sort_values('h')
            offset=0
            for r in a.itertuples():
                ref,ids=draw(p,seed,r.h,n)
                block=tt.iloc[offset:offset+r.cells]
                offset+=r.cells
                assert (block.h==r.h).all()
                assert not block.duplicated(['model','condition']).any() and len(block)==r.cells
                lookup={v:i for i,v in enumerate(p.ids[ids])}
                seen=np.full((n,len(p.names)),-1)
                sizes=p.sizes[ids]
                for t in block.itertuples():
                    i,j=lookup[t.model],p.names.index(t.condition)
                    assert t.ticks==p.scores[ids[i],j]
                    seen[i,j]=t.ticks
                    if t.pruned:
                        previous=seen[:i]
                        complete=previous[(previous>=0).all(axis=1)]
                        bound=sum(sorted(np.where(seen[i]>=0,seen[i],SCALE))[:k])
                        assert len(complete) and bound<=np.max(np.sort(complete,axis=1)[:,:k].sum(axis=1))
                full=(seen>=0).all(axis=1)
                true=direct(p.scores[ids],sizes,k)
                got=np.array([max(sum(sorted(v)[:k]) for v in seen[full & (sizes<=b)]) for b in np.unique(sizes)])
                assert np.array_equal(true,got)
                ntrace+=1
            assert offset==len(tt)
    whole=pd.read_csv(raw/'whole.csv')
    row=whole[(whole.dataset=='timm')&(whole.k==1)].set_index('method')
    assert row.loc['full','full_cells']==row.loc['full','n']*row.loc['full','m']
    assert (row.cells>=row.floor).all()
    # Recompute the complete timm zero-history comparator with independent scalar loops.
    p=next(v for v in panels(ROOT) if v.dataset=='timm')
    vals=p.scores[np.lexsort((p.ids,p.sizes))]
    completed=[]
    calls=0
    best=-1
    for v in vals:
        order=sorted(range(len(v)),key=lambda j:sum(a[j] for a in completed))
        for pos,j in enumerate(order):
            calls+=1
            if v[j]<=best and pos+1<len(order):break
        else:
            completed.append(v)
            best=max(best,min(v))
    assert calls==row.loc['online','cells']
    print(f'PASS. {len(x)} primary/ablation rows, {ntrace} trace blocks independently reconstructed. Full timm online queries: {calls}.')
if __name__=='__main__':main()
