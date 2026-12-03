"""Recount the two main A improvement categories from frozen evaluation data."""
from pathlib import Path
import csv, json, statistics
ROOT=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((ROOT/'docs/results/A.csv').open()))
audit=list(csv.DictReader((ROOT/'comparison/A_failure_trace_audit.csv').open()))
assert len(rows)==800 and len({(r['density'],r['seed']) for r in rows})==800
collision=[r for r in rows if int(r['crash'])==1]
timeout=[r for r in rows if int(r['crash'])==0 and int(r['goal'])==0 and int(r['done'])==0 and float(r['duration_s'])==500]
keys=lambda xs:{(r['density'],r['seed']) for r in xs}
assert not keys(collision)&keys(timeout)
assert keys(collision)==keys([r for r in audit if int(r['ego_crash'])==1])
times=[r for r in audit if (r['density'],r['seed']) in keys(timeout)]
assert len(times)==len(timeout) and all(abs(float(r['terminal_vx']))<1 for r in times)
summary=[]
for label,selected in [('collision',collision),('long_wait_timeout',timeout)]:
 summary.append(dict(category=label,high=sum(r['density']=='high' for r in selected),low=sum(r['density']=='low' for r in selected),count=len(selected),total_episodes=len(rows),percent=100*len(selected)/len(rows)))
with (ROOT/'comparison/A_two_case_summary.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
with (ROOT/'comparison/A_two_case_episodes.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=['category','density','seed']);w.writeheader()
 for label,selected in [('collision',collision),('long_wait_timeout',timeout)]:
  for r in selected:w.writerow(dict(category=label,density=r['density'],seed=r['seed']))
print(json.dumps(dict(summary=summary,union=len(keys(collision)|keys(timeout)),stationary_median_s=statistics.median(float(r['stationary_s']) for r in times)),indent=2))
