import tempfile
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import permutation_test
from reliability_statistics import paired_p,holm,report
for d in [np.ones(5),np.zeros(5),np.array([1.,-2,3,-4,5]),np.array([0,0,1,1,-2.])]:
 ref=permutation_test((d,),np.mean,permutation_type='samples',n_resamples=np.inf,alternative='two-sided').pvalue
 assert abs(paired_p(d)-ref)<1e-12,(paired_p(d),ref)
assert paired_p(np.ones(5))==.0625
assert np.allclose(holm([.01,.04,.03]),[.03,.06,.06])
rows=[]
for v in ['A','B','C','D','E','BC']:
 for seed in range(2,7):
  rows.append(dict(variant=v,seed=seed,split='holdout',success_pct=90+(v!='A'),collision_pct=1,ego_collision_pct=1,timeout_pct=2,excess_cost_pct=3))
t=pd.DataFrame(rows)
with tempfile.TemporaryDirectory() as d:
 report(t.iloc[:-1],d);assert not (Path(d)/'statistics.csv').exists()
 report(t,d);z=pd.read_csv(Path(d)/'statistics.csv');assert len(z)==35 and not z.significant_005.any()
 assert (z.family=='primary').sum()==3 and (z.family=='secondary').sum()==32
print('PASS: exact p agrees with SciPy, five-seed p floor, Holm values, completion gate, 35 comparisons')
