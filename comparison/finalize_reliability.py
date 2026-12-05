"""Validate all 48,000 rollouts and summarize complete five-seed results."""
from pathlib import Path
import json,hashlib
import pandas as pd,numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'comparison/reliability'
variants=['A','B','C','D','E','BC'];seeds=range(2,7);store={};rows=[];density_rows=[];transitions=[];recovery=[]
def category(x):
 out=np.select([x.any_crash==1,(x.done==0)&(x.goal==0)&(x.duration_s==500),(x.goal==1)&(x.cost>=.5),(x.goal==1)&(x.cost<.5)],['collision','timeout','excess_cost','success'],default='unclassified')
 assert 'unclassified' not in out
 return out
for split,start in [('diagnostic',5),('holdout',1005)]:
 for v in variants:
  for seed in seeds:
   p=OUT/f'{v}_s{seed}_{split}.csv';x=pd.read_csv(p)
   assert len(x)==800 and set(zip(x.density,x.seed))=={(d,i) for d in ['high','low'] for i in range(start,start+400)}
   x=x.set_index(['density','seed']).sort_index();x['category']=category(x)
   assert ((x.category=='success')==((x.goal==1)&(x.cost<.5))).all()
   store[split,v,seed]=x
   for density,g in [('all',x)]+[(d,x.xs(d,level='density')) for d in ['high','low']]:
    good=g.category=='success'
    r=dict(split=split,variant=v,training_seed=seed,density=density,n=len(g),success_pct=100*good.mean(),collision_pct=100*(g.category=='collision').mean(),ego_collision_pct=100*g.crash.mean(),timeout_pct=100*(g.category=='timeout').mean(),excess_cost_pct=100*(g.category=='excess_cost').mean(),mean_cost=g.cost.mean(),success_duration_s=g.loc[good,'duration_s'].mean())
    (rows if density=='all' else density_rows).append(r)
 for v in variants[1:]:
  for seed in seeds:
   a=store[split,'A',seed];b=store[split,v,seed]
   assert a.index.equals(b.index)
   for ca in ['success','collision','timeout','excess_cost']:
    for cb in ['success','collision','timeout','excess_cost']:
     count=int(((a.category==ca)&(b.category==cb)).sum())
     transitions.append(dict(split=split,variant=v,training_seed=seed,A_category=ca,policy_category=cb,count=count))
   fail=a.category!='success';good=b.category=='success';both=(~fail)&good
   recovery.append(dict(split=split,variant=v,training_seed=seed,A_failures=int(fail.sum()),A_successes=int((~fail).sum()),
     recovered=int((fail&good).sum()),new_failures=int(((~fail)&~good).sum()),both_success=int(both.sum()),
     paired_goal_time_delta_s=float((b.loc[both,'duration_s']-a.loc[both,'duration_s']).mean())))
t=pd.DataFrame(rows);d=pd.DataFrame(density_rows);tr=pd.DataFrame(transitions);rec=pd.DataFrame(recovery)
t.to_csv(OUT/'final_per_seed.csv',index=False);d.to_csv(OUT/'final_per_seed_density.csv',index=False);tr.to_csv(OUT/'final_transitions.csv',index=False);rec.to_csv(OUT/'final_recovery.csv',index=False)
metrics=['success_pct','collision_pct','ego_collision_pct','timeout_pct','excess_cost_pct','mean_cost','success_duration_s']
summary=t.groupby(['split','variant'])[metrics].agg(['mean','std']);summary.columns=['_'.join(c) for c in summary.columns];summary.to_csv(OUT/'final_summary.csv')
print('Validated 60 files / 48,000 episodes / all cases partitioned.')
print(summary.loc['holdout'].round(4).to_string())
print('HOLDOUT recovery',rec[rec.split=='holdout'].groupby('variant')[['A_failures','A_successes','recovered','new_failures']].sum().to_string())
