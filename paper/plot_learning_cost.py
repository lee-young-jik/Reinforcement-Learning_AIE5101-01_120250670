"""Learning cost: --final uses seeds 2-6; default preserves interim seeds 2-3.
Use --from-source to redraw from the published figure CSV without training logs.
Five-epoch trailing mean; band is seed min/max, NOT a confidence interval.
"""
from pathlib import Path
import sys
import hashlib,json
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator,LogFormatterMathtext
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'paper/figures';OUT.mkdir(exist_ok=True)
variants=['A','B','C','D','E','BC'];final='--final' in sys.argv;seeds=[2,3,4,5,6] if final else [2,3];stem='learning_cost_final' if final else 'learning_cost';data=[];hashes={}
if '--from-source' in sys.argv:
 t=pd.read_csv(OUT/f'{stem}_source.csv')
 hashes=json.loads((OUT/f'{stem}_manifest.json').read_text()).get('source_sha256',{})
else:
 for v in variants:
  for seed in seeds:
   name=v if seed==2 and v!='BC' else 'R5_'+v
   p=ROOT/f'data/Lagrangian_MPC/{name}/{name}_s{seed}/progress.txt'
   d=pd.read_csv(p,sep='\t');assert len(d)==125 and d.TotalEnvInteracts.iloc[-1]==500000
   assert np.isfinite(d.AverageEpCost).all() and (d.AverageEpCost>=0).all()
   hashes[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
   for step,raw,smooth in zip(d.TotalEnvInteracts,d.AverageEpCost,d.AverageEpCost.rolling(5,min_periods=1).mean()):
    data.append(dict(variant=v,training_seed=seed,step=int(step),raw_mean_episode_cost=raw,smoothed_mean_episode_cost=smooth))
 t=pd.DataFrame(data);assert (t.smoothed_mean_episode_cost>0).all();t.to_csv(OUT/f'{stem}_source.csv',index=False)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':11,'axes.labelsize':10,
 'pdf.fonttype':42,'ps.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,axes=plt.subplots(2,3,figsize=(10,5.8),sharex=True,sharey=True)
colors=['#343c48','#0072B2','#009E73','#D55E00','#9B69AA','#C39A00']
titles=['A | Baseline','B | Earlier merge choice','C | Speed matching','D | Acceleration opportunity','E | Reversal penalty','B+C | Combined reward']
base=t[t.variant=='A'].pivot(index='step',columns='training_seed',values='smoothed_mean_episode_cost').mean(axis=1)
for ax,v,col,title in zip(axes.flat,variants,colors,titles):
 q=t[t.variant==v].pivot(index='step',columns='training_seed',values='smoothed_mean_episode_cost');x=q.index/1000
 ax.fill_between(x,q.min(axis=1),q.max(axis=1),color=col,alpha=.20,lw=0)
 ax.plot(x,q.mean(axis=1),color=col,lw=1.8,label=f'Mean of {len(seeds)} seeds')
 if v!='A':ax.plot(base.index/1000,base,color='#555d68',lw=1.1,ls='--',alpha=.8,label='A mean (reference)')
 ax.set_yscale('log');ax.set_ylim(min(.1, t.smoothed_mean_episode_cost.min()*.8), max(50., t.smoothed_mean_episode_cost.max()*1.1));ax.set_xlim(0,500);ax.set_xticks([0,100,200,300,400,500])
 ax.yaxis.set_major_locator(LogLocator(base=10,numticks=5));ax.yaxis.set_major_formatter(LogFormatterMathtext())
 ax.grid(axis='y',which='major',alpha=.22,lw=.6);ax.set_title(title,loc='left',fontweight='bold',color=col,pad=8)
 ax.tick_params(labelsize=8)
for ax in axes[-1]:ax.set_xlabel('Training interactions (thousands)')
for ax in axes[:,0]:ax.set_ylabel('Mean episode cost (log scale)')
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
fig.legend(handles=[Line2D([0],[0],color='#343c48',lw=1.8,label='Across-seed mean'),Patch(facecolor='#65758a',alpha=.20,label=f'Range of {len(seeds)} training seeds'),Line2D([0],[0],color='#555d68',ls='--',lw=1.1,label='A mean (reference)')],loc='upper center',bbox_to_anchor=(.5,.99),ncol=3,frameon=False,fontsize=9)
fig.subplots_adjust(left=.08,right=.985,bottom=.12,top=.87,hspace=.36,wspace=.16)
fig.text(.08,.015,('Completed study | training seeds 2-6 | trailing mean over 5 logged epochs | lower cost is better' if final else 'Interim snapshot | seeds 2 and 3 | trailing mean over 5 logged epochs | lower cost is better'),fontsize=9,color='#4b5563')
fig.savefig(OUT/f'{stem}.pdf',bbox_inches='tight');fig.savefig(OUT/f'{stem}.png',dpi=220,bbox_inches='tight');plt.close(fig)
(OUT/f'{stem}_manifest.json').write_text(json.dumps(dict(seeds=seeds,variants=variants,metric='AverageEpCost',window_epochs=5,window_interactions=20000,band='min/max across smoothed training seeds, not CI',axis='logarithmic',source_sha256=hashes),indent=2)+'\n')
print('Saved vector PDF, PNG, source CSV and provenance manifest.')
