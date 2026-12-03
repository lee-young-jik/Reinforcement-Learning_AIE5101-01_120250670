"""Compare common full-scene audits; keep missing policies visibly incomplete."""
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
metrics=['reversal_attempts','reversal_reversals','reversal_penalizable_reversals','reversal_risk_exempt_reversals','goal','crash','duration_s']
runs={}
for p in 'ABCDE':
    path=ROOT/(f'{p}_reversal_audit.csv' if p!='E' else 'E_training_shield.csv')
    if not path.exists(): continue
    d=pd.read_csv(path).set_index(['density','seed']).sort_index()
    expected=pd.MultiIndex.from_product([['high','low'],range(5,405)],names=['density','seed'])
    if d.index.equals(expected) and all(c in d for c in metrics): runs[p]=d
lines=['# 합류 번복 평가','',f'완료된 전체 평가: {", ".join(runs) or "없음"}',
       '', '위험 면제는 간격/TTC 규칙의 대리지표이며 필요한 철회의 정답 라벨이 아니다.',
       '번복은 2 Hz 위치 관측 기준으로 집계한다. 학습 시드 2 한 개의 결과다.', '',
       '|정책|밀도|장면 수|시도|번복|패널티 대상 번복|위험 면제 번복|목표 도달률|충돌률|',
       '|---|---|---:|---:|---:|---:|---:|---:|---:|']
for p,d in runs.items():
 for density,g in d.groupby(level='density'):
    counts=[int(g[k].sum()) for k in metrics[:4]]
    lines.append(f'|{p}|{density}|{len(g)}|'+ '|'.join(map(str,counts))+f'|{g.goal.mean():.3f}|{g.crash.mean():.3f}|')
rng=np.random.default_rng(2026)
for reference,policy in combinations(runs,2):
 lines += ['', f'## {policy}−{reference} 대응 차이', '', '|밀도|지표|장면 수|차이|95% 구간|','|---|---|---:|---:|---|']
 for density in ('high','low'):
  a,e=runs[reference].loc[density],runs[policy].loc[density]
  for m in metrics:
   diff=e[m]-a[m]
   if m=='duration_s': diff=diff[(e.goal==1)&(a.goal==1)]
   diff=diff.dropna().to_numpy()
   if not len(diff): continue
   lo,hi=np.quantile(rng.choice(diff,(3000,len(diff))).mean(axis=1),[.025,.975])
   lines.append(f'|{density}|{m}|{len(diff)}|{diff.mean():.4f}|[{lo:.4f}, {hi:.4f}]|')
lines+=['','구간은 평가 장면 변동만 포함한다. 번복 감소와 동시에 충돌·도착 시간을 해석한다. 번복이 거의 없으면 이 환경에서 E의 유효성을 판단할 수 없다.']
(ROOT/'reversal_results.md').write_text('\n'.join(lines)+'\n')
