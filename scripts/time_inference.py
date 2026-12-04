"""Paired wall-time replay on real, regenerated MLP classifiers. Single-thread BLAS."""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from train_fresh import PRIMARY,variants

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from reliable_nas.panel import panels,draw,SCALE
from reliable_nas.search import sweep

def main():
    p=next(p for p in panels(ROOT) if p.dataset=='fresh_digits' and p.split==81)
    a,ids=draw(p,42000,8,32)
    X,y=load_digits(return_X_y=True)
    X=X/16
    tv,_=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=81)
    tr,valid=train_test_split(tv,test_size=1/3,stratify=y[tv],random_state=1081)
    v=variants(X[valid],2081)
    models={}
    for idx in np.r_[a,ids]:
        act,*dims=p.ids[idx].split('-')
        models[idx]=[]
        for seed in (401,911):
            mlp=MLPClassifier(hidden_layer_sizes=tuple(map(int,dims)),activation=act,batch_size=64,
                              learning_rate_init=.003,alpha=.0001,max_iter=28,tol=0,n_iter_no_change=29,random_state=seed)
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',ConvergenceWarning)
                mlp.fit(X[tr],y[tr])
            models[idx].append(mlp)
    def measure(idx,j):
        hits=sum(np.sum(model.predict(v[PRIMARY[j]])==y[valid]) for model in models[idx])
        return int(np.rint(hits/(2*len(valid))*SCALE))
    class Live:
        shape=(len(ids),len(PRIMARY))
        def reveal(self,i,j):
            return measure(ids[i],j)
    # Warm one forward pass to reduce one-time library initialization effects.
    measure(ids[0],0)
    records=[]
    for rep in range(9):
        for mode in np.random.default_rng(168+rep).permutation(['full','online','hard','dp']):
            begin=time.perf_counter()
            hist=(np.array([[measure(i,j) for j in range(6)] for i in a])
                  if mode in ('hard','dp') else np.empty((0,6)))
            events=list(sweep(Live(),hist,1,mode,42000,[1]*6))
            seconds=time.perf_counter()-begin
            assert all(e.value==p.scores[ids[e.row],e.col] for e in events)
            if len(hist):np.testing.assert_array_equal(hist,p.scores[a])
            records.append(dict(rep=rep,method=mode,sample_count=len(valid),model_seeds=2,
                                cells=len(events)+6*len(hist),seconds=seconds))
    pd.DataFrame(records).to_csv(ROOT/'results/raw/live_timing.csv',index=False)

if __name__=='__main__':main()
