"""Generate manuscript tables, main statistical tests and plots from raw measurements."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'results/raw'
TABLE=ROOT/'results/tables'
FIG=ROOT/'results/figures'
LABEL={'digits':'Digits CNN','fashion':'Fashion CNN','usps':'USPS CNN','timm':'ImageNet (timm)','fresh_digits':'Digits MLP'}
ORDER=list(LABEL)

def texfile(name,rows):
    (TABLE/(name+'.tex')).write_text('\n'.join(' & '.join(map(str,line))+r' \\' for line in rows)+'\n'+r'\bottomrule'+'\n')

def main():
    x=pd.read_csv(RAW/'main_runs.csv.gz')
    d=pd.read_csv(RAW/'main_diagnostics.csv.gz')
    subset=x[(x.h==8)&(~x.weighted)]
    group=subset.groupby(['dataset','k','method'])
    summary=group[['cold_cost','online_cost','full_rows','policy_seconds','regret_10','regret_25','regret_50','regret_75','width_25']].agg(['mean','std'])
    summary.to_csv(TABLE/'methods.csv')
    avg=subset.groupby(['dataset','k','method'],as_index=False).mean(numeric_only=True)
    def lookup(name,k,method,col):
        return avg.loc[(avg.dataset==name)&(avg.k==k)&(avg.method==method),col].item()
    stats=[]
    for name in ORDER:
        a=subset[(subset.dataset==name)&(subset.k==1)].pivot_table(index='seed',columns='method',values='cold_cost')
        delta=(a.dp-a.hard).to_numpy()
        assert len(delta)==40
        rng=np.random.default_rng(2436)
        boot=rng.choice(delta,size=(10000,len(delta)),replace=True).mean(axis=1)
        lo,hi=np.quantile(boot,[.025,.975])
        pos,neg=int(sum(delta>1e-9)),int(sum(delta< -1e-9))
        pv=binomtest(pos,pos+neg).pvalue if pos+neg else 1.
        stats.append(dict(dataset=name,mean=delta.mean(),sd=delta.std(ddof=1),ci_low=lo,ci_high=hi,
                          wins=neg,ties=len(delta)-pos-neg,losses=pos,p_sign=pv,p_holm=np.nan))
    ss=pd.DataFrame(stats)
    ci=ss.iloc[:4].sort_values('p_sign')
    ss.loc[ci.index,'p_holm']=np.minimum(1,np.maximum.accumulate(ci.p_sign.to_numpy()*np.arange(4,0,-1)))
    ss.to_csv(TABLE/'primary_statistics.csv',index=False)
    rows=[]
    for n in ORDER:
        z=ss[ss.dataset==n].iloc[0]
        rows.append([LABEL[n],f"{lookup(n,1,'full','cold_cost'):.0f}",*[f'{lookup(n,1,m,"cold_cost"):.2f}' for m in ['online','hard','dp']],
                     f'{z["mean"]:+.2f}',f'[{z.ci_low:+.2f}, {z.ci_high:+.2f}]'])
    texfile('primary',rows)
    texfile('inference',[[LABEL[r.dataset],f'{r.sd:.2f}',int(r.wins),int(r.ties),int(r.losses),
                           f'{r.p_sign:.3g}',f'{r.p_holm:.3g}' if pd.notna(r.p_holm) else '---'] for _,r in ss.iterrows()])
    texfile('ablations',[[LABEL[n],k,*[f'{lookup(n,k,m,"cold_cost"):.1f}' for m in ['fixed','random_order','area','online','greedy','dp']],
                          f'{d[(d.dataset==n)&(d.k==k)].floor_cells.mean():.1f}'] for n in ORDER for k in (1,2)])
    c=pd.read_csv(RAW/'conformal.csv')
    ct=c.groupby('dataset')[['marginal_coverage','exact','loss_pp','max_loss_pp','cold_cells']].mean().reindex(ORDER)
    ct.to_csv(TABLE/'conformal.csv')
    texfile('conformal',[[LABEL[n],f'{100*r.marginal_coverage:.1f}',f'{100*r.exact:.1f}',f'{r.loss_pp:.2f}',f'{r.max_loss_pp:.2f}',f'{r.cold_cells:.1f}'] for n,r in ct.iterrows()])
    evo=pd.read_csv(RAW/'evolution.csv').groupby(['dataset','rows','method']).loss_pp.mean().unstack()
    evo.to_csv(TABLE/'evolution.csv')
    texfile('evolution',[[LABEL[n],*[f'{evo.loc[(n,t),m]:.2f}' for t in (8,12,16) for m in ('random','aging')]] for n in ORDER if n!='timm'])
    timing=pd.read_csv(RAW/'live_timing.csv')
    timeagg=timing.groupby('method').agg(cells=('cells','first'),median=('seconds','median'),minimum=('seconds','min'),maximum=('seconds','max'))
    timeagg.to_csv(TABLE/'timing.csv')
    texfile('timing',[[m,int(t.cells),*[f'{1000*t[col]:.1f}' for col in ('median','minimum','maximum')]] for m,t in timeagg.iterrows()])
    trans=d.groupby(['dataset','k']).mean(numeric_only=True)
    trans.to_csv(TABLE/'transfer.csv')
    texfile('transfer',[[LABEL[n],*[f'{trans.loc[(n,1),"drop_"+v]:.2f}' for v in ['clean','right','up','occlusion']]] for n in ('digits','fashion','usps')])
    x.groupby(['dataset','k','h','method','weighted'])[['cold_cost','online_cost','cells','regret_25','regret_50']].mean().to_csv(TABLE/'sensitivity.csv')
    whole=pd.read_csv(RAW/'whole.csv')
    w=whole[(whole.dataset=='timm')&(whole.k==1)].set_index('method')
    tf=trans.loc[('fresh_digits',1)]
    tstats=ss.set_index('dataset').loc['timm']
    macros=dict(FullRows=len(x),ExactRows=int(x.exact.sum()),WholeN=int(w.loc['full','n']),WholeCells=int(w.loc['full','cells']),
                OnlineCells=int(w.loc['online','cells']),FloorCells=int(w.loc['online','floor']),
                Saved=f'{100*(1-w.loc["online","cells"]/w.loc["full","cells"]):.1f}',
                CleanGap=f'{tf["same"]:.2f}',NovelGap=f'{tf.novel:.2f}',TimmDelta=f'{abs(tstats["mean"]):.2f}',
                ConformalCov=f'{ct.loc["timm","marginal_coverage"]*100:.1f}',ConformalExact=f'{ct.loc["timm","exact"]*100:.0f}',
                TimingFull=f'{timeagg.loc["full","median"]*1000:.1f}',TimingOnline=f'{timeagg.loc["online","median"]*1000:.1f}',
                FixedCells=int(w.loc['fixed','cells']),RandomCells=int(w.loc['random_order','cells']),
                OmitAf=f'{trans.loc[("timm",1),"drop_imagenet-a"]:.2f}',OmitOcc=f'{trans.loc[("fashion",1),"drop_occlusion"]:.2f}')
    (TABLE/'macros.tex').write_text('\n'.join('\\newcommand{\\'+k+'}{'+str(v)+'}' for k,v in macros.items())+'\n')
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
    fig,axs=plt.subplots(1,2,figsize=(9.6,3.55),layout='constrained')
    xx=np.arange(len(ORDER))
    for m,mk,c in [('fixed','v','#b7bfc5'),('random_order','s','#71818a'),('dp','D','#bc621c'),('online','o','#087e74')]:
        axs[0].scatter([100*lookup(n,1,m,'cold_cost')/lookup(n,1,'full','cold_cost') for n in ORDER],
                       xx,marker=mk,label=m.replace('_',' '),color=c,s=43)
    axs[0].set(yticks=xx,yticklabels=[LABEL[n] for n in ORDER],xlabel='Paid queries (% of exhaustive cost)',title='A. Cost to recover every size cap',xlim=(25,105))
    axs[0].invert_yaxis()
    axs[0].legend(fontsize=7,loc='lower right',ncol=2)
    for m,style,c in [('random_full','--','#485664'),('area',':','#914c20'),('online','-','#087e74'),('dp','-.','#b86b1c')]:
        yy=[lookup('timm',1,m,'regret_'+str(b)) for b in (10,25,50,75)]
        axs[1].plot([10,25,50,75],yy,style,marker='o',markersize=3,label=m.replace('_',' '),color=c)
    axs[1].set(xlabel='Budget (% of exhaustive cost)',ylabel='Mean loss across size caps (pp)',title='B. Early stopping on timm panels')
    axs[1].legend(fontsize=7)
    for ax in axs:ax.grid(axis='x',alpha=.16)
    fig.savefig(FIG/'cost_and_budget.pdf')
    plt.close(fig)
    print(ss.round(5).to_string(index=False))
if __name__=='__main__':main()
