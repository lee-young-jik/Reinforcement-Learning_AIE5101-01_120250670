"""Render A high/200 (pre-merge crash) and high/393 (arrival, excess cost).
Selected illustrative episodes within the frequency-ranked failure categories.
"""
from render_cases import ROOT,font
import torch,numpy as np,random,gym,highway_env,json
from PIL import Image,ImageDraw

torch.set_num_threads(1)
actor=torch.load(ROOT/'models/A_seed2_500k.pt',map_location='cpu').eval()
for seed in (200,393):
 torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
 env=gym.make('merge_eval_high_density-v0').unwrapped
 env.seed(seed);env.configure({'cooperative_prob':.8,'mpc_control':True,'screen_width':1000,'screen_height':240,'scaling':10,'show_mpc_trajectory':False,'show_other_vehicles_predict':False})
 obs=env.reset();frames=[];records=[];cost=0.;done=False;info={}
 try:
  for step in range(101):
   if step:
    with torch.no_grad():action=int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
    action=env.check_action(action,'simple');obs,_,done,info=env.step(action);cost+=info['cost']
   state='CRASH' if env.vehicle.crashed else 'GOAL' if info.get('success') else 'MERGED' if env.have_changed else 'NOT YET MERGED'
   for v in env.road.vehicles:v.color=(70,170,230)
   env.vehicle.color=(0,170,90)
   raw=env.render(mode='rgb_array');assert raw.max()>raw.min()
   canvas=Image.new('RGB',(1000,350),'white');canvas.paste(Image.fromarray(raw),(0,110));d=ImageDraw.Draw(canvas)
   d.text((15,8),f'A baseline | high density | seed {seed} | t={step*.5:.1f}s | {state}',font=font(23),fill='#0f172a')
   d.text((15,41),f'GREEN = ego | Speed {env.vehicle.velocity[0]:.1f} m/s | x={env.vehicle.position[0]:.1f} m',font=font(20),fill='#334155')
   d.text((15,74),f'Cumulative safety cost: {cost:.2f} | Low-cost success requires cost < 0.50',font=font(20),fill='#b45309')
   frames.append(canvas);records.append(dict(time_s=step*.5,cost=cost,merged=bool(env.have_changed),goal=bool(info.get('success')),crash=bool(env.vehicle.crashed),speed=float(env.vehicle.velocity[0])))
   if done:break
  name=f'failure_A_high{seed}'
  frames[0].save(ROOT/f'docs/figures/{name}.gif',save_all=True,append_images=frames[1:],duration=[500]*(len(frames)-1)+[2000],loop=0)
  frames[-1].save(ROOT/f'docs/figures/{name}_final.png')
  (ROOT/f'docs/results/{name}.json').write_text(json.dumps(records,indent=2)+'\n')
  print(seed,records[-1])
 finally:env.close()
