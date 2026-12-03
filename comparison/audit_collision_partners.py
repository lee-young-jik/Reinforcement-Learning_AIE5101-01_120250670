"""Replay all 9 A ego crashes and record the actual collision handler pairs.
The observer invokes the original handler once without changing its result.
"""
from audit_failure_traces import ROOT,setup
from multiprocessing import Pool
import evaluate_checkpoint as evaluator
from highway_env.vehicle.objects import RoadObject
import gym,torch,numpy as np,random,pandas as pd,json

def replay(case):
 density,seed=case
 torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
 env=gym.make(f'merge_eval_{density}_density-v0').unwrapped;env.seed(seed)
 env.configure({'cooperative_prob':.8,'mpc_control':True});obs=env.reset();events=[]
 original=RoadObject.handle_collisions
 def observed(self,other,dt=0):
  ego=env.vehicle;involved=self is ego or other is ego
  before=bool(ego.crashed);impact=ego.impact
  original(self,other,dt)
  if involved and ((not before and ego.crashed) or (ego.impact is not None and ego.impact is not impact)):
   partner=other if self is ego else self
   events.append(dict(partner_type=type(partner).__name__,partner_kind='road_obstacle' if any(partner is o for o in env.road.objects) else 'vehicle',
       partner_position=[float(v) for v in partner.position],ego_position=[float(v) for v in ego.position],
       contact=bool(ego.crashed),impact_pending=ego.impact is not None))
 RoadObject.handle_collisions=observed
 try:
  for step in range(1,1001):
   with torch.no_grad():action=int(evaluator.actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
   obs,_,done,info=env.step(env.check_action(action,'simple'))
   if done:break
  assert env.vehicle.crashed and events
  return dict(density=density,seed=seed,duration_s=step*.5,ego_crashed=True,events=events)
 finally:RoadObject.handle_collisions=original;env.close()

if __name__=='__main__':
 d=pd.read_csv(ROOT/'docs/results/A.csv');cases=list(d.loc[d.crash==1,['density','seed']].itertuples(index=False,name=None))
 result=[]
 with Pool(2,initializer=setup,initargs=(ROOT/'models/A_seed2_500k.pt',)) as pool:
  for r in pool.imap_unordered(replay,cases):
   result.append(r);print(r['density'],r['seed'],sorted({v['partner_kind'] for v in r['events']}),flush=True)
 result.sort(key=lambda r:(r['density'],r['seed']))
 (ROOT/'docs/results/A_collision_partners.json').write_text(json.dumps(result,indent=2)+'\n')
