"""Run staged, paired replays. Each panel/seed is one atomic checkpoint."""
import argparse
import csv
import gzip
import json
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from reliable_nas.evaluate import audit_population,hindsight,score_events,transfer
from reliable_nas.panel import panels,draw
from reliable_nas.search import Oracle,sweep,alternate

def replay(p,seed,n,h,k,method,weighted=False,example=None):
    a,ids=draw(p,seed,h,n)
    data=p.scores[ids]
    m=data.shape[1]
    weights=np.ones(m,dtype=int)
    if weighted:weights=np.array([20,4,20,3,12]) # nominal relative inference counts
    has_history=method in ('dp','hard','greedy')
    paid=h*int(weights.sum()) if has_history else 0
    history=p.scores[a] if has_history else np.empty((0,m),dtype=int)
    oracle=Oracle(data)
    start=perf_counter()
    if method in ('area','random_full'):
        events=list(alternate(oracle,p.sizes[ids],k,method,seed+9011))
    else:
        events=list(sweep(oracle,history,k,method,seed+9011,weights))
    policy_time=perf_counter()-start
    result=score_events(events,data,p.sizes[ids],k,weights,paid)
    if example is not None:
        for e in events:
            example.append([p.dataset,p.split,seed,h,k,method,p.ids[ids[e.row]],p.names[e.col],e.value,e.complete,e.pruned])
    return dict(dataset=p.dataset,split=p.split,seed=seed,h=h,k=k,method=method,weighted=weighted,
                cells=len(events),history_cost=paid,policy_seconds=policy_time,**result)

def produce(p,seed,n,h,stage):
    rows=[]
    trace=[] if seed==42000 and stage=='main' else None
    h_max=min(16,len(set(p.families))-n)
    hs=[h] if stage in ('pilot','smoke') else sorted(set([2,4,h,h_max]))
    if stage=='smoke':n=min(n,8)
    for k in (1,2):
        for h0 in hs:
            methods=(['full','fixed','random_order','online','hard','greedy','dp','random_full','area']
                     if h0==h else ['hard','dp'])
            for method in methods:
                rows.append(replay(p,seed,n,h0,k,method,example=trace))
        if p.dataset=='timm' and stage=='main':
            for method in ('hard','greedy','dp','online','full'):
                rows.append(replay(p,seed,n,h,k,method,weighted=True))
    an,ids=draw(p,seed,h,n)
    scores=p.scores[ids]
    diagnostic=[]
    for k in (1,2):
        diag={'dataset':p.dataset,'split':p.split,'seed':seed,'k':k,'floor_cells':hindsight(scores,k)}
        diag.update({f'drop_{p.names[j]}':d for j,d in transfer(scores,p.sizes[ids],k)})
        if p.test is not None:diag.update(audit_population(p,ids,k))
        diagnostic.append(diag)
    return dict(runs=rows,diagnostics=diagnostic,trace=trace)

def run(stage,rebuild=False):
    cfg=json.loads((ROOT/'benchmarks/configurations/protocol.json').read_text())
    raw=ROOT/'results/raw'
    checkpoint=ROOT/'work'/stage
    checkpoint.mkdir(parents=True,exist_ok=True)
    count={'smoke':1,'pilot':3,'main':cfg['seeds']}[stage]
    start={'smoke':7000,'pilot':8000,'main':cfg['seed_offset']}[stage]
    started=perf_counter()
    all_runs,diagnostics,trace=[],[],[]
    for p in panels(ROOT):
        if stage=='smoke' and p.dataset!='digits':continue
        for seed in range(start,start+count):
            f=checkpoint/f'{p.dataset}-{p.split}-{seed}.json'
            if not f.exists() or rebuild:
                data=produce(p,seed,cfg['candidates'][p.dataset],cfg['anchors'],stage)
                temp=f.with_suffix('.tmp')
                temp.write_text(json.dumps(data,allow_nan=False))
                os.replace(temp,f)
            else:data=json.loads(f.read_text())
            all_runs.extend(data['runs'])
            diagnostics.extend(data['diagnostics'])
            trace.extend(data['trace'] or [])
        print(stage,p.dataset,p.split,'complete',flush=True)
    for suffix,items in [('runs',all_runs),('diagnostics',diagnostics)]:
        pd.DataFrame(items).to_csv(raw/f'{stage}_{suffix}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    if trace:
        pd.DataFrame(trace,columns=['dataset','split','seed','h','k','method','model','condition','ticks','complete','pruned']).to_csv(
            raw/'example_cell_traces.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print('rows',len(all_runs),'seconds',perf_counter()-started)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['smoke','pilot','main'])
    p.add_argument('--rebuild',action='store_true')
    args=p.parse_args()
    run(args.stage,args.rebuild)
