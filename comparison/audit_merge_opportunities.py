"""Counterfactual audit: one LEFT action, then the unchanged frozen A policy.
Preserve all RNG states around probes; verify baseline replay against saved evaluation.
A confirmed opportunity requires merger within 5 s, no collision anywhere,
goal within 30 s, total cost < .5, and >=2 s earlier merger than baseline.
Search every 1 s while fully on the parallel ramp, before any merge.
Counts are episode counts (at least one witness), not mutually exclusive outcomes.
"""
import argparse, copy, csv, json, random, sys
from pathlib import Path
from multiprocessing import Pool
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src/agent'),str(ROOT/'comparison')]
import gym, highway_env, numpy as np, pandas as pd, torch
import evaluate_checkpoint as ev
from train_variant import RAMP

@torch.no_grad()
def action(obs):
    return int(ev.actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])

def rng(): return (torch.get_rng_state(),np.random.get_state(),random.getstate())
def restore(s):
    torch.set_rng_state(s[0]); np.random.set_state(s[1]); random.setstate(s[2])

@torch.no_grad()
def probe(env, state, start_step, prior_cost):
    restore(state); e=copy.deepcopy(env); total=prior_cost; merged=None; crashed=False
    try:
        for k in range(60):
            if k==0: a=0
            else: a=e.check_action(action(obs),'simple')
            obs,_,done,info=e.step(a); total+=info['cost']
            crashed |= any(v.crashed for v in e.road.vehicles)
            if e.have_changed and merged is None: merged=(k+1)*.5
            if crashed or (k>=9 and merged is None): break
            if done: break
        return dict(confirmed=bool(merged is not None and merged<=5 and not crashed and info['success'] and total<.5),
                    cf_merge_s=None if merged is None else start_step*.5+merged,
                    cf_goal_s=start_step*.5+(k+1)*.5 if info['success'] and not crashed else None,
                    cf_cost=float(total),cf_crash=bool(crashed))
    finally: e.close();restore(state)

def replay(row):
    seed=int(row['seed']); density=row['density'];torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    env=gym.make(f'merge_eval_{density}_density-v0').unwrapped
    env.seed(seed);env.configure({'cooperative_prob':.8,'mpc_control':True})
    obs=env.reset();cost=0.;merge=None;allowed=0;tested=0;found=None
    base_merge=row['merge_s'] if pd.notna(row['merge_s']) else float('inf')
    try:
        for i in range(1000):
            requested=action(obs); executed=env.check_action(requested,'simple')
            saved=rng()
            x,y=env.vehicle.position
            eligible=(found is None and i%2==0 and not env.have_changed and env.vehicle.lane_index==RAMP
                      and env.vehicle.target_lane_index==RAMP and 630<=x<700 and y>=4.5
                      and executed!=0 and i*.5+2<base_merge)
            if eligible and env.check_action(0,'simple')==0:
                allowed+=1; tested+=1
                result=probe(env,saved,i,cost)
                if result['confirmed'] and result['cf_merge_s']<=base_merge-2:
                    found=dict(t_s=i*.5,requested=requested,executed=executed,x=float(x),y=float(y),**result)
            restore(saved)
            obs,_,done,info=env.step(executed);cost+=info['cost']
            if merge is None and env.have_changed:merge=(i+1)*.5
            if done:break
        goal=int(info['success'] and not info['crashed']);duration=(i+1)*.5
        matches=(goal==int(row['goal']) and int(info['crashed'])==int(row['crash']) and abs(cost-row['cost'])<1e-6
                 and abs(duration-row['duration_s'])<1e-6 and ((merge is None and pd.isna(row['merge_s'])) or (merge is not None and abs(merge-row['merge_s'])<1e-6)))
        return dict(density=density,seed=seed,baseline_match=matches,baseline_goal=goal,baseline_crash=int(info['crashed']),baseline_cost=cost,
                    baseline_duration_s=duration,baseline_merge_s=merge,probes=tested,confirmed=bool(found and matches),
                    witness_t_s=None if not found else found['t_s'],witness_json=json.dumps(found),
                    baseline_timeout=bool(not done and i==999))
    finally:env.close()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--scope',choices=['failures','all'],default='failures');p.add_argument('--workers',type=int,default=4);args=p.parse_args()
    rows=pd.read_csv(ROOT/'docs/results/A.csv')
    if args.scope=='failures':rows=rows.loc[~((rows.goal==1)&(rows.cost<.5))]
    out=ROOT/f'comparison/A_opportunities_{args.scope}.csv'
    with Pool(args.workers,initializer=ev.setup,initargs=(ROOT/'models/A_seed2_500k.pt',)) as pool,out.open('w') as f:
        writer=None
        for j,row in enumerate(pool.imap_unordered(replay,rows.to_dict('records')),1):
            if writer is None:writer=csv.DictWriter(f,fieldnames=row);writer.writeheader()
            writer.writerow(row);f.flush();print(j,len(rows),row['density'],row['seed'],'confirmed',row['confirmed'],'match',row['baseline_match'],flush=True)
