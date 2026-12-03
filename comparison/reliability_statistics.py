"""Training-seed-level paired exact tests; fixed holdout and Holm families.
No scene-level pseudoreplication or repeated interim significance decisions.
"""
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd

def paired_p(d):
    d=np.asarray(d,dtype=float)
    if not len(d) or not np.isfinite(d).all():raise ValueError('finite paired observations required')
    null=np.array(list(product([-1.,1.],repeat=len(d))))@d/len(d)
    return float(np.mean(np.abs(null)>=abs(d.mean())-1e-12))

def holm(ps):
    ps=np.asarray(ps,dtype=float);order=np.argsort(ps);out=np.empty(len(ps))
    out[order]=np.minimum(1.,np.maximum.accumulate((len(ps)-np.arange(len(ps)))*ps[order]))
    return out

def report(t,out):
    out=Path(out);h=t[t.split=='holdout'];wanted={(v,s) for v in ['A','B','C','D','E','BC'] for s in [2,3,4,5,6]}
    ready=set(zip(h.variant,h.seed))==wanted and len(h)==30
    intro=['# 통계 분석 — 학습 시드를 단위로 한 비교','',
      '새 교통 시드 1005–1404의 holdout만 추론에 사용한다. 6개 방식 × 5개 학습 시드의 평가가 모두 끝나기 전에는 p값을 공개하거나 유의성을 판단하지 않는다. 기존 교통 장면은 진단용이다.','',
      '차이는 후보 − 대조군의 퍼센트포인트다. 저비용 성공률은 양수가, 충돌·시간 초과·비용 초과율은 음수가 개선 방향이다. 각 시드의 차이, 평균 개선 폭, 학습 시드 부트스트랩 95% 구간(10,000회)을 보고한다. 구간은 보정 전 탐색적 구간이며 유의성 판정에 대체 사용하지 않는다.','',
      '검정은 같은 학습 시드의 두 알고리즘 결과를 교환하는 양측 정확 순열검정(평균 차이, 2^n 부호 조합)이다. 귀무가설 아래 각 쌍의 라벨 교환 가능성/차이의 부호 대칭을 가정한다. 고정된 평가 장면에 조건부인 학습 시드 변동을 분석하며, 새로운 도로·날씨로의 일반화를 보장하지 않는다.','',
      '**5시드에서는 양측 정확 p값 최솟값이 2/32=0.0625다. 따라서 이 검정으로 p<0.05를 얻을 수 없다.** 이는 성능 차이가 없다는 증거가 아니며, 효과가 작거나 검정력이 부족할 수 있다. 학습 시드를 늘리더라도 검정력은 효과 크기와 변동성에 달려 있다.','',
      '주 분석군: BC 대 A/B/C의 저비용 성공률, 3개 비교에 Holm 보정. 보조 분석군: 나머지 성공률 비교 및 모든 충돌·시간 초과·비용 초과 비교, 32개 비교에 별도 Holm 보정. 두 군의 목적을 구분하고 전체 35개 검정에 대한 가족오류율 보장을 주장하지 않는다. 보정 p<0.05를 유의성 기준으로 사용한다. 비유의성을 안전성 동등으로 해석하지 않는다.','',
      'B/C 선정에는 최초 시드 2 결과를 사용했으며 시드 2 모델은 재사용된다. 따라서 후속 결과는 완전히 독립적인 확증 연구가 아니다. BC의 보상 총량도 달라지므로 유의한 차이가 있어도 결합 시너지 자체가 입증되지는 않는다.','']
    if not ready:
        intro += [f'현재 완료된 holdout 모델 평가: {len(h)}/30. **통계 검정 대기 중.**']
    else:
        rng=np.random.default_rng(20261203);rows=[]
        for v,control in [('B','A'),('C','A'),('D','A'),('E','A'),('BC','A'),('BC','B'),('BC','C')]:
            pair=h[h.variant==v].merge(h[h.variant==control],on='seed',suffixes=('_v','_c')).sort_values('seed')
            assert list(pair.seed)==[2,3,4,5,6]
            for metric in ['success_pct','collision_pct','ego_collision_pct','timeout_pct','excess_cost_pct']:
                d=(pair[metric+'_v']-pair[metric+'_c']).to_numpy();b=rng.choice(d,size=(10000,5),replace=True).mean(axis=1)
                lo,hi=np.quantile(b,[.025,.975]);higher=metric=='success_pct'
                rows.append(dict(variant=v,control=control,metric=metric,family='primary' if v=='BC' and metric=='success_pct' else 'secondary',
                    n=5,delta_pp=d.mean(),ci95_low_pp=lo,ci95_high_pp=hi,improved_seeds=int(np.sum(d>0 if higher else d<0)),
                    p_exact=paired_p(d),seed_deltas=';'.join(map(str,d))))
        z=pd.DataFrame(rows)
        for family,idx in z.groupby('family').groups.items():z.loc[idx,'p_holm']=holm(z.loc[idx,'p_exact'])
        z['significant_005']=z.p_holm<.05;z.to_csv(out/'statistics.csv',index=False)
        intro += ['| Comparison | Metric | Δ pp | 95% CI | Improved seeds | p exact | p Holm |','|---|---|---:|---|---:|---:|---:|']
        for r in z.itertuples():intro.append(f'| {r.variant} − {r.control} | {r.metric} | {r.delta_pp:+.3f} | [{r.ci95_low_pp:+.3f}, {r.ci95_high_pp:+.3f}] | {r.improved_seeds}/5 | {r.p_exact:.4f} | {r.p_holm:.4f} |')
    intro += ['', '방법 참고: [SciPy paired permutation test](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html), [Holm multiple-testing correction](https://www.statsmodels.org/v0.14.6/generated/statsmodels.stats.multitest.multipletests.html).']
    (out/'statistics.md').write_text('\n'.join(intro)+'\n')
