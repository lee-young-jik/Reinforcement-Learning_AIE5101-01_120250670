"""Freeze failure cohorts from A; compare matched B-E scenes as evaluations finish.
Run --follow for automatic local updates. Never publishes or changes training.
"""
from pathlib import Path
import argparse,time,fcntl
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'comparison'
KEYS=pd.MultiIndex.from_product([['high','low'],range(5,405)],names=['density','seed'])

def load(path):
    if not path.exists():return None
    try:d=pd.read_csv(path).set_index(['density','seed']).sort_index()
    except (pd.errors.EmptyDataError,pd.errors.ParserError,KeyError):return None
    if not d.index.equals(KEYS) or d[['goal','crash','done','cost','duration_s']].isna().any().any():return None
    d['strict']=d.goal.eq(1)&d.cost.lt(.5)
    d['category']='pass'
    d.loc[d.goal.eq(1)&~d.strict,'category']='cost_fail'
    d.loc[d.done.eq(1)&d.goal.eq(0)&d.crash.eq(0),'category']='other_terminal'
    d.loc[d.done.eq(0),'category']='timeout'
    d.loc[d.crash.eq(1)&d.merge_s.isna(),'category']='premerge_crash'
    d.loc[d.crash.eq(1)&d.merge_s.notna(),'category']='postmerge_crash'
    return d

LABELS={'premerge_crash':'合류 완료 전 자차 충돌','postmerge_crash':'합류 완료 후 자차 충돌',
        'timeout':'500초 시간 초과','other_terminal':'자차 충돌·도달 없이 종료','cost_fail':'목표 도달했으나 비용 기준 초과'}
LABELS['premerge_crash']='합류 완료 전 자차 충돌'

def generate():
    a=load(ROOT/'docs/results/A.csv');assert a is not None
    runs={'A':a}
    for p in 'BCDE':
        data=load(OUT/f'{p}_training_shield.csv')
        if data is not None:runs[p]=data
    lines=['# A 실패 유형과 A–E의 대응 비교','',
      'A 최종 50만 스텝, 학습 시드 2, 고·저밀도 각 400장면. 원저자 공개 구현 기준선의 실패이며 저널 정책 전체의 실패라고 일반화하지 않는다.',
      '',f'현재 전체 평가 완료 정책: {", ".join(runs)}. D/E 등 미완료 정책은 결과에 포함하지 않는다.',
      '', '## 1. A의 실패 분해','',
      '|유형|고밀도 /400|저밀도 /400|전체 /800|','|---|---:|---:|---:|']
    for cat,label in LABELS.items():
        counts=[int(a.loc[d,'category'].eq(cat).sum()) for d in ('high','low')]
        lines.append(f'|{label}|{counts[0]}|{counts[1]}|{sum(counts)}|')
    lines += ['',f'저비용 성공 {a.strict.sum()}/800, 저비용 성공 기준 미달 {(~a.strict).sum()}/800. '
        '위 유형은 서로 배타적이다. 비용 기준은 누적 비용 <0.5다. 합류 완료 전 충돌은 진입 전/횡이동 중 충돌을 아직 분리하지 않는다.',
        '', '## 2. 주행 중 취약 징후 (실패 유형과 중복 가능)','',
        '|지표|고밀도|저밀도|','|---|---:|---:|']
    flags={
      '시작선 통과 후 10초 내 미합류':lambda d:(~d.merge_delay_s.le(10)).where(d.entry_s.notna()),
      '합류 후 뒤차 최대 감속 ≥3 m/s²':lambda d:d.rear_peak_brake.ge(3).where(d.rear_peak_brake.notna()),
      '합류 후 2초 자차 속도 감소':lambda d:d.actual_gain_2s.lt(0).where(d.actual_gain_2s.notna()),
      '합류 순간 뒤차 범퍼 간격 <5 m':lambda d:d.rear_gap_m.lt(5).where(d.rear_gap_m.notna())}
    for label,fn in flags.items():
        values=[]
        for density in ('high','low'):
            v=fn(a.loc[density]).dropna();values.append(f'{int(v.sum())}/{len(v)}')
        lines.append('|'+label+'|'+'|'.join(values)+'|')
    lines += ['', '감속과 좁은 간격은 위험 징후이지 그 자체가 사고 또는 인과관계의 증명은 아니다. 10초·3 m/s²·5m 문턱은 탐색적 정의이며 민감도 분석이 필요하다.',
      '', '## 3. A가 실패한 동일 장면은 개선됐는가?','',
      'A 실패 집합은 A의 결과만으로 고정했다. 개선 판정은 상대 정책의 저비용 성공이다. “충돌만 사라지고 시간 초과”한 경우는 회복으로 세지 않는다.',
      '', '|정책|A 실패 38장면 중 회복|A 성공 762장면 중 새 실패|전체 저비용 성공|자차 충돌|',
      '|---|---:|---:|---:|---:|']
    pairs=[]
    for p,d in runs.items():
        if p=='A':continue
        recovered=(~a.strict)&d.strict;regressed=a.strict&~d.strict
        lines.append(f'|{p}|{int(recovered.sum())}/{int((~a.strict).sum())}|{int(regressed.sum())}/{int(a.strict.sum())}|{int(d.strict.sum())}/800|{int(d.crash.sum())}/800|')
        for idx in a.index:
            pairs.append(dict(policy=p,density=idx[0],seed=idx[1],A_category=a.loc[idx,'category'],
              A_strict=int(a.loc[idx,'strict']),policy_strict=int(d.loc[idx,'strict']),
              recovered=int(recovered.loc[idx]),regressed=int(regressed.loc[idx]),
              policy_category=d.loc[idx,'category'],policy_duration_s=d.loc[idx,'duration_s']))
    lines += ['', '|A 실패 유형|A 장면 수|'+'|'.join(p+' 회복' for p in runs if p!='A')+'|',
      '|---|---:|'+'|'.join('---:' for p in runs if p!='A')+'|']
    for cat,label in LABELS.items():
        mask=a.category.eq(cat)
        lines.append(f'|{label}|{int(mask.sum())}|'+ '|'.join(str(int((mask&d.strict).sum())) for p,d in runs.items() if p!='A')+'|')
    lines += ['', '## 4. 고정한 A 실패 장면 목록','',
      '|밀도|시드|유형|합류 시각(s)|종료 시각(s)|비용|','|---|---:|---|---:|---:|---:|']
    for (density,seed),r in a[~a.strict].iterrows():
        merge='미관측' if pd.isna(r.merge_s) else f'{r.merge_s:.1f}'
        lines.append(f'|{density}|{seed}|{LABELS[r.category]}|{merge}|{r.duration_s:.1f}|{r.cost:.1f}|')
    audit_path=OUT/'A_failure_trace_audit.csv'
    if audit_path.exists():
        try:audit=pd.read_csv(audit_path)
        except pd.errors.EmptyDataError:audit=pd.DataFrame()
        if len(audit):
            baseline=a.loc[pd.MultiIndex.from_frame(audit[['density','seed']])]
            for col in ('duration_s','done','goal','cost','merge_s'):
                assert np.allclose(audit[col],baseline[col],equal_nan=True), f'Replay mismatch: {col}'
            lines += ['', '## 5. 실패 궤적 재실행 감사', '',f'38개 실패 장면 중 {len(audit)}개 감사 기록 도착. [원시 기록](A_failure_trace_audit.csv).']
            other=audit[(audit.done==1)&(audit.goal==0)&(audit.ego_crash==0)]
            if len(other):lines.append(f'자차 충돌 없이 종료된 감사 장면 {len(other)}개 중 {int(other.other_crash_count.gt(0).sum())}개에서 다른 차량 충돌을 확인했다. 원본 종료 조건은 다른 차량의 충돌도 포함한다.')
            stopped=audit[audit.done.eq(0)&audit.terminal_vx.abs().lt(1)]
            if len(stopped):
                lines.append(f'감사된 시간 초과 중 {len(stopped)}건은 종료 시 종방향 속도가 1 m/s 미만이다. 이 장면들의 저속 체류시간 중앙값은 {stopped.stationary_s.median():.1f}초다. 단순히 합류가 조금 늦은 문제보다 장시간 정체/정지 실패에 가깝다. 정책·안전 필터·저수준 제어기의 원인 분리는 추가 진단이 필요하다.')
            late=audit[audit.merge_x>700]
            lines.append(f'감사 기록 중 합류 완료 플래그가 진입로 끝 x=700m를 지난 뒤 켜진 사례 {len(late)}개. 이런 기록은 정상 합류 완료와 분리해서 해석해야 한다.')
            if len(late):lines.append('해당 밀도/시드: '+', '.join(f'{r.density}/{r.seed}' for r in late.itertuples()))
    if (OUT/'A_high16_action_diagnostic.json').exists():
        lines += ['', '### 대표 정지 장면의 행동 점검', '', '고밀도 시드 16의 별도 30초 재실행에서, 28–30초 동안 정책 요청과 필터 실행 모두 감속(행동 4)이었고 목표 속도는 0이었다. 해당 구간의 정지는 안전 필터가 가속을 감속으로 바꾼 것만으로 설명되지 않는다. 보상 원인까지 확정하는 증거는 아니다. [행동 기록](A_high16_action_diagnostic.json).']
    lines+=['', '## 6. 해석과 다음 검증','',
      '- 합류 지연은 B, 속도 불일치·합류 후 감속은 C/D, 실제 진입 복귀는 E의 검증 대상으로 연결한다. 보상별 원인은 아직 가설이다.',
      '- 번복 횟수는 별도의 A–E 공통 재평가에서 수집한다. 기존 CSV에 없는 값을 0으로 채우지 않는다.',
      '- 같은 시드를 회복해도 새 실패가 늘면 종합적인 개선이 아니다. 전체 결과 및 모든 정책 간 대응 비교와 함께 판단한다.',
      '- A에서 사후 선정한 실패 집합의 회복률은 탐색적 분석이다. 신규 장면과 복수 학습 시드에서 재검증하기 전 일반적인 실패 극복이라고 주장하지 않는다.',
      '- 합류 완료 후 고정 시간 사고율은 현재 가변 종료 기록으로 계산하지 않는다. 별도 동일 관찰창 평가가 필요하다.',
      '', '![A failure breakdown](A_failure_breakdown.png)']
    (OUT/'failure_analysis.md.tmp').write_text('\n'.join(lines)+'\n');(OUT/'failure_analysis.md.tmp').replace(OUT/'failure_analysis.md')
    a.loc[~a.strict].to_csv(OUT/'A_failure_cohort.csv')
    pd.DataFrame(pairs).to_csv(OUT/'failure_recovery_pairs.csv',index=False)
    fig,ax=plt.subplots(figsize=(9,4.8),layout='constrained')
    cats=list(LABELS);labels=['Crash before merge','Crash after merge','500 s timeout','Other terminal','Arrived, cost >= 0.5']
    for k,density in enumerate(('high','low')):
        values=[int(a.loc[density,'category'].eq(c).sum()) for c in cats]
        bars=ax.barh(np.arange(len(cats))+(k-.5)*.35,values,.33,label=density)
        ax.bar_label(bars,padding=3)
    ax.set_yticks(range(len(cats)),labels);ax.invert_yaxis();ax.set_xlabel('Episodes (400 per traffic density)');ax.set_xlim(0,19)
    ax.set_title('A baseline: 38 failures under the low-cost success criterion')
    ax.legend();fig.savefig(OUT/'A_failure_breakdown.png',dpi=160);plt.close(fig)
    return len(runs)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--follow',action='store_true');args=p.parse_args()
    if args.follow:
        lock=(OUT/'failure_analysis.lock').open('w')
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    while True:
        n=generate()
        print('Updated failure analysis, complete policies:',n,flush=True)
        if not args.follow or (n==5 and (OUT/'reversal_results.md').exists() and 'A, B, C, D, E' in (OUT/'reversal_results.md').read_text()):break
        time.sleep(45)
