"""Replay the fixed A failure set and log terminal facts, without changing policy."""
from pathlib import Path
import sys, random, csv
from multiprocessing import Pool
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src/agent'),str(ROOT/'comparison')]
import numpy as np,pandas as pd,torch,gym,highway_env
from evaluate_checkpoint import setup
import evaluate_checkpoint as evaluator
from merge_reversal import ReversalMonitor

def replay(case):
    density,seed=case
    torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    env=gym.make(f'merge_eval_{density}_density-v0').unwrapped
    env.seed(seed);env.configure({'cooperative_prob':.8,'mpc_control':True})
    obs=env.reset();monitor=ReversalMonitor();merge_t=None;merge_x=None;stationary=0;cost=0
    try:
        for step in range(1,1001):
            with torch.no_grad(): action=int(evaluator.actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
            action=env.check_action(action,'simple')
            obs,_,done,info=env.step(action);cost+=info['cost'];monitor.update(env)
            stationary+=int(abs(env.vehicle.velocity[0])<1)
            if merge_t is None and env.have_changed:merge_t=step*.5;merge_x=float(env.vehicle.position[0])
            if done:break
        others=sum(v.crashed for v in env.road.vehicles if v is not env.vehicle)
        return dict(density=density,seed=seed,duration_s=step*.5,done=int(done),ego_crash=int(env.vehicle.crashed),
          other_crash_count=int(others),goal=int(info['success'] and not info['crashed']),cost=cost,
          terminal_x=float(env.vehicle.position[0]),terminal_y=float(env.vehicle.position[1]),
          terminal_vx=float(env.vehicle.velocity[0]),terminal_heading=float(env.vehicle.heading),
          merge_s=merge_t,merge_x=merge_x,stationary_s=stationary*.5,**monitor.metrics())
    finally:env.close()

if __name__=='__main__':
    a=pd.read_csv(ROOT/'docs/results/A.csv')
    cases=list(a.loc[~((a.goal==1)&(a.cost<.5)),['density','seed']].itertuples(index=False,name=None))
    with Pool(2,initializer=setup,initargs=(ROOT/'models/A_seed2_500k.pt',)) as pool, (ROOT/'comparison/A_failure_trace_audit.csv').open('w') as f:
        writer=None
        for row in pool.imap_unordered(replay,cases):
            if writer is None:writer=csv.DictWriter(f,fieldnames=row);writer.writeheader()
            writer.writerow(row);f.flush()
    print('Audited',len(cases),'baseline failures')
