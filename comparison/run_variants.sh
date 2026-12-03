#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 WANDB_MODE=disabled PYTHONWARNINGS=ignore PYTHONUNBUFFERED=1
for variant in B C D; do
  log="comparison/$variant.log"
  checkpoint="trained_models/Lagrangian_MPC_${variant}_2.pt"
  complete() {
    test -s "$checkpoint" && test -f "$log" && grep -Eq 'TotalEnvInteracts *[|] *5e[+]05 *[|]' "$log" &&
      python -c 'import sys, torch; sys.path.insert(0,"src/agent"); m=torch.load(sys.argv[1],map_location="cpu"); assert all(torch.isfinite(p).all() for p in m.parameters())' "$checkpoint"
  }
  if ! complete; then
    FI_TCP_IFACE=lo0 MERGE_VARIANT="$variant" IN_MPI=1 mpirun -np 4 python comparison/train_variant.py --safe_check --run_name "$variant" --save_every 25000 >"$log" 2>&1 || {
      grep -q 'MPI_Finalize failed' "$log" && complete || exit 1
    }
  fi
  python comparison/evaluate_checkpoint.py "trained_models/Lagrangian_MPC_${variant}_2.pt" "comparison/${variant}_training_shield.csv" >"comparison/eval_${variant}.log" 2>&1
done
