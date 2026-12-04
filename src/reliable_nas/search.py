"""Deterministic partial evaluation for a finite table of integer accuracy ticks."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations

import numpy as np

from .panel import SCALE

def tail_sum(values,k):
    return int(sum(sorted(values)[:k]))

def upper(partial,m,k):
    return tail_sum(list(partial)+[SCALE]*(m-len(partial)),k)

class Order:
    """Empirical best fixed test order at each incumbent (and its cheap alternatives)."""
    def __init__(self,history,k,weights):
        self.h=np.asarray(history,dtype=np.int64)
        self.k=k
        self.w=np.asarray(weights,dtype=np.int64)
        self.m=len(weights)
        self.hard=tuple(sorted(range(self.m),key=lambda j:(self.h[:,j].mean(),j))) if len(self.h) else tuple(range(self.m))
        self.bounds=None

    def prepare(self):
        if self.bounds is None:
            masks=np.arange(1<<self.m)[:,None]
            keep=(masks & (1<<np.arange(self.m)))!=0
            partial=np.where(keep[:,None,:],self.h[None,:,:],SCALE)
            self.bounds=np.sort(partial,axis=2)[:,:,:self.k].sum(axis=2)

    def plan(self,threshold,method):
        if method=='hard' or threshold<0:return self.hard
        self.prepare()
        alive=(self.bounds>threshold).sum(axis=1)
        full=(1<<self.m)-1
        if method=='greedy':
            mask=0
            plan=[]
            while mask!=full:
                unused=[j for j in self.hard if not mask&(1<<j)]
                j=max(unused,key=lambda j:(alive[mask]-alive[mask|1<<j])/self.w[j])
                plan.append(j)
                mask|=1<<j
            return tuple(plan)
        if method!='dp':raise ValueError(method)
        cost=[0]*(full+1)
        pick=[-1]*(full+1)
        for mask in range(full-1,-1,-1):
            branches=[(int(alive[mask])*int(self.w[j])+cost[mask|1<<j],i,j)
                      for i,j in enumerate(self.hard) if not mask&(1<<j)]
            cost[mask],_,pick[mask]=min(branches)
        mask=0
        plan=[]
        while mask!=full:
            j=pick[mask]
            plan.append(j)
            mask|=1<<j
        return tuple(plan)

@dataclass(frozen=True)
class Event:
    row:int
    col:int
    value:int
    complete:bool
    pruned:bool

class Oracle:
    def __init__(self,matrix):
        self.__data=matrix
        self.shape=matrix.shape
        self.used=set()

    def reveal(self,i,j):
        if (i,j) in self.used:raise ValueError('Repeated cell query')
        self.used.add((i,j))
        return int(self.__data[i,j])

def sweep(oracle,history,k,method,seed,weights):
    n,m=oracle.shape
    if not 1<=k<=m: raise ValueError('Invalid tail size')
    rng=np.random.default_rng(seed)
    ordering=Order(history,k,weights)
    plans={}
    incumbent=-1
    complete_history=[]
    for i in range(n):
        if method=='random_order':
            plan=rng.permutation(m)
        elif method in ('fixed','full'):
            plan=range(m)
        elif method=='online':
            plan=np.argsort(np.mean(complete_history,axis=0),kind='stable') if complete_history else range(m)
        else:
            if incumbent not in plans:plans[incumbent]=ordering.plan(incumbent,method)
            plan=plans[incumbent]
        observed={}
        for col in plan:
            j=int(col)
            observed[j]=oracle.reveal(i,j)
            complete=len(observed)==m
            bound=upper(observed.values(),m,k)
            pruned=not complete and method!='full' and bound<=incumbent
            yield Event(i,j,observed[j],complete,pruned)
            if complete:
                incumbent=max(incumbent,bound)
                if method=='online':complete_history.append([observed[t] for t in range(m)])
            if complete or pruned:break

def alternate(oracle,sizes,k,method,seed):
    """Two allocation baselines: random whole rows and one-query optimistic area scheduling."""
    rng=np.random.default_rng(seed)
    n,m=oracle.shape
    if method=='random_full':
        for i in rng.permutation(n):
            for j in range(m):
                yield Event(int(i),j,oracle.reveal(int(i),j),j==m-1,False)
        return
    caps=np.unique(sizes)
    observed=[[] for _ in range(n)]
    ub=np.full(n,k*SCALE)
    archive=np.full(len(caps),-1,dtype=np.int64)
    orders=[rng.permutation(m) for _ in range(n)]
    while True:
        gain=np.maximum(ub[:,None]-archive,0)*(sizes[:,None]<=caps)
        contribution=gain.sum(axis=1)
        i=int(np.argmax(contribution))
        if contribution[i]<=0:break
        j=int(orders[i][len(observed[i])])
        value=oracle.reveal(i,j)
        observed[i].append(value)
        ub[i]=upper(observed[i],m,k)
        complete=len(observed[i])==m
        if complete:
            archive=np.where(sizes[i]<=caps,np.maximum(archive,ub[i]),archive)
        yield Event(i,j,value,complete,False)
