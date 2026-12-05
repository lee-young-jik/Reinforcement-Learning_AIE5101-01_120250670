"""Exploratory BD follow-up; matched training seeds, fixed prior evaluation scenes."""
from pathlib import Path
import numpy as np
import pandas as pd
from reliability_statistics import paired_p, holm
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'comparison/bd_study'
METRICS=['success_pct','ego_collision_pct','collision_pct','timeout_pct','excess_cost_pct','mean_cost','success_duration_s']

def summarize(path,variant,seed,split,start):
    x=pd.read_csv(path)
    assert len(x)==800 and set(zip(x.density,x.seed))=={(d,i) for d in ['high','low'] for i in range(start,start+400)},path
    good=(x.goal==1)&(x.cost<.5)&(x.any_crash==0)
    crash=x.any_crash==1
    wait=(x.done==0)&(x.goal==0)&~crash&(x.duration_s==500)
    excess=(x.goal==1)&(x.cost>=.5)&~crash
    assert (good.astype(int)+crash.astype(int)+wait.astype(int)+excess.astype(int)==1).all()
    return dict(variant=variant,seed=seed,split=split,success_pct=100*good.mean(),ego_collision_pct=100*x.crash.mean(),
        collision_pct=100*crash.mean(),timeout_pct=100*wait.mean(),excess_cost_pct=100*excess.mean(),
        mean_cost=x.cost.mean(),success_duration_s=x.loc[good,'duration_s'].mean())

def main():
    OUT.mkdir(exist_ok=True)
    rows=[]
    for v in ['A','B','D','BD']:
        for seed in range(2,7):
            for split,start in [('diagnostic',5),('holdout',1005)]:
                base=OUT if v=='BD' else ROOT/'comparison/reliability'
                p=base/f'{v}_s{seed}_{split}.csv'
                if p.exists():rows.append(summarize(p,v,seed,split,start))
    t=pd.DataFrame(rows);t.to_csv(OUT/'per_seed.csv',index=False)
    h=t[t.split=='holdout'];n=len(h[h.variant=='BD'])
    lines=['# B+D 후속 실험 결과','',f'B+D의 고정 비교 장면 평가 완료: **{n}/5 학습 시드**. A/B/D는 기존 완료 모델이다.',
        '', '기존 5시드 결과를 보고 B+D를 선택했다. `holdout`은 기존 파일 구분 이름이며 이번 실험에서 미사용 테스트를 뜻하지 않는다. 두 장면 집합 모두 이미 결과를 확인했으므로 탐색적 비교다.',
        '', '같은 학습 시드·같은 교통 장면끼리 비교하며, B+D가 완료된 시드만 사용한다. 도달 시간은 저비용 성공에 조건부이고 평균 비용은 전체 에피소드의 누적 비용이다. 모든 5시드가 끝나기 전에는 p값이나 신뢰구간을 계산하지 않는다.', '']
    for split in ['diagnostic','holdout']:
        seeds=sorted(t[(t.variant=='BD')&(t.split==split)].seed.unique())
        lines += [f'## {split}: 공통 완료 학습 시드 {seeds}','']
        if not seeds:continue
        means=t[(t.split==split)&t.seed.isin(seeds)].groupby('variant')[METRICS].mean()
        lines+=['| 방식 | 성공률 % | 자차 충돌 % | 충돌 종료 % | 시간 초과 % | 비용 초과 % | 평균 비용 | 성공 도달 초 |','|---|---:|---:|---:|---:|---:|---:|---:|']
        for v in ['A','B','D','BD']:lines.append('| '+v+' | '+' | '.join(f'{means.loc[v,m]:.3f}' for m in METRICS)+' |')
        lines+=['']
    if n==5:
        rng=np.random.default_rng(20261205);stats=[]
        for control in ['A','B','D']:
            pair=h[h.variant=='BD'].merge(h[h.variant==control],on='seed',suffixes=('_v','_c')).sort_values('seed')
            assert list(pair.seed)==list(range(2,7))
            for m in ['success_pct','ego_collision_pct','collision_pct','timeout_pct','excess_cost_pct']:
                d=(pair[m+'_v']-pair[m+'_c']).to_numpy()
                lo,hi=np.quantile(rng.choice(d,size=(10000,5),replace=True).mean(axis=1),[.025,.975])
                stats.append(dict(control=control,metric=m,delta_pp=d.mean(),ci_low=lo,ci_high=hi,p_exact=paired_p(d),
                    seed_deltas=';'.join(map(str,d))))
        z=pd.DataFrame(stats);z['p_holm']=holm(z.p_exact);z.to_csv(OUT/'statistics.csv',index=False)
        lines+=['## 탐색적 통계','',
            '후보−대조군의 %p 차이. 5개 학습 시드에 대한 양측 정확 부호 순열검정(짝 내 교환 가능성 가정), 15개 비교 전체에 Holm 보정. 95% 부트스트랩 구간은 보정 전 탐색적 구간이다. 고정 교통 장면에 조건부인 시드 변동이며 5쌍의 최소 p는 0.0625다. 비유의성은 안전성 동등의 증거가 아니다.', '',
            '| 대조군 | 지표 | 차이 %p | 95% 탐색 구간 | p | 보정 p |','|---|---|---:|---|---:|---:|']
        for row in z.itertuples():lines.append(f'| {row.control} | {row.metric} | {row.delta_pp:+.3f} | [{row.ci_low:+.3f}, {row.ci_high:+.3f}] | {row.p_exact:.4f} | {row.p_holm:.4f} |')
    lines+=['','B+D는 보너스 최대 합계가 +2인 단순 합산이다. 보상 총량 통제가 없어 개선이 나타나도 결합 시너지로 단정하지 않는다. B보다 대기율이 낮고 D보다 자차 충돌률이 낮은지, A 대비 전체 균형은 어떤지 함께 보고한다.']
    (OUT/'results.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
