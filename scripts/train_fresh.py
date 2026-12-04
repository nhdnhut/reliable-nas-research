"""Build a new paired validation/test architecture panel, checkpointing each fitted network."""
import argparse
import hashlib
import itertools
import json
import os
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter, rotate
from sklearn.datasets import load_digits
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = ["clean", "noise", "right", "blur", "left", "contrast"]
NOVEL = ["rotate", "mask"]

def variants(x, seed):
    rng = np.random.default_rng(seed)
    image = x.reshape(-1, 8, 8)
    right, left, mask = (image.copy() for _ in range(3))
    right[:, :, 1:], right[:, :, 0] = image[:, :, :-1], 0
    left[:, :, :-1], left[:, :, -1] = image[:, :, 1:], 0
    mask[:, 2:5, 2:5] = 0
    transformed = [image, np.clip(image + rng.normal(0, .22, image.shape), 0, 1),
                   right, gaussian_filter(image, (0, .8, .8)), left,
                   .45 * image + .25, rotate(image, 24, axes=(1,2), reshape=False, order=1),
                   mask]
    return {k: v.reshape(len(x), -1) for k, v in zip(PRIMARY + NOVEL, transformed)}

def train(output):
    cfg = json.loads((ROOT / "benchmarks/configurations/protocol.json").read_text())
    output.mkdir(parents=True, exist_ok=True)
    X, y = load_digits(return_X_y=True)
    X = X / 16
    for split in cfg["fresh_splits"]:
        trainval, test = train_test_split(np.arange(len(y)), test_size=.25, stratify=y, random_state=split)
        train_ids, valid = train_test_split(trainval, test_size=1/3, stratify=y[trainval], random_state=split+1000)
        groups = {phase: variants(X[idx],split+offset) for phase,idx,offset in
                  [('val',valid,2000),('test',test,3000)]}
        for width,depth,shape,act,seed in itertools.product([12,24,36,48],[2,3],['flat','grow','shrink'],['relu','tanh'],cfg['fresh_training_seeds']):
            dims = tuple(width + {'flat':0,'grow':4,'shrink':-4}[shape]*i for i in range(depth))
            rowid = f"{act}-" + "-".join(map(str,dims))
            target = output / f"{split}_{seed}_{rowid}.json"
            if target.exists():
                continue
            model = MLPClassifier(hidden_layer_sizes=dims, activation=act, solver='adam', batch_size=64,
                                  learning_rate_init=.003, alpha=.0001, max_iter=cfg['epochs'],
                                  tol=0, n_iter_no_change=cfg['epochs']+1, random_state=seed)
            start = time.perf_counter()
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', ConvergenceWarning)
                model.fit(X[train_ids],y[train_ids])
            row = dict(split=split, train_seed=seed, model=rowid, params=sum(v.size for v in model.coefs_+model.intercepts_),
                       train_seconds=time.perf_counter()-start,epochs=model.n_iter_,train_n=len(train_ids),val_n=len(valid),test_n=len(test))
            for phase,idx in [('val',valid),('test',test)]:
                for name,data in groups[phase].items():
                    row[f'{phase}_{name}'] = int(np.sum(model.predict(data)==y[idx]))
            tmp=target.with_suffix('.tmp')
            tmp.write_text(json.dumps(row,sort_keys=True))
            os.replace(tmp,target)
    df=pd.DataFrame([json.loads(f.read_text()) for f in sorted(output.glob('*.json'))])
    assert len(df)==288 and (df.epochs==cfg['epochs']).all()
    df.to_csv(ROOT/'benchmarks/data/fresh_fits.csv',index=False)

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--checkpoint-dir',type=Path,default=ROOT/'work'/'fresh')
    train(p.parse_args().checkpoint_dir)
