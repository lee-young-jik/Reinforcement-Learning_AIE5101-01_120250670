"""Check BD additive rewards on shared simulator states and unchanged A-E paths."""
import copy,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src/agent'),str(ROOT/'comparison')]
import numpy as np,torch,gym,highway_env
from train_variant import RewardMerge,RAMP
from unittest.mock import patch

def states():return np.random.get_state(),random.getstate(),torch.get_rng_state()
def restore(s):np.random.set_state(s[0]);random.setstate(s[1]);torch.set_rng_state(s[2])
random.seed(16);np.random.seed(16);torch.manual_seed(16)
e=RewardMerge('BD',**gym.spec('merge_game_env-v0')._kwargs)
e.seed(16);e.configure({'cooperative_prob':.8,'mpc_control':True});obs=e.reset()
seen_b=seen_d=False
for i in range(80):
 a=0 if e.vehicle.lane_index==RAMP else 3
 a=e.check_action(a,'simple');s=states();vals={}
 for v in ['A','B','D','BD']:
  restore(s);q=copy.deepcopy(e);q.variant=v
  _,r,_,info=q.step(a);vals[v]=r;q.close()
 assert abs((vals['BD']-vals['A'])-((vals['B']-vals['A'])+(vals['D']-vals['A'])))<1e-9
 seen_b|=vals['B']!=vals['A'];seen_d|=vals['D']!=vals['A']
 restore(s);obs,_,done,_=e.step(a)
 if done:break
e.close()
# Force both events to occur in one decision: neither component may overwrite the other.
from types import SimpleNamespace
from train_variant import Merge_game_env
q=RewardMerge.__new__(RewardMerge);q.variant='BD';q.started=False;q.wait_seconds=2.;q.have_changed=False
q.controlled_vehicles=[SimpleNamespace(lane_index=RAMP,crashed=False,velocity=[10.,0.])]
q.road=SimpleNamespace(vehicles=q.controlled_vehicles);q.check_action=lambda a,b:0
q.config={'policy_frequency':2}
def merged(self,a):self.have_changed=True;return None,2.,False,{}
with patch.object(Merge_game_env,'step',merged),patch('train_variant.acceleration_bonus',return_value=1.):
 _,r,_,info=q.step(0)
 assert abs(info['bonus']-(np.exp(-1)+1))<1e-9 and abs(r-(3+np.exp(-1)))<1e-9
print('PASS: shared-state BD reward additivity; simultaneous-event sum; simulator component observations',seen_b,seen_d)
# A crash must cancel both bonuses, including when both events occur together.
q.started=False;q.have_changed=False
q.controlled_vehicles[0].crashed=True
with patch.object(Merge_game_env,'step',merged):
 _,r,_,info=q.step(0)
 assert info['bonus']==0. and r==2.
print('PASS: crash cancels combined bonus')
