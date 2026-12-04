"""Summarize executed runs, sensitivity and failures from their numerical records."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
raw=ROOT/'results/raw'
x=pd.read_csv(raw/'main_runs.csv.gz')
d=pd.read_csv(raw/'main_diagnostics.csv.gz')
anchor=pd.read_csv(raw/'nested_anchors.csv.gz')
timing=pd.read_csv(raw/'live_timing.csv')
nas=pd.read_csv(raw/'naswot_reproduction.csv')
train=pd.read_csv(ROOT/'benchmarks/data/fresh_fits.csv')
def table(df):
    fields=[str(k) for k in df.columns]
    lines=['| '+' | '.join(fields)+' |','|'+'|'.join('---' for k in fields)+'|']
    for values in df.itertuples(index=False,name=None):
        lines.append('| '+' | '.join(f'{v:.2f}' if isinstance(v,float) else str(v) for v in values)+' |')
    return '\n'.join(lines)
def methods(frame,what):
    return frame.pivot_table(index='dataset',columns='method',values=what).reset_index()
q=x[(x.h==8)&(x.k==1)&(~x.weighted)]
a=anchor[(anchor.k==1)&(anchor.method=='dp')].groupby(['dataset','h']).agg(mean_paid=('cold_cells','mean'),mean_online=('online_cells','mean')).reset_index()
text='''# Ablations and failure analysis
All main comparisons use paired draws. At a fixed tail count every exact policy must match the fully evaluated frontier. The contrasts below report mean cost or loss; file columns identify units.
## Cost of an order at k=1
Full queries every cell. Fixed and random_order prune with the listed order and one shuffled order per row respectively. Online uses completed rows. Hard, greedy and DP purchase eight external reference rows. Random_full consumes whole rows; area schedules the largest optimistic archive improvement.
\n'''+table(methods(q,'cold_cost'))+'''
## Changing the objective to the bottom-two mean
Two adverse conditions can be needed for a certificate, increasing the value of subsequent queries. Greedy can show zero immediate rejection on early prefixes. The exact reference recurrence remains valid.
\n'''+table(methods(x[(x.h==8)&(x.k==2)&(~x.weighted)],'cold_cost'))+'''
## Anchor count with the primary candidate set fixed
The smallest CNN panel supports at most 12 references beside 24 fixed candidates. The second figure includes only queries on the candidates. More anchors can decrease residual evaluation cost without repaying their own acquisition.
\n'''+table(a)+'''
## Early deployment at a quarter of the full budget
Mean loss in accuracy points relative to the oracle at every distinct cap, averaged over caps. A cap with no evaluated candidate receives zero.
\n'''+table(methods(q,'regret_25'))+'''
## Unequal condition costs
timm weights 20/4/20/3/12 approximate relative group sizes. Each technique is measured on exactly the same source table. Gross paid units and remaining candidate work have distinct meanings.
\n'''+table(x[(x.h==8)&(x.k==1)&x.weighted].groupby('method').agg(paid=('cold_cost','mean'),candidate=('online_cost','mean'),full=('full_cost','mean')).reset_index())+'''
## Known losses and mechanism
An oracle ordering offers a diagnostic floor for the same sweep. Rows that actually improve a prefix are fully evaluated regardless of order. Historical optimization can only affect the first sufficient witness on other rows. The online comparator lies close to this floor on the large public table. This bounds the possible practical benefit of more elaborate ordering in that setting.
On fresh architectures the sign of the primary DP-minus-hardest contrast reverses. Availability of cheap historical data is consequential; the primary analysis charges it. Generalization gaps for each held-out condition are in results/tables/transfer.csv. The evolutionary arm is an exploratory whole-row search and does not have the exact completion guarantee at a small budget.
The graph and zero-cost scores are not components of the exact bound, so dropping them from that rule is not an ablation. NASWOT was numerically reproduced in a distinct comparator check, not evaluated as an exact witness. The calibration comparator separately changes the pruning rule and pays for its references. See results/tables/conformal.csv and the full manuscript for its failure rate.
'''
(ROOT/'research/experiments/ablation_report.md').write_text(text)
stages=[]
for name in ['smoke','pilot','main']:
    z=json.loads((raw/f'{name}_resources.json').read_text())
    t=pd.read_csv(raw/f'{name}_runs.csv.gz')
    stages.append(dict(stage=name,rows=len(t),exact=int(t.exact.sum()),wall_s=z['wall_seconds'],peak_MiB=z['peak_rss_kib']/1024,exit=z['exit_code']))
log='''# Experiment log
Staged replay on CPU. Each row below counts a method/configuration run, not an independent dataset. Smoke and pilot seeds are distinct from main seeds.
\n'''+table(pd.DataFrame(stages))+f'''
* Fresh MLP fitting: {len(train)} fits, summed fit time {train.train_seconds.sum():.2f} seconds. Val/test predictions and bookkeeping were additional. Seeds and per-fit counts are in benchmarks/data/fresh_fits.csv. Checkpoints were recorded after each completed fit.
* NASWOT: {len(nas)} independent kernel reconstructions on optical Digits, maximum absolute discrepancy from prior recorded log determinants {nas.absolute_error.max():.3g}. Covers 3 splits × 3 kernels × 3 widths × 3 initialization seeds at fixed example pool size. The code counts identical binary gates directly.
* Supplementary logs: {len(pd.read_csv(raw/'conformal.csv'))} calibration panel rows; {len(pd.read_csv(raw/'evolution.csv'))} search checkpoints; {len(pd.read_csv(raw/'whole.csv'))} full catalogue/grid replay rows; {len(timing)} real CPU timings. Public model weights were not run locally.
* The 40 primary draw seeds were reused across methods and size conditions. Variation over fixed splits is aggregated before testing. The hardware record is in results/raw/environment.json.
* Early recoverable failures: a strict data join exposed one unmatched preprocessing key; corrected the expected count without inspecting performance. The machine lacked /usr/bin/time; used Python resource accounting instead. Two LaTeX environment/build issues were resolved before rendering. The remote Jung benchmark archive could not be downloaded.
* Reproduction evidence: results/raw/audit.log, results/raw/tests.log and the SHA-256 manifest. Performance tables come directly from CSV outputs and manuscript macros.
'''
(ROOT/'EXPERIMENT_LOG.md').write_text(log)
if __name__=='__main__':print('Ablation and experiment reports generated.')
