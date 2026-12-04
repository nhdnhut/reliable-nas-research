"""Reconstruct the two input panels from the pinned public files and the earlier project CSV."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REV = 'c7e18ab55bbd58ebf8935a9bb60c40fde005483d'
NAMES = ['imagenet','imagenetv2-matched-frequency','sketch','imagenet-a','imagenet-r']
CONDITIONS = ['clean','noise','right','blur','up','occlusion']
KEY = ['model','img_size','crop_pct','interpolation']
BLOBS = {'imagenet':'a4e4627d6aa329e39354529e47569d8236bbaffd',
         'imagenetv2-matched-frequency':'a494c6bbf4259b01058f37b175c43bd894f5e600',
         'sketch':'91678f20caf02eb7a10f08348e8c0ee4eb24fbe9',
         'imagenet-a':'5cdb48d62d354adacd1ef38a7af2da527cd0797f',
         'imagenet-r':'2a2ceed9e024a9f0b39abc5dd71dc592507d4d34'}

def timm(folder):
    merged=None
    for n in NAMES:
        f=folder/f'{n}.csv'
        if not f.exists():
            folder.mkdir(exist_ok=True,parents=True)
            url=f'https://raw.githubusercontent.com/huggingface/pytorch-image-models/{REV}/results/results-{n}.csv'
            f.write_bytes(urllib.request.urlopen(url,timeout=40).read())
        b=f.read_bytes()
        if hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()!=BLOBS[n]:
            raise ValueError(f'Incorrect input hash for {n}')
        t=pd.read_csv(f,thousands=',')[KEY+['param_count','top1']].rename(columns={'top1':n})
        t['param_count']=pd.to_numeric(t.param_count.astype(str).str.replace(',',''))
        if t.duplicated(KEY).any():raise ValueError('Duplicate source key')
        if merged is None: merged=t
        else: merged=merged.merge(t,on=KEY+['param_count'],validate='1:1')
    assert len(merged)==1555 and merged[NAMES].notna().all().all()
    merged['group']=merged.model.str.split('.',regex=False).str[0]
    merged['id']=merged[KEY].astype(str).agg('|'.join,axis=1)
    merged['size']=np.rint(merged.param_count*1e6).astype(int)
    merged[NAMES]=merged[NAMES]/100
    merged[['id','group','size']+NAMES].sort_values('id').to_csv(ROOT/'benchmarks/data/timm.csv',index=False)
    return len(merged),merged.group.nunique()

def prior(src):
    t=pd.read_csv(src)
    cols=['k','channels','pool','reduction']
    t['id']=t[cols].astype(str).agg('-'.join,axis=1)
    t['group']=t['id']
    t['size']=t.params.astype(int)
    t=t.rename(columns={f'final_{k}':k for k in CONDITIONS})
    assert len(t)==324 and not t.duplicated(['dataset','split','id']).any()
    dest=t[['dataset','split','id','group','size']+CONDITIONS].sort_values(['dataset','split','id'])
    dest.to_csv(ROOT/'benchmarks/data/cnn.csv',index=False)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--timm-dir',type=Path,default=ROOT/'work/timm')
    p.add_argument('--prior-csv',type=Path)
    a=p.parse_args()
    print('timm rows and backbone IDs:',timm(a.timm_dir))
    if a.prior_csv: prior(a.prior_csv)
