"""Generate a paired analysis whenever a complete evaluation becomes available."""
import argparse
from itertools import combinations
from pathlib import Path
import time

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
FILES = {"A": "A_merge_zone.csv", **{p: f"{p}_training_shield.csv" for p in "BCD"}}
METRICS = {
    "success": "저비용 성공률 (%p)", "goal": "도달률 (%p)", "crash": "충돌률 (%p)",
    "timeout": "시간 초과율 (%p)", "duration_goal": "도달 시간 (초)",
    "merge_goal": "합류 시간 (초)", "safe_wait_s": "진입 기회에서 대기 (초)",
    "speed_mismatch": "합류 속도 차이 (m/s)", "rear_peak_brake": "뒤차 최대 감속 (m/s²)",
    "actual_gain_2s": "합류 후 2초 속도 변화 (m/s)", "cost": "안전 비용",
    "late_merge": "시작선 통과 후 10초 내 미합류율 (%p)",
    "hard_brake": "뒤차 감속 3m/s² 이상 비율 (%p)",
    "speed_drop": "합류 후 2초 속도 감소율 (%p)",
    "by15": "15초 이내 도달률 (%p)",
}
RATES = {"success", "goal", "crash", "timeout", "by15", "late_merge", "hard_brake", "speed_drop"}


def load_complete(path):
    if not path.exists() or not path.stat().st_size:
        return
    data = pd.read_csv(path)
    keys = pd.MultiIndex.from_product([["high", "low"], range(5, 405)], names=["density", "seed"])
    data = data.set_index(["density", "seed"]).sort_index()
    if not data.index.equals(keys):
        return
    data["timeout"] = 1 - data.done
    data["success"] = data.goal * (data.cost < .5)
    data["duration_goal"] = data.duration_s.where(data.goal == 1)
    data["merge_goal"] = data.merge_s.where(data.goal == 1)
    data["by15"] = data.goal * (data.duration_s <= 15)
    data["late_merge"] = (~data.merge_delay_s.le(10)).where(data.entry_s.notna())
    data["hard_brake"] = data.rear_peak_brake.ge(3).where(data.rear_peak_brake.notna())
    data["speed_drop"] = data.actual_gain_2s.lt(0).where(data.actual_gain_2s.notna())
    for col in RATES:
        data[col] *= 100
    return data


def generate():
    runs = {}
    for policy, filename in FILES.items():
        data = load_complete(ROOT / filename)
        if data is not None:
            runs[policy] = data
    rng = np.random.default_rng(2026)
    lines = ["# 합류 정책 비교", "", f"평가 완료 정책  {', '.join(runs) or '없음'}", "",
             "학습 시드 2의 최종 모델을 동일한 안전 필터로 평가했다. 밀도별 교통 장면은 400개다. "
             "성공은 충돌 없이 목표에 도달하고 누적 비용이 0.5 미만인 경우다.", "",
             "## 정책별 기록", "",
             "|정책|밀도|성공률 (%)|충돌률 (%)|시간 초과율 (%)|도달한 주행 시간 (초)|15초 이내 도달률 (%)|",
             "|---|---|---:|---:|---:|---:|---:|"]
    summaries = []
    for p, data in runs.items():
        for d, group in data.groupby(level="density"):
            vals = group[["success","crash","timeout","duration_goal","by15"]].mean()
            lines.append(f"|{p}|{d}|" + "|".join(f"{v:.2f}" for v in vals) + "|")
    lines.extend(["", "## 기준선에서 관측한 주행 문제", "",
                  "|정책|밀도|10초 내 미합류 / 시작선 통과|뒤차 감속 3m/s² 이상 / 관측|2초 뒤 속도 감소 / 관측|",
                  "|---|---|---:|---:|---:|"])
    for policy, data in runs.items():
        for density, group in data.groupby(level="density"):
            counts = []
            for metric in ("late_merge", "hard_brake", "speed_drop"):
                values = group[metric].dropna()
                counts.append(f"{int(values.sum() / 100)}/{len(values)}")
            lines.append(f"|{policy}|{density}|" + "|".join(counts) + "|")
    for ref, p in combinations(runs, 2):
        lines.extend(["", f"## {p}에서 {ref}를 뺀 차이", "",
                      "|지표|밀도|대응 장면 수|평균 차이|95% 구간|", "|---|---|---:|---:|---|"])
        for metric, label in METRICS.items():
            for d in ("high", "low"):
                diff = (runs[p].loc[d,metric] - runs[ref].loc[d,metric]).dropna().to_numpy()
                if not len(diff):
                    continue
                mean = diff.mean()
                samples = rng.choice(diff, (3000,len(diff))).mean(axis=1)
                lo, hi = np.quantile(samples,[.025,.975])
                lines.append(f"|{label}|{d}|{len(diff)}|{mean:+.3f}|[{lo:+.3f}, {hi:+.3f}]|")
                summaries.append(dict(policy=p, reference=ref, metric=metric, density=d,
                                      n=len(diff), difference=mean, lower=lo, upper=hi))
    lines.extend(["", "## 해석 기준", "",
                  "시간 차이는 두 정책이 모두 도달한 장면에서 계산한다. 15초 이내 도달률은 실패를 포함한 전체 장면의 보조 지표다. "
                  "뒤차 감속은 뒤차를 식별해 관찰한 구간의 최대값이며, 관찰 시간이 2초보다 짧을 수 있다. "
                  "2초 속도 변화는 2초 뒤까지 관측된 경우에 계산한다. "
                  "구간은 평가 장면별 대응 차이의 부트스트랩 95% 구간이다. 학습 시드 간 변동은 포함하지 않는다. "
                  "희귀 충돌의 관측 차이가 0이어도 두 정책의 안전성이 동등하다고 판정할 수 없다."])
    target = ROOT / "comparison_results.md"
    tmp = target.with_suffix(".tmp")
    tmp.write_text("\n".join(lines)+"\n")
    tmp.replace(target)
    if summaries:
        pd.DataFrame(summaries).to_csv(ROOT / "paired_differences.csv",index=False)
    return len(runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--follow", action="store_true")
    follow = parser.parse_args().follow
    previous = None
    while True:
        counts = tuple((ROOT/f).stat().st_size if (ROOT/f).exists() else 0 for f in FILES.values())
        if counts != previous:
            if generate() == 4:
                break
            previous = counts
        if not follow:
            break
        time.sleep(45)
