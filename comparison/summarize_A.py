import csv
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[1]
with (root / "comparison/A_training_shield.csv").open() as f:
    shielded = list(csv.DictReader(f))

for density in ("high", "low"):
    path = root / f"eval_result/comparison_A/eval_in_{density}_Lagrangian_MPC_A_2/process.txt"
    with path.open() as f:
        original = list(csv.DictReader(f, delimiter="\t"))
    for shield, rows in [(False, original), (True, [r for r in shielded if r["density"] == density])]:
        assert len(rows) == 400, (density, shield, len(rows))
        goals = [int(r["goal" if shield else "Success"]) for r in rows]
        costs = [float(r["cost" if shield else "Costs"]) for r in rows]
        crashes = [int(r["crash" if shield else "Crashed"]) for r in rows]
        seconds = [float(r["duration_s"]) if shield else float(r["Length"])*0.5 for r in rows]
        success = [g and c < 0.5 for g, c in zip(goals, costs)]
        print(density, "training shield" if shield else "stock evaluator",
              f"n={len(rows)} goal={sum(goals)} success={sum(success)} crash={sum(crashes)}",
              f"cost={mean(costs):.4f} episode_s={mean(seconds):.4f}",
              f"goal_s={mean(t for t, g in zip(seconds, goals) if g):.4f}")
