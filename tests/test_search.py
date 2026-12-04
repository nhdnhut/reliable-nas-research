import itertools
import unittest
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from reliable_nas.panel import SCALE,draw,panels,ticks
from reliable_nas.search import Order,Oracle,alternate,sweep,upper
from reliable_nas.evaluate import objective,hindsight,score_events,transfer,winners

class ProofChecks(unittest.TestCase):
    def test_tight_completion(self):
        for m in range(1,5):
            for k in range(1,m+1):
                for j in range(m+1):
                    known=[SCALE//2]*j
                    vals=[sum(sorted(known+list(x))[:k]) for x in itertools.product([0,SCALE],repeat=m-j)]
                    self.assertEqual(max(vals),upper(known,m,k))

    def test_optimizer_vs_all_permutations(self):
        rng=np.random.default_rng(2026)
        for m in (2,3,4,5):
            x=rng.integers(0,SCALE+1,(9,m))
            weights=rng.integers(1,9,m)
            for k in range(1,m+1):
                threshold=int(.44*SCALE*k)
                p=Order(x,k,weights).plan(threshold,'dp')
                def cost(order):
                    total=0
                    for r in x:
                        seen=[]
                        for i in order:
                            total+=weights[i]
                            seen.append(r[i])
                            if upper(seen,m,k)<=threshold:break
                    return total
                self.assertEqual(cost(p),min(map(cost,itertools.permutations(range(m)))))

    def test_all_binary_panels(self):
        for bits in itertools.product([0,SCALE],repeat=6):
            x=np.array(bits).reshape(3,2)
            for k in [1,2]:
                for method in ['full','dp','online','area','random_full']:
                    sizes=np.array([1,1,3])
                    oracle=Oracle(x)
                    events=list(alternate(oracle,sizes,k,method,14) if method in ('area','random_full')
                                else sweep(oracle,x[:1],k,method,14,[1,1]))
                    r=score_events(events,x,sizes,k,[1,1],0)
                    self.assertTrue(r['exact'])
                    self.assertEqual(len(oracle.used),r['cold_cost'])
                    if method not in ['area','random_full']:
                        self.assertGreaterEqual(len(events),hindsight(x,k))
    def test_random_search_enumeration(self):
        x=np.array([[3,6],[5,2],[7,4],[1,2]])
        seeds=[list(alternate(Oracle(x),np.arange(4),1,'random_full',s)) for s in range(600)]
        first=[t[0].row for t in seeds]
        self.assertLess(max(abs(np.bincount(first)-150)),45)
        self.assertEqual(seeds[3],list(alternate(Oracle(x),np.arange(4),1,'random_full',3)))
    def test_oracle_contract(self):
        o=Oracle(np.array([[1]]))
        o.reveal(0,0)
        with self.assertRaises(ValueError):o.reveal(0,0)
        for v in [[np.nan],[-.1],[1.01]]:
            with self.assertRaises(ValueError):ticks(v)
    def test_cap_ties(self):
        self.assertEqual(winners([3,4,4,7],[1,1,3,4]).tolist(),[1,1,3])
    def test_no_transfer_guarantee(self):
        x=np.array([[90,0],[80,90]])*10000
        self.assertGreater(dict(transfer(x,np.array([1,2]),1))[1],0)
    def test_draw(self):
        for p in panels(ROOT):
            a,i=draw(p,179,4,12)
            self.assertEqual(len(set(p.families[np.r_[a,i]])),16)
            self.assertTrue(np.all(np.diff(p.sizes[i])>=0))
    def test_cost_accounting(self):
        x=np.array([[1,1],[0,0]])
        events=list(sweep(Oracle(x),x[:1],1,'hard',1,[2,3]))
        r=score_events(events,x,np.arange(2),1,[2,3],5)
        self.assertEqual((r['cold_cost'],r['online_cost'],r['full_cost']),(12,7,10))
        self.assertEqual(r['width_10'],100)

if __name__=='__main__': unittest.main()
