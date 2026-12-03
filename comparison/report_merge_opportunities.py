"""Generate the completed, explicitly scoped failure-opportunity audit report."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
x=pd.read_csv(ROOT/'comparison/A_opportunities_failures.csv')
a=pd.read_csv(ROOT/'docs/results/A.csv')
f=a.loc[~((a.goal==1)&(a.cost<.5))]
assert len(x)==len(f)==38 and x.baseline_match.all()
assert set(zip(x.density,x.seed))==set(zip(f.density,f.seed))
y=x[x.confirmed];n=len(y)
lines=['# A의 실패 장면에서 합류 기회 미활용 검증','',
'## 대상과 판정','',
'전체 800장면 중 저비용 성공 기준을 충족하지 못한 **38장면 전부**를 대상으로 했다. 성공한 762장면은 이번 기회 분석 대상이 아니다. 38건 모두 원본 평가의 목표 도달·자차 충돌·누적 비용·종료 시간·최초 합류 시간이 재실행 결과와 일치했다.','',
'1. 최초 합류 전, 평행 진입로 x∈[630,700)m에서 차체 y≥4.5m이고 현재·목표 차로가 모두 진입로인 상태를 1초 간격으로 검사한다.',
'2. A가 좌측 합류 이외의 행동을 실행했고 공통 안전 필터가 좌측 합류를 허용한 순간만 후보로 삼는다.',
'3. 환경을 복제하여 해당 행동 **한 번만 LEFT로 대체**한다. 이후에는 같은 A 정책·필터를 사용한다. Torch/NumPy/Python 난수 상태를 보존·복원하여 검증이 원본 궤적을 바꾸지 않도록 한다.',
'4. 대체 후 5초 이내 합류, 원래보다 최소 2초 빠른 합류, 대체 후 30초 이내 목표 도달, 모든 차량 충돌 없음, 에피소드 전체 누적 비용 <0.5를 모두 만족하면 확인 사례로 센다. 원래 합류하지 못한 경우에도 동일한 대체 경로 기준을 적용한다.',
'5. 한 장면에서 하나의 확인 사례를 찾으면 추가 탐색을 중지한다. 집계 단위는 기회 횟수가 아니라 **장면 수**다.','',
'## 결과','',f'- 확인된 합류 기회 미활용: **{n}/38 실패 장면 ({n/38*100:.2f}%)**.',
f'- 전체 평가 800장면에서 확인된 사례: **{n}/800 ({n/800*100:.3f}%)**. 전체 800장면을 기회 분석한 발생률이 아니라 실패 집합에서 확인한 하한이다.',
f'- 원래 시간 초과한 장면과 겹침: **{int(y.baseline_timeout.sum())}건**; 원래 자차 충돌한 장면과 겹침: **{int(y.baseline_crash.sum())}건**.',
f'- 조건을 만족한 반사실 경로를 찾지 못한 나머지 **{38-n}건**에 기회가 없었다고 단정하지 않는다.','',
'| 밀도 / 시드 | 원래 결과 | 명령 대체 시점 | 대체 시 합류 | 대체 시 목표 도달 | 대체 시 전체 비용 |',
'|---|---|---:|---:|---:|---:|']
for r in y.sort_values(['density','seed']).itertuples():
    w=json.loads(r.witness_json)
    outcome='500초 시간 초과' if r.baseline_timeout else '충돌' if r.baseline_crash else '기타 성공 기준 미달'
    lines.append(f'| {r.density} / {r.seed} | {outcome} | {w["t_s"]:.1f}s | {w["cf_merge_s"]:.1f}s | {w["cf_goal_s"]:.1f}s | {w["cf_cost"]:.1f} |')
lines += ['', '시간은 모두 에피소드 시작 기준이다. 대체 시점부터 걸린 시간과 혼동하지 않는다.','',
'## 대표 사례: high / 16','',
'![원본 A와 명령 한 번만 바꾼 반사실 주행](../docs/figures/opportunity_A_high16.gif)','',
'위: 원본 A. 아래: 7.0초에서 가속 대신 좌측 합류 명령 한 번만 실행하고 이후 다시 A로 주행. 원본은 500초 내 목표 미도달, 대체 경로는 10.0초 합류·13.5초 목표 도달·비용 0이다. 영상은 5–20초 구간이며 목표 도달 후 화면을 정지한다. **아래는 B/C/D/E나 새로 학습한 정책의 성능이 아니다.**','',
'## 해석과 한계','',
'이 결과는 특정 시뮬레이터 상태와 고정 난수열에서 더 나은 행동이 존재했음을 보여준다. 실제 도로의 안전 보장, 여러 미래 교통 반응에서의 성공 확률, 새 보상의 개선 효과를 증명하지 않는다. 1초 탐색 간격·5초 합류·30초 도달·2초 단축·비용 문턱 및 현재 A 정책에 의존하며, 조향 중 상태·여러 행동의 변경·더 긴 미래의 기회는 탐색하지 않았다. 이미 누적 비용이 0.5 이상인 시점의 대체는 확인 조건을 만족할 수 없다.','',
'충돌·시간 초과는 결과 유형이고 합류 기회 미활용은 행동 유형이므로 **세 항목을 합산하면 안 된다.** B–E가 이 장면들을 개선하는지는 동일 시드의 기존 평가와 별도로 비교해야 한다.','',
'## 재현','', '```bash', 'PYTHONWARNINGS=ignore .venv/bin/python comparison/audit_merge_opportunities.py --scope failures --workers 4', '.venv/bin/python comparison/report_merge_opportunities.py', 'PYTHONWARNINGS=ignore .venv/bin/python comparison/render_opportunity_case.py', '```','',
'[장면별 원자료](A_opportunities_failures.csv) · [대표 장면 궤적](../docs/results/opportunity_A_high16.json)']
(ROOT/'comparison/merge_opportunities.md').write_text('\n'.join(lines)+'\n')
print('confirmed',n,'timeout overlap',int(y.baseline_timeout.sum()),'crash overlap',int(y.baseline_crash.sum()))
