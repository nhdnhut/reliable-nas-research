"""Exploratory diagnostics specified after the primary replay; no primary endpoint changes."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from reliable_nas.panel import SCALE,draw,panels
from reliable_nas.search import Oracle,sweep
from reliable_nas.evaluate import winners,objective,hindsight

def calibration(p,seed,n):
    # The four fitting rows, eight calibration rows and candidate set are disjoint.
    anchor,ids=draw(p,seed,12,n)
    x=p.scores
    truth=x.min(axis=1)
    design=np.column_stack([x[:,0]/SCALE,np.log1p(p.sizes)])
    mu=design[anchor[:4]].mean(axis=0)
    sd=design[anchor[:4]].std(axis=0)
    f=(design-mu)/np.maximum(sd,.001)
    f=np.column_stack([np.ones(len(f)),f])
    train=f[anchor[:4]]
    coef=np.linalg.solve(train.T@train+np.diag([0.,1.,1.]),train.T@(truth[anchor[:4]]/SCALE))
    pred=f@coef
    cal=anchor[4:]
    residual=truth[cal]/SCALE-pred[cal]
    rank=int(np.ceil((len(cal)+1)*.80))
    ub=np.minimum(x[ids,0],np.clip(np.ceil((pred[ids]+np.sort(residual)[rank-1])*SCALE),0,SCALE)).astype(int)
    inc=-1
    archive=np.full(n,-1)
    marginal=float(np.mean(ub>=truth[ids]))
    cost=12*x.shape[1]
    order=np.argsort(x[anchor].mean(axis=0),kind='stable')
    false_prunes=0
    for i,idx in enumerate(ids):
        cost+=1 # clean observation for prediction; do not charge a second time below
        if ub[i]<=inc:
            false_prunes+=int(truth[idx]>inc)
            continue
        observed=x[idx,0]
        for j in order:
            if j==0:continue
            cost+=1
            observed=min(observed,x[idx,j])
            if observed<=inc:break
        else:
            archive[i]=observed
            inc=max(inc,observed)
    sizes=p.sizes[ids]
    best=truth[ids][winners(truth[ids],sizes)]
    found=archive[winners(archive,sizes)]
    return dict(dataset=p.dataset,split=p.split,seed=seed,marginal_coverage=marginal,mean_headroom_pp=np.mean(ub-truth[ids])*100/SCALE,
                exact=np.array_equal(best,found),loss_pp=np.mean(best-found)*100/SCALE,
                max_loss_pp=np.max(best-found)*100/SCALE,unsafe_prunes=false_prunes,cold_cells=cost)

def config(name,dataset):
    if dataset!='fresh_digits':return name.split('-')
    act,*w=name.split('-')
    w=list(map(int,w))
    return [act,w[0],len(w),w[1]-w[0]]

def evolution(p,seed):
    # Eight uniform initial points; tournament favors observed worst accuracy, ties favor age.
    n,m=p.scores.shape
    features=[config(r,p.dataset) for r in p.ids]
    dist=np.array([[sum(a!=b for a,b in zip(x,y)) for y in features] for x in features])
    rng=np.random.default_rng(seed)
    perm=rng.permutation(n)
    y=objective(p.scores,1)
    out=[]
    for method in ('random','aging'):
        rng=np.random.default_rng(seed+700)
        chosen=list(perm[:8])
        remaining=set(perm[8:])
        for t in range(8,17):
            if t in (8,12,16):
                checked=np.full(n,-1)
                checked[chosen]=y[chosen]
                order=np.lexsort((p.ids,p.sizes))
                sel=winners(checked[order],p.sizes[order])
                value=np.where(sel>=0,checked[order][np.maximum(sel,0)],0)
                best=y[order][winners(y[order],p.sizes[order])]
                out.append(dict(dataset=p.dataset,split=p.split,seed=seed,method=method,rows=t,
                                cells=t*m,loss_pp=np.mean(best-value)*100/SCALE))
            if t==16:break
            if method=='random':child=perm[t]
            else:
                tournament=sorted(rng.choice(np.arange(len(chosen)-8,len(chosen)),3,replace=False))
                parent=chosen[max(tournament,key=lambda i:y[chosen[i]])]
                neighbours=sorted(j for j in remaining if dist[parent,j]==1)
                child=int(rng.choice(neighbours or sorted(remaining)))
            chosen.append(child)
            remaining.remove(child)
    return out

def whole(p):
    idx=np.lexsort((p.ids,p.sizes))
    x=p.scores[idx]
    m=x.shape[1]
    for k in (1,2):
        for mode in ('full','online','random_order','fixed'):
            o=Oracle(x)
            events=list(sweep(o,np.empty((0,m)),k,mode,987,[1]*m))
            filled=np.full(len(idx),-1)
            for e in events:
                if e.complete:filled[e.row]=objective(x[e.row:e.row+1],k)[0]
            s=p.sizes[idx]
            q=objective(x,k)
            assert np.array_equal(q[winners(q,s)],filled[winners(filled,s)])
            yield dict(dataset=p.dataset,split=p.split,k=k,method=mode,n=len(idx),m=m,cells=len(events),
                       full_cells=x.size,floor=hindsight(x,k),exact=True)

if __name__=='__main__':
    cal,evo,allrows=[],[],[]
    for p in panels(ROOT):
        n={'timm':96,'fresh_digits':32}.get(p.dataset,24)
        for seed in range(42000,42040):
            cal.append(calibration(p,seed,n))
            if p.dataset!='timm':evo.extend(evolution(p,seed))
        allrows.extend(whole(p))
    for file,rows in [('conformal',cal),('evolution',evo),('whole',allrows)]:
        pd.DataFrame(rows).to_csv(ROOT/f'results/raw/{file}.csv',index=False)
