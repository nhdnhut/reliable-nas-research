from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

SCALE=1_000_000

@dataclass
class Panel:
    dataset: str
    split: int
    ids: np.ndarray
    families: np.ndarray
    sizes: np.ndarray
    names: list[str]
    scores: np.ndarray
    test: np.ndarray | None = None
    novel: np.ndarray | None = None

def ticks(x):
    a=np.asarray(x,dtype=float)
    if not np.isfinite(a).all() or np.any((a<0)|(a>1)):
        raise ValueError('Accuracy must be finite in [0,1]')
    return np.rint(a*SCALE).astype(np.int64)

def panels(root:Path):
    d=root/'benchmarks/data'
    cnn=pd.read_csv(d/'cnn.csv')
    for (name,s),t in cnn.groupby(['dataset','split']):
        names=['clean','noise','right','blur','up','occlusion']
        yield Panel(name,int(s),t.id.to_numpy(),t.group.to_numpy(),t['size'].to_numpy(),names,ticks(t[names]))
    t=pd.read_csv(d/'timm.csv')
    names=['imagenet','imagenetv2-matched-frequency','sketch','imagenet-a','imagenet-r']
    yield Panel('timm',0,t.id.to_numpy(),t.group.to_numpy(),t['size'].to_numpy(),names,ticks(t[names]))
    fresh=pd.read_csv(d/'fresh_fits.csv')
    names=['clean','noise','right','blur','left','contrast']
    for s,v in fresh.groupby('split'):
        t=v.groupby(['model','params'],as_index=False).mean(numeric_only=True)
        def section(pre,cols,den):
            return ticks(t[[pre+'_'+n for n in cols]].div(t[den],axis=0))
        yield Panel('fresh_digits',int(s),t.model.to_numpy(),t.model.to_numpy(),t.params.to_numpy(),
                    names,section('val',names,'val_n'),section('test',names,'test_n'),
                    section('test',['rotate','mask'],'test_n'))

def draw(panel:Panel,seed:int,h:int,n:int):
    rng=np.random.default_rng(seed)
    # Shuffling first gives each configuration in its own backbone the same chance.
    seen=set()
    unique=[]
    for i in rng.permutation(len(panel.ids)):
        family=panel.families[i]
        if family not in seen:
            unique.append(i)
            seen.add(family)
    # A fresh permutation gives each represented backbone equal selection probability.
    chosen=rng.permutation(unique)
    if len(chosen)<h+n: raise ValueError('Too few distinct architecture identifiers')
    anchors=chosen[:h]
    candidates=chosen[h:h+n]
    return anchors,candidates[np.lexsort((panel.ids[candidates],panel.sizes[candidates]))]
