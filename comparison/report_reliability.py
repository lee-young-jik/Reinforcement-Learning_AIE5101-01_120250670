"""Per-training-seed results and paired seed bootstrap; never pool episodes as seeds."""
from pathlib import Path
import re
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'comparison/reliability'
records=[]
for p in sorted(OUT.glob('*_s*_*.csv')):
 match=re.fullmatch(r'(A|B|C|D|E|BC)_s([2-6])_(diagnostic|holdout)\.csv',p.name)
 if match is None:continue
 variant,seed,split=match.groups();seed=int(seed);x=pd.read_csv(p)
 if len(x)!=800:continue
 success=(x.goal==1)&(x.cost<.5)
 collision=x.any_crash==1
 wait=(x.done==0)&(x.goal==0)&~collision&(x.duration_s==500)
 excess=(x.goal==1)&(x.cost>=.5)&~collision
 assert ((success&~collision).astype(int)+collision.astype(int)+wait.astype(int)+excess.astype(int)==1).all(),p
 records.append(dict(variant=variant,seed=seed,split=split,success_pct=success.mean()*100,collision_pct=collision.mean()*100,
  ego_collision_pct=x.crash.mean()*100,timeout_pct=wait.mean()*100,excess_cost_pct=excess.mean()*100,
  success_duration_s=x.loc[success,'duration_s'].mean()))
if not records:raise SystemExit('No completed evaluations yet.')
t=pd.DataFrame(records);t.to_csv(OUT/'per_seed.csv',index=False)
lines=['# Five-seed A–E and B+C study','', 'Runs are incomplete until every variant has seeds 2–6 on both fixed evaluation splits. Training budget and original reward weights are held constant.','',
'Collision termination includes non-ego collisions; ego collisions are also reported separately. Successful duration is conditional on low-cost success and must not be interpreted alone.','',
'## Completed model evaluations','','\n'.join(['| '+' | '.join(t.columns)+' |','| '+' | '.join(['---']*len(t.columns))+' |']+['| '+' | '.join(str(v) for v in row)+' |' for row in t.itertuples(index=False,name=None)]),'','## Paired differences versus A','',
'Differences use matched training seeds on the same evaluation scenes. Intervals below resample training seeds (10,000 bootstrap samples, seed 20261203), not individual episodes. With five training seeds, intervals remain exploratory. No confidence interval is shown until all five paired seeds are available.','']
rng=np.random.default_rng(20261203)
for split in ['diagnostic','holdout']:
 for v in ['B','C','D','E','BC']:
  pair=t[(t.split==split)&(t.variant==v)].merge(t[(t.split==split)&(t.variant=='A')],on='seed',suffixes=('_v','_a'))
  if len(pair)!=5:lines.append(f'- {split}, {v} versus A: {len(pair)}/5 paired seeds; pending.');continue
  for metric in ['success_pct','collision_pct','ego_collision_pct','timeout_pct','excess_cost_pct']:
   d=(pair[metric+'_v']-pair[metric+'_a']).to_numpy();boot=rng.choice(d,size=(10000,5),replace=True).mean(axis=1);lo,hi=np.quantile(boot,[.025,.975])
   lines.append(f'- {split}, {v} − A, {metric}: {d.mean():+.3f} percentage points; 95% bootstrap interval [{lo:+.3f}, {hi:+.3f}].')
lines+=['','B+C is a direct sum and can have a larger total bonus than B or C alone. A gain alone does not establish synergy; a scale-matched reward ablation is a subsequent experiment. The holdout contains new traffic seeds in the same simulator distribution, not new weather or road geometry.']
(OUT/'results.md').write_text('\n'.join(lines)+'\n')

from reliability_statistics import report
report(t,OUT)
