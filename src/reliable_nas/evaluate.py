"""Replay logs and compare their certified archive with an offline scorer."""
import numpy as np

from .panel import SCALE
from .search import upper,tail_sum

def winners(scores,sizes):
    """Stable index of the best feasible row at each distinct cap, or -1 if none known."""
    values=np.asarray(scores)
    best=-1
    out=[]
    for i,s in enumerate(sizes):
        if values[i]>=0 and (best<0 or values[i]>values[best]):best=i
        if i+1==len(sizes) or sizes[i+1]!=s:out.append(best)
    return np.array(out)

def objective(matrix,k):
    return np.sort(matrix,axis=1)[:,:k].sum(axis=1)

def score_events(events,truth,sizes,k,weights,anchor_charge):
    n,m=truth.shape
    archive=np.full(n,-1)
    partial=[[] for _ in range(n)]
    oracle=objective(truth,k)
    optimum=oracle[winners(oracle,sizes)]
    unit=n*int(sum(weights))
    spent=int(anchor_charge)
    thresholds=[int(unit*f) for f in (.1,.25,.5,.75)]
    snapshots=[]
    def snapshot():
        w=winners(archive,sizes)
        observed=np.where(w>=0,archive[np.maximum(w,0)],0)
        bounds=np.array([upper(row,m,k) for row in partial])
        top=bounds[winners(bounds,sizes)]
        return [float(x.mean()*100/(k*SCALE)) for x in (optimum-observed,top-observed)]
    complete=0
    for e in events:
        cost=int(weights[e.col])
        while len(snapshots)<len(thresholds) and spent+cost>thresholds[len(snapshots)]:
            snapshots.append(snapshot())
        spent+=cost
        partial[e.row].append(e.value)
        if e.complete:
            archive[e.row]=tail_sum(partial[e.row],k)
            complete+=1
    while len(snapshots)<len(thresholds):snapshots.append(snapshot())
    w=winners(archive,sizes)
    exact=bool(np.all(w>=0) and np.array_equal(archive[w],optimum))
    if not exact:raise AssertionError('Archive differs from exhaustive envelope')
    return dict(cold_cost=spent,online_cost=spent-anchor_charge,full_cost=unit,full_rows=complete,
                exact=exact,**{f'{label}_{s}':snapshots[i][j] for i,s in enumerate([10,25,50,75])
                                for j,label in enumerate(['regret','width'])})

def hindsight(matrix,k):
    """Best possible condition order per row for the implemented prefix sweep at unit costs."""
    n,m=matrix.shape
    count=0
    inc=-1
    for row in matrix:
        s=np.sort(row)
        for j in range(1,m+1):
            count+=1
            if upper(s[:j],m,k)<=inc:break
        inc=max(inc,int(s[:k].sum()))
    return count

def transfer(matrix,sizes,k):
    for j in range(matrix.shape[1]):
        train=np.delete(matrix,j,axis=1)
        w=winners(objective(train,k),sizes)
        oracle=winners(matrix[:,j],sizes)
        yield j,float((matrix[oracle,j]-matrix[w,j]).mean()*100/SCALE)

def audit_population(panel,ids,k):
    sizes=panel.sizes[ids]
    val=objective(panel.scores[ids],k)
    w=winners(val,sizes)
    result={}
    for label,mat in [('same',panel.test[ids]),('novel',panel.novel[ids])]:
        q=objective(mat,k)
        result[label]=float(np.mean(q[winners(q,sizes)]-q[w])*100/(k*SCALE))
    return result
