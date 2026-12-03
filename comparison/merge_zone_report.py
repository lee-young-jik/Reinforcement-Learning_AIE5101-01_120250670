"""Report time to merge after crossing the start of the parallel ramp."""
from itertools import combinations
from pathlib import Path
import time

import pandas as pd

root = Path(__file__).resolve().parent
files = {"A":"A_merge_zone.csv", **{p:f"{p}_training_shield.csv" for p in "BCD"}}
keys = pd.MultiIndex.from_product([["high","low"],range(5,405)],names=["density","seed"])
runs = {}
while len(runs) < len(files):
    for p, name in files.items():
        path = root/name
        if p in runs or not path.exists() or path.stat().st_size < 100:
            continue
        data = pd.read_csv(path).set_index(["density","seed"]).sort_index()
        if not data.index.equals(keys) or "merge_delay_s" not in data.columns:
            continue
        runs[p] = data
        lines = ["# 합류선 진입 후 합류 성능", "",
                 "평행 합류구간 시작선 통과부터 원본 환경의 합류 완료 판정까지 측정했다. 시작 시각은 0.5초 관측 사이에서 선형 보간했다. 거리는 시작선부터 도로 진행 방향으로 잰다.",
                 "", "|정책|밀도|시작선 통과 / 전체|합류 / 통과|평균 시간 (초)|중앙값 (초)|90백분위 (초)|평균 위치 (m)|",
                 "|---|---|---:|---:|---:|---:|---:|---:|"]
        for label, frame in runs.items():
            for density, g in frame.groupby(level="density"):
                t = g.merge_delay_s.dropna()
                lines.append(f"|{label}|{density}|{g.entry_s.count()}/{len(g)}|{len(t)}/{g.entry_s.count()}|{t.mean():.2f}|{t.median():.2f}|{t.quantile(.9):.2f}|{g.merge_distance_m.mean():.2f}|")
        for a,b in combinations(runs,2):
            for d in ("high","low"):
                delta = (runs[b].loc[d,"merge_delay_s"] - runs[a].loc[d,"merge_delay_s"]).dropna()
                lines.append(f"\n{d} 밀도에서 {b}−{a} 평균 {delta.mean():+.2f}초 (양쪽 모두 합류한 {len(delta)}장면).")
        (root/"merge_zone_results.md").write_text("\n".join(lines)+"\n")
    if len(runs)<len(files):
        time.sleep(10)
