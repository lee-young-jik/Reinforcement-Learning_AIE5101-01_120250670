"""Partition all 38 A low-cost-success failures into three disjoint outcomes."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
a=list(csv.DictReader((ROOT/'docs/results/A.csv').open()))
f=[r for r in a if not (int(r['goal'])==1 and float(r['cost'])<.5)]
audit={(r['density'],r['seed']):r for r in csv.DictReader((ROOT/'comparison/A_failure_trace_audit.csv').open())}
assert len(a)==800 and len(f)==len(audit)==38
out=[]
for r in f:
 t=audit[(r['density'],r['seed'])]
 crash=int(t['ego_crash'])>0 or int(t['other_crash_count'])>0
 wait=not crash and int(r['done'])==0 and int(r['goal'])==0 and float(r['duration_s'])==500
 excess=not crash and int(r['goal'])==1 and float(r['cost'])>=.5
 assert sum([crash,wait,excess])==1
 out.append(dict(category='collision_termination' if crash else 'long_wait_timeout' if wait else 'arrival_excess_cost',density=r['density'],seed=r['seed'],ego_crash=t['ego_crash'],other_crash_count=t['other_crash_count'],duration_s=r['duration_s'],cost=r['cost']))
summary=[]
for cat in ['collision_termination','long_wait_timeout','arrival_excess_cost']:
 selected=[r for r in out if r['category']==cat]
 summary.append(dict(category=cat,high=sum(r['density']=='high' for r in selected),low=sum(r['density']=='low' for r in selected),count=len(selected),total_episodes=800,percent=100*len(selected)/800))
for name,rows in [('A_three_case_episodes',out),('A_three_case_summary',summary)]:
 with (ROOT/f'comparison/{name}.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(summary)
