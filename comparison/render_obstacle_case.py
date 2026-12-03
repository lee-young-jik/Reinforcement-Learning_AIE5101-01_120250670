"""Replay A/low/59, a verified ramp-end obstacle collision at 34.5 s."""
from render_cases import ROOT,font
import torch,numpy as np,random,gym,json
from PIL import Image,ImageDraw

torch.set_num_threads(1);torch.manual_seed(59);np.random.seed(59);random.seed(59)
actor=torch.load(ROOT/'models/A_seed2_500k.pt',map_location='cpu').eval()
env=gym.make('merge_eval_low_density-v0').unwrapped;env.seed(59)
env.configure({'cooperative_prob':.8,'mpc_control':True,'screen_width':1000,'screen_height':240,'scaling':13,'show_mpc_trajectory':False,'show_other_vehicles_predict':False})
obs=env.reset();frames=[];records=[]
try:
 for step in range(1,101):
  with torch.no_grad():action=int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
  obs,_,done,info=env.step(env.check_action(action,'simple'))
  t=step*.5
  records.append(dict(time_s=t,x=float(env.vehicle.position[0]),y=float(env.vehicle.position[1]),speed=float(env.vehicle.velocity[0]),crash=bool(env.vehicle.crashed),merged=bool(env.have_changed)))
  if t>=26:
   for v in env.road.vehicles:v.color=(70,170,230)
   env.vehicle.color=(0,170,90)
   raw=env.render(mode='rgb_array');assert raw.max()>raw.min()
   im=Image.new('RGB',(1000,340),'white');im.paste(Image.fromarray(raw),(0,100));draw=ImageDraw.Draw(im)
   draw.text((15,8),f'A baseline | low density | seed 59 | t={t:.1f}s'+(' | CRASH' if env.vehicle.crashed else ''),font=font(22),fill='#0f172a')
   draw.text((15,39),'GREEN = ego | YELLOW = fixed ramp-end obstacle at x=700 m',font=font(20),fill='#334155')
   draw.text((15,69),f'Ego speed {env.vehicle.velocity[0]:.2f} m/s | x={env.vehicle.position[0]:.2f} m | Merge completed: {env.have_changed}',font=font(20),fill='#b45309')
   frames.append(im)
  if done:break
 assert env.vehicle.crashed and t==34.5 and not env.have_changed
 frames[0].save(ROOT/'docs/figures/obstacle_A_low59.gif',save_all=True,append_images=frames[1:],duration=[500]*(len(frames)-1)+[2000],loop=0)
 frames[-1].save(ROOT/'docs/figures/obstacle_A_low59_final.png')
 (ROOT/'docs/results/obstacle_A_low59.json').write_text(json.dumps(records,indent=2)+'\n')
 print(records[-1])
finally:env.close()
