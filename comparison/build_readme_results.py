"""Frozen seed-2 descriptive tables for README; journal values remain external reference."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
a=pd.read_csv(ROOT/'docs/results/A.csv');cohort=pd.read_csv(ROOT/'comparison/A_three_case_episodes.csv')
metrics=[];case_rows=[]
for v in ['A','B','C','D','E','BC']:
 path=ROOT/'docs/results/A.csv' if v=='A' else ROOT/f'comparison/{v}_training_shield.csv' if v!='BC' else ROOT/'comparison/reliability/BC_s2_diagnostic.csv'
 x=pd.read_csv(path);success=(x.goal==1)&(x.cost<.5)
 for density,g in x.groupby('density'):
  good=(g.goal==1)&(g.cost<.5)
  metrics.append(dict(policy=v,density=density,n=len(g),low_cost_success_pct=100*good.mean(),ego_collision_pct=100*g.crash.mean(),mean_cost=g.cost.mean(),successful_goal_time_s=g.loc[good,'duration_s'].mean()))
 z=cohort.merge(x,on=['density','seed'],validate='one_to_one',suffixes=('_a',''))
 r=dict(policy=v)
 for cat in ['collision_termination','long_wait_timeout','arrival_excess_cost']:
  q=z[z.category==cat];r[cat+'_recovered']=int(((q.goal==1)&(q.cost<.5)).sum())
 r['total_recovered']=sum(r[k] for k in r if k.endswith('_recovered'))
 baseline=a[['density','seed','goal','cost']].merge(x,on=['density','seed'],suffixes=('_a',''),validate='one_to_one')
 r['new_failures']=int((((baseline.goal_a==1)&(baseline.cost_a<.5))&~((baseline.goal==1)&(baseline.cost<.5))).sum());case_rows.append(r)
pd.DataFrame(metrics).to_csv(ROOT/'comparison/readme_seed2_metrics.csv',index=False)
pd.DataFrame(case_rows).to_csv(ROOT/'comparison/readme_seed2_recovery.csv',index=False)
print(pd.DataFrame(case_rows).to_string(index=False))
