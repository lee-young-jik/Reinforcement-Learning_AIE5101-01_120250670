"""Replay A/high/25: selected for the smallest merge rear gap among A episodes
with >=4.9 m/s^2 observed follower braking. No dynamics or actions are changed.
"""
from render_cases import ROOT,font
import gym,highway_env,torch,numpy as np,random,json
from PIL import Image,ImageDraw
from train_variant import neighbors

torch.set_num_threads(1)
torch.manual_seed(25);np.random.seed(25);random.seed(25)
import sys
actor=torch.load(ROOT/'models/A_seed2_500k.pt',map_location='cpu').eval()
env=gym.make('merge_eval_high_density-v0').unwrapped
env.seed(25)
env.configure({'cooperative_prob':.8,'mpc_control':True,'screen_width':1000,'screen_height':240,
               'scaling':12,'show_mpc_trajectory':False,'show_other_vehicles_predict':False})
obs=env.reset();frames=[];records=[];merged=None;tracked=None;info={};done=False
try:
 for step in range(21):
    if step:
        with torch.no_grad(): action=int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
        action=env.check_action(action,'simple')
        obs,_,done,info=env.step(action)
    front,rear=neighbors(env)
    if env.have_changed and merged is None:
        merged=step*.5;tracked=rear
    if tracked is not None: rear=tracked
    gap=None if rear is None else float(env.vehicle.position[0]-rear.position[0]-(rear.LENGTH+env.vehicle.LENGTH)/2)
    rv=None if rear is None else float(rear.velocity[0])
    fg=None if front is None else float(front.position[0]-env.vehicle.position[0]-(front.LENGTH+env.vehicle.LENGTH)/2)
    for v in env.road.vehicles: v.color=(70,170,230)
    env.vehicle.color=(0,170,90)
    if rear is not None: rear.color=(245,135,35)
    raw=env.render(mode='rgb_array');assert raw.max()>raw.min()
    canvas=Image.new('RGB',(1000,370),'white');canvas.paste(Image.fromarray(raw),(0,130));draw=ImageDraw.Draw(canvas)
    state='COLLISION' if info.get('crashed') else 'MERGED' if merged is not None else 'MERGING APPROACH'
    draw.text((15,8),f'A baseline | high density | seed 25 | t={step*.5:.1f}s | {state}',font=font(23),fill='#0f172a')
    draw.text((15,40),'GREEN = ego      ORANGE = rear mainline car      BLUE = other traffic',font=font(19),fill='#334155')
    detail=f'Ego: {env.vehicle.velocity[0]:.1f} m/s'
    if rv is not None:detail+=f'    Rear: {rv:.1f} m/s'
    draw.text((15,72),detail,font=font(20),fill='#b45309')
    draw.text((15,100),f'Bumper gaps | rear: {gap:.2f} m | front: {fg:.2f} m' if gap is not None and fg is not None else 'Gap unavailable',font=font(20),fill='#b45309')
    records.append(dict(time_s=step*.5,merged=bool(env.have_changed),ego_vx=float(env.vehicle.velocity[0]),rear_vx=rv,rear_gap_m=gap,front_gap_m=fg,ego_crashed=bool(env.vehicle.crashed),front_crashed=bool(front.crashed) if front is not None else None,
                        crash=bool(info.get('crashed',False)),crashed_vehicle_indices=[i for i,v in enumerate(env.road.vehicles) if v.crashed],
                        ego_index=env.road.vehicles.index(env.vehicle),rear_index=None if rear is None else env.road.vehicles.index(rear)))
    frames.append(canvas)
    if done: break
 frames[6].save(ROOT/'docs/figures/close_merge_A25.gif',save_all=True,append_images=frames[7:],duration=800,loop=0)
 selected=[frames[11],frames[12],frames[-1]]
 storyboard=Image.new('RGB',(1000,370*3),'white')
 for i,im in enumerate(selected):storyboard.paste(im,(0,370*i))
 storyboard.save(ROOT/'docs/figures/close_merge_A25.png')
 (ROOT/'docs/results/close_merge_A25.json').write_text(json.dumps(records,indent=2)+'\n')
 print(json.dumps([r for r in records if r['time_s'] in (5.5,6,7.5)],indent=2))
finally:env.close()
