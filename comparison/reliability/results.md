# Five-seed A–E and B+C study

Runs are incomplete until every variant has seeds 2–6 on both fixed evaluation splits. Training budget and original reward weights are held constant.

Collision termination includes non-ego collisions; ego collisions are also reported separately. Successful duration is conditional on low-cost success and must not be interpreted alone.

## Completed model evaluations

| variant | seed | split | success_pct | collision_pct | ego_collision_pct | timeout_pct | excess_cost_pct | success_duration_s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 2 | diagnostic | 95.25 | 1.5 | 1.125 | 2.625 | 0.625 | 11.164041994750656 |
| A | 2 | holdout | 96.125 | 1.375 | 1.25 | 2.125 | 0.375 | 11.118985695708712 |
| A | 3 | diagnostic | 97.125 | 1.5 | 1.125 | 1.375 | 0.0 | 11.443371943371943 |
| A | 3 | holdout | 95.75 | 1.625 | 1.5 | 2.375 | 0.25 | 11.380548302872063 |
| A | 4 | diagnostic | 97.375 | 1.625 | 1.25 | 0.8750000000000001 | 0.125 | 11.709884467265725 |
| A | 4 | holdout | 97.5 | 1.375 | 1.25 | 1.125 | 0.0 | 11.59871794871795 |
| A | 5 | diagnostic | 97.25 | 2.375 | 1.625 | 0.375 | 0.0 | 11.546272493573264 |
| A | 5 | holdout | 95.875 | 2.125 | 1.875 | 2.0 | 0.0 | 11.492829204693612 |
| A | 6 | diagnostic | 96.5 | 1.25 | 0.8750000000000001 | 2.25 | 0.0 | 11.476036269430052 |
| A | 6 | holdout | 96.875 | 0.375 | 0.25 | 2.75 | 0.0 | 11.390967741935484 |
| BC | 2 | diagnostic | 97.125 | 1.0 | 0.75 | 1.625 | 0.25 | 11.368082368082367 |
| BC | 2 | holdout | 97.0 | 0.625 | 0.375 | 1.7500000000000002 | 0.625 | 11.352448453608247 |
| BC | 3 | diagnostic | 97.0 | 1.5 | 1.125 | 1.375 | 0.125 | 11.429123711340207 |
| BC | 3 | holdout | 96.875 | 1.625 | 1.5 | 1.375 | 0.125 | 11.361290322580645 |
| BC | 4 | diagnostic | 96.5 | 1.875 | 1.5 | 1.625 | 0.0 | 11.521373056994818 |
| BC | 4 | holdout | 96.25 | 1.625 | 1.5 | 2.125 | 0.0 | 11.432467532467532 |
| BC | 5 | diagnostic | 96.625 | 1.375 | 1.125 | 1.25 | 0.75 | 11.436610608020699 |
| BC | 5 | holdout | 96.625 | 2.25 | 2.0 | 1.0 | 0.125 | 11.339586028460543 |
| BC | 6 | diagnostic | 96.625 | 2.25 | 1.7500000000000002 | 1.125 | 0.0 | 11.610608020698576 |
| BC | 6 | holdout | 96.375 | 1.625 | 1.5 | 2.0 | 0.0 | 11.521400778210117 |
| B | 2 | diagnostic | 97.125 | 1.375 | 1.0 | 1.375 | 0.125 | 11.435006435006436 |
| B | 2 | holdout | 97.0 | 0.5 | 0.25 | 2.5 | 0.0 | 11.37242268041237 |
| B | 3 | diagnostic | 96.625 | 1.125 | 0.75 | 2.125 | 0.125 | 11.490944372574386 |
| B | 3 | holdout | 95.75 | 1.0 | 0.8750000000000001 | 3.25 | 0.0 | 11.402741514360313 |
| B | 4 | diagnostic | 97.25 | 1.375 | 1.125 | 1.125 | 0.25 | 11.388817480719794 |
| B | 4 | holdout | 96.75 | 1.125 | 0.8750000000000001 | 1.7500000000000002 | 0.375 | 11.32235142118863 |
| B | 5 | diagnostic | 97.375 | 1.875 | 1.625 | 0.625 | 0.125 | 11.637355584082156 |
| B | 5 | holdout | 96.75 | 1.625 | 1.375 | 1.625 | 0.0 | 11.544573643410853 |
| B | 6 | diagnostic | 96.875 | 2.375 | 2.125 | 0.75 | 0.0 | 11.475483870967741 |
| B | 6 | holdout | 97.0 | 1.7500000000000002 | 1.625 | 1.25 | 0.0 | 11.39819587628866 |
| C | 2 | diagnostic | 97.25 | 1.375 | 1.0 | 1.0 | 0.375 | 11.348329048843187 |
| C | 2 | holdout | 97.125 | 1.125 | 1.0 | 1.5 | 0.25 | 11.294079794079794 |
| C | 3 | diagnostic | 96.0 | 2.625 | 2.125 | 1.125 | 0.25 | 11.34375 |
| C | 3 | holdout | 96.0 | 2.25 | 2.125 | 1.7500000000000002 | 0.0 | 11.295572916666666 |
| C | 4 | diagnostic | 95.375 | 2.625 | 2.25 | 1.7500000000000002 | 0.25 | 11.355176933158585 |
| C | 4 | holdout | 95.25 | 2.125 | 2.0 | 2.5 | 0.125 | 11.242782152230971 |
| C | 5 | diagnostic | 96.875 | 2.0 | 1.875 | 1.125 | 0.0 | 11.29483870967742 |
| C | 5 | holdout | 96.5 | 1.5 | 1.375 | 1.7500000000000002 | 0.25 | 11.207901554404145 |
| C | 6 | diagnostic | 96.625 | 1.25 | 1.0 | 2.0 | 0.125 | 11.658473479948254 |
| C | 6 | holdout | 96.875 | 0.5 | 0.375 | 2.25 | 0.375 | 11.552903225806451 |
| D | 2 | diagnostic | 97.25 | 2.75 | 2.625 | 0.0 | 0.0 | 11.453727506426736 |
| D | 2 | holdout | 97.125 | 2.625 | 2.5 | 0.0 | 0.25 | 11.397039897039898 |
| D | 3 | diagnostic | 96.375 | 1.875 | 1.5 | 1.5 | 0.25 | 11.731517509727626 |
| D | 3 | holdout | 96.375 | 1.375 | 1.25 | 2.125 | 0.125 | 11.641374837872892 |
| D | 4 | diagnostic | 95.875 | 1.7500000000000002 | 1.5 | 2.125 | 0.25 | 11.570404172099087 |
| D | 4 | holdout | 95.875 | 1.125 | 1.0 | 2.875 | 0.125 | 11.505867014341591 |
| D | 5 | diagnostic | 97.0 | 1.625 | 1.5 | 1.375 | 0.0 | 11.670747422680412 |
| D | 5 | holdout | 97.0 | 1.25 | 1.125 | 1.5 | 0.25 | 11.580541237113403 |
| D | 6 | diagnostic | 97.75 | 1.375 | 1.0 | 0.625 | 0.25 | 11.898976982097187 |
| D | 6 | holdout | 96.875 | 1.625 | 1.375 | 0.8750000000000001 | 0.625 | 11.83741935483871 |
| E | 2 | diagnostic | 95.875 | 2.25 | 1.7500000000000002 | 1.7500000000000002 | 0.125 | 11.534550195567144 |
| E | 2 | holdout | 96.0 | 1.875 | 1.7500000000000002 | 2.125 | 0.0 | 11.477864583333334 |
| E | 3 | diagnostic | 96.25 | 1.5 | 1.0 | 2.25 | 0.0 | 11.496103896103897 |
| E | 3 | holdout | 95.75 | 1.125 | 1.0 | 3.0 | 0.125 | 11.402088772845953 |
| E | 4 | diagnostic | 97.375 | 1.375 | 1.0 | 0.8750000000000001 | 0.375 | 11.786264441591785 |
| E | 4 | holdout | 96.125 | 1.875 | 1.5 | 1.375 | 0.625 | 11.68855656697009 |
| E | 5 | diagnostic | 96.125 | 2.25 | 1.875 | 1.625 | 0.0 | 11.411573472041612 |
| E | 5 | holdout | 95.75 | 1.875 | 1.5 | 2.375 | 0.0 | 11.360966057441253 |
| E | 6 | diagnostic | 96.5 | 2.0 | 1.625 | 1.375 | 0.125 | 11.446891191709845 |
| E | 6 | holdout | 95.875 | 1.625 | 1.5 | 2.125 | 0.375 | 11.348109517601044 |

## Paired differences versus A

Differences use matched training seeds on the same evaluation scenes. Intervals below resample training seeds (10,000 bootstrap samples, seed 20261203), not individual episodes. With five training seeds, intervals remain exploratory. No confidence interval is shown until all five paired seeds are available.

- diagnostic, B − A, success_pct: +0.350 percentage points; 95% bootstrap interval [-0.250, +1.175].
- diagnostic, B − A, collision_pct: -0.025 percentage points; 95% bootstrap interval [-0.400, +0.575].
- diagnostic, B − A, ego_collision_pct: +0.125 percentage points; 95% bootstrap interval [-0.250, +0.700].
- diagnostic, B − A, timeout_pct: -0.300 percentage points; 95% bootstrap interval [-1.100, +0.450].
- diagnostic, B − A, excess_cost_pct: -0.025 percentage points; 95% bootstrap interval [-0.275, +0.125].
- diagnostic, C − A, success_pct: -0.275 percentage points; 95% bootstrap interval [-1.400, +1.000].
- diagnostic, C − A, collision_pct: +0.325 percentage points; 95% bootstrap interval [-0.200, +0.850].
- diagnostic, C − A, ego_collision_pct: +0.450 percentage points; 95% bootstrap interval [+0.050, +0.850].
- diagnostic, C − A, timeout_pct: -0.100 percentage points; 95% bootstrap interval [-0.875, +0.625].
- diagnostic, C − A, excess_cost_pct: +0.050 percentage points; 95% bootstrap interval [-0.100, +0.175].
- diagnostic, D − A, success_pct: +0.150 percentage points; 95% bootstrap interval [-0.950, +1.300].
- diagnostic, D − A, collision_pct: +0.225 percentage points; 95% bootstrap interval [-0.350, +0.800].
- diagnostic, D − A, ego_collision_pct: +0.425 percentage points; 95% bootstrap interval [+0.025, +1.000].
- diagnostic, D − A, timeout_pct: -0.375 percentage points; 95% bootstrap interval [-1.700, +0.925].
- diagnostic, D − A, excess_cost_pct: +0.000 percentage points; 95% bootstrap interval [-0.325, +0.225].
- diagnostic, E − A, success_pct: -0.275 percentage points; 95% bootstrap interval [-0.800, +0.250].
- diagnostic, E − A, collision_pct: +0.225 percentage points; 95% bootstrap interval [-0.150, +0.600].
- diagnostic, E − A, ego_collision_pct: +0.250 percentage points; 95% bootstrap interval [-0.100, +0.600].
- diagnostic, E − A, timeout_pct: +0.075 percentage points; 95% bootstrap interval [-0.700, +0.850].
- diagnostic, E − A, excess_cost_pct: -0.025 percentage points; 95% bootstrap interval [-0.275, +0.175].
- diagnostic, BC − A, success_pct: +0.075 percentage points; 95% bootstrap interval [-0.625, +1.025].
- diagnostic, BC − A, collision_pct: -0.050 percentage points; 95% bootstrap interval [-0.650, +0.550].
- diagnostic, BC − A, ego_collision_pct: +0.050 percentage points; 95% bootstrap interval [-0.350, +0.500].
- diagnostic, BC − A, timeout_pct: -0.100 percentage points; 95% bootstrap interval [-0.850, +0.650].
- diagnostic, BC − A, excess_cost_pct: +0.075 percentage points; 95% bootstrap interval [-0.225, +0.450].
- holdout, B − A, success_pct: +0.225 percentage points; 95% bootstrap interval [-0.275, +0.725].
- holdout, B − A, collision_pct: -0.175 percentage points; 95% bootstrap interval [-0.700, +0.625].
- holdout, B − A, ego_collision_pct: -0.225 percentage points; 95% bootstrap interval [-0.800, +0.600].
- holdout, B − A, timeout_pct: +0.000 percentage points; 95% bootstrap interval [-0.800, +0.675].
- holdout, B − A, excess_cost_pct: -0.050 percentage points; 95% bootstrap interval [-0.275, +0.175].
- holdout, C − A, success_pct: -0.075 percentage points; 95% bootstrap interval [-1.225, +0.725].
- holdout, C − A, collision_pct: +0.125 percentage points; 95% bootstrap interval [-0.325, +0.575].
- holdout, C − A, ego_collision_pct: +0.150 percentage points; 95% bootstrap interval [-0.275, +0.575].
- holdout, C − A, timeout_pct: -0.125 percentage points; 95% bootstrap interval [-0.600, +0.650].
- holdout, C − A, excess_cost_pct: +0.075 percentage points; 95% bootstrap interval [-0.125, +0.275].
- holdout, D − A, success_pct: +0.225 percentage points; 95% bootstrap interval [-0.750, +0.975].
- holdout, D − A, collision_pct: +0.225 percentage points; 95% bootstrap interval [-0.500, +0.950].
- holdout, D − A, ego_collision_pct: +0.225 percentage points; 95% bootstrap interval [-0.450, +0.900].
- holdout, D − A, timeout_pct: -0.600 percentage points; 95% bootstrap interval [-1.700, +0.625].
- holdout, D − A, excess_cost_pct: +0.150 percentage points; 95% bootstrap interval [-0.075, +0.400].
- holdout, E − A, success_pct: -0.525 percentage points; 95% bootstrap interval [-1.050, -0.075].
- holdout, E − A, collision_pct: +0.300 percentage points; 95% bootstrap interval [-0.250, +0.800].
- holdout, E − A, ego_collision_pct: +0.225 percentage points; 95% bootstrap interval [-0.300, +0.775].
- holdout, E − A, timeout_pct: +0.125 percentage points; 95% bootstrap interval [-0.250, +0.450].
- holdout, E − A, excess_cost_pct: +0.100 percentage points; 95% bootstrap interval [-0.200, +0.425].
- holdout, BC − A, success_pct: +0.200 percentage points; 95% bootstrap interval [-0.675, +0.950].
- holdout, BC − A, collision_pct: +0.175 percentage points; 95% bootstrap interval [-0.375, +0.800].
- holdout, BC − A, ego_collision_pct: +0.150 percentage points; 95% bootstrap interval [-0.475, +0.775].
- holdout, BC − A, timeout_pct: -0.425 percentage points; 95% bootstrap interval [-0.950, +0.325].
- holdout, BC − A, excess_cost_pct: +0.050 percentage points; 95% bootstrap interval [-0.050, +0.175].

B+C is a direct sum and can have a larger total bonus than B or C alone. A gain alone does not establish synergy; a scale-matched reward ablation is a subsequent experiment. The holdout contains new traffic seeds in the same simulator distribution, not new weather or road geometry.
