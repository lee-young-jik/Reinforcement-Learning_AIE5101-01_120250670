"""Compare longitudinal motion around each merge on matched scene seeds."""
from itertools import combinations
from pathlib import Path
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
files = {"A":"A_kinematics.csv", **{p:f"{p}_training_shield.csv" for p in "BCD"}}
labels = {
    "merge_vx":"합류 순간 속도 (m/s)", "mean_accel_2s":"합류 뒤 2초 평균 가속도 (m/s²)",
    "percent_gain_2s":"합류 뒤 2초 속도 변화율 (%)", "ego_peak_brake":"내 차 최대 감속 (m/s²)",
    "rms_jerk":"가속도 변화의 RMS (m/s³)", "rear_peak_brake":"뒤차 최대 감속 (m/s²)",
    "front_gap_m":"합류 때 앞 범퍼 여유 (m)", "rear_gap_m":"합류 때 뒤 범퍼 여유 (m)",
    "post_time":"합류 후 도착까지 (초)", "safe_wait_s":"진입 가능 대기 (초)"}
columns = [f"vx_{k:+d}" for k in range(-4,5)]
keys = pd.MultiIndex.from_product([["high","low"],range(5,405)], names=["density","seed"])


def render(runs):
    text = ["# 합류 전후 주행 분석", "", "합류 완료를 0초로 정렬한 종방향 속도다. "
            "가속도는 속도 차이를 시간으로 나눈 값이고 변화율은 합류 시점 속도 대비 백분율이다. "
            "내 차 최대 감속과 가속도 변화는 전후 2초를 모두 관측한 주행에서 0.5초 간격으로 계산했다. "
            "뒤차 최대 감속은 합류 후 2초 이내 관측치다.", "",
            "![Merge speed](speed_profiles.png)", "",
            "|정책|밀도|지표|유효 주행 수|평균|중앙값|90백분위|", "|---|---|---|---:|---:|---:|---:|"]
    fig, axes = plt.subplots(1,2,figsize=(10,4),sharey=True)
    for ax, density in zip(axes, ("high","low")):
        for p, run in runs.items():
            g = run.loc[density]
            valid = g[columns].dropna()
            if len(valid):
                ax.plot(np.arange(-2,2.1,.5),valid.mean(),marker=".",label=f"{p} (n={len(valid)})")
            for m, name in labels.items():
                v = g[m].dropna()
                if len(v):
                    text.append(f"|{p}|{density}|{name}|{len(v)}|{v.mean():.3f}|{v.median():.3f}|{v.quantile(.9):.3f}|")
        ax.axvline(0,ls=":",color="gray")
        ax.set(xlabel="Seconds from merge completion", title=f"{density.capitalize()} density")
        ax.legend()
    axes[0].set_ylabel("Mean longitudinal speed (m/s)")
    fig.tight_layout()
    fig.savefig(root/"speed_profiles.png",dpi=160)
    plt.close(fig)
    text += ["", "## 같은 장면에서의 정책 간 차이", "",
             "두 정책에서 모두 관측된 장면만 포함한다. 구간은 장면별 짝을 재표집한 95% 부트스트랩 구간이다. "
             "단일 학습 시드의 탐색적 비교이며 여러 지표를 동시에 비교한 데 대한 보정은 하지 않았다.", "",
             "|차이|밀도|지표|대응 주행 수|평균 차이|95% 구간|","|---|---|---|---:|---:|---|"]
    rng = np.random.default_rng(91)
    for ref,p in combinations(runs,2):
        for d in ("high","low"):
            for m,name in labels.items():
                x = (runs[p].loc[d,m]-runs[ref].loc[d,m]).dropna().to_numpy()
                if len(x):
                    limits = np.quantile(rng.choice(x,(2000,len(x))).mean(axis=1),[.025,.975])
                    text.append(f"|{p}−{ref}|{d}|{name}|{len(x)}|{x.mean():+.3f}|[{limits[0]:+.3f}, {limits[1]:+.3f}]|")
    (root/"driving_analysis.md").write_text("\n".join(text)+"\n")


if __name__ == "__main__":
    runs = {}
    while len(runs)<4:
        for p,f in files.items():
            if p in runs or not (root/f).exists() or not (root/f).stat().st_size:
                continue
            table = pd.read_csv(root/f).set_index(["density","seed"]).sort_index()
            if table.index.equals(keys) and set(columns)<=set(table):
                table["post_time"]=(table.duration_s-table.merge_s).where(table.goal.eq(1))
                runs[p]=table
                render(runs)
        if len(runs)<4:
            time.sleep(15)
