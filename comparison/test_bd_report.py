"""Exercise complete report in a temporary directory; D copied as identity control."""
from pathlib import Path
import shutil,tempfile
import pandas as pd
import report_bd_study as report
with tempfile.TemporaryDirectory() as tmp:
 report.OUT=Path(tmp)
 for seed in range(2,7):
  for split in ['diagnostic','holdout']:
   shutil.copyfile(report.ROOT/f'comparison/reliability/D_s{seed}_{split}.csv',report.OUT/f'BD_s{seed}_{split}.csv')
 report.main()
 t=pd.read_csv(report.OUT/'statistics.csv')
 assert len(t)==15
 same=t[t.control=='D']
 assert (same.delta_pp==0).all() and (same.p_exact==1).all()
 assert len(pd.read_csv(report.OUT/'per_seed.csv'))==40
 print('PASS: complete report, five matched seeds, identity differences, 15 comparisons')
