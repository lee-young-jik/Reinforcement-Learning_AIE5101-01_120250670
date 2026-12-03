"""A-only timeout preview and source-rule cost audit of A/high/393."""
from render_cases import ROOT,rollout
from pathlib import Path
import torch,random,numpy as np,gym,json

torch.set_num_threads(1)
frames,meta=rollout('A',16)
frames[0].save(ROOT/'docs/figures/timeout_A_high16.gif',save_all=True,append_images=frames[1:],duration=500,loop=0)
torch.manual_seed(393);np.random.seed(393);random.seed(393)
actor=torch.load(ROOT/'models/A_seed2_500k.pt',map_location='cpu').eval()
env=gym.make('merge_eval_high_density-v0').unwrapped;env.seed(393)
env.configure({'cooperative_prob':.8,'mpc_control':True});obs=env.reset();records=[]
try:
 for step in range(1,101):
  with torch.no_grad():action=int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
  action=env.check_action(action,'simple');obs,_,done,info=env.step(action)
  ego=env.vehicle;x,y=ego.position
  wrong=.5 if y<5 and action==2 else 0.
  crash=float(ego.crashed)+sum(float(v.crashed and not ego.crashed) for v in env.road.vehicles[:-1])
  close=late=predicted=0.
  if env.config['mpc_control'] and env.config['use_mpc_cost'] and 0<y<6 and not env.have_changed:
   for v in env.road.vehicles[:-1]:
    if not (620<x<700 and abs(v.position[0]-x)<10):continue
    fx=ego.future_state[env.config['mpc_nth_position']*4,0]
    fy=ego.future_state[env.config['mpc_nth_position']*4+1,0]
    # Exact inequalities from released _cost, without correcting its model.
    collision=fx>v.position[0]+v.speed*1.0 and fx<v.position[0]+v.speed*.1 and abs(v.position[1]-fy)<2
    if action==0 and collision:predicted+=.2
    elif abs(v.speed-ego.speed)<1.5 and abs(v.position[0]-x)<5:close+=.1
   if x>680:late=.2
  assert abs(wrong+crash+close+late+predicted-info['cost'])<1e-8
  records.append(dict(time_s=step*.5,x=float(x),y=float(y),action=int(action),merged=bool(env.have_changed),
      wrong_action_cost=wrong,crash_cost=crash,similar_speed_close_cost=close,ramp_end_unmerged_cost=late,predicted_collision_cost=predicted,cost=float(info['cost'])))
  if done:break
 (ROOT/'docs/results/A_high393_cost_audit.json').write_text(json.dumps(records,indent=2)+'\n')
 print({k:sum(r[k] for r in records) for k in records[0] if k.endswith('cost')})
 print([r for r in records if r['cost']])
finally:env.close()
