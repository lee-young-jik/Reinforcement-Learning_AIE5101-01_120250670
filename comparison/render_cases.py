"""Render two declared high-density evaluation cases using final A/B models.

Case 16: largest observed A merge delay among high-density episodes.
Case 100: earliest high-density seed where A reaches the goal and B crashes.
Animations are capped at 20 seconds and keep finished trajectories frozen.
"""
import os
if os.environ.get('SDL_VIDEODRIVER') == 'dummy':
    os.environ.pop('SDL_VIDEODRIVER')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('OFFSCREEN_RENDERING', '1')
from pathlib import Path
import sys, random, json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src/agent')]
import gym, highway_env
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

def font(size):
    for path in ('/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if Path(path).exists(): return ImageFont.truetype(path,size)
    return ImageFont.load_default()

@torch.no_grad()
def rollout(policy,seed):
    actor=torch.load(ROOT/f'models/{policy}_seed2_500k.pt',map_location='cpu').eval()
    torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    env=gym.make('merge_eval_high_density-v0').unwrapped
    env.seed(seed)
    env.configure({'cooperative_prob':.8,'mpc_control':True,'screen_width':1000,'screen_height':230,'scaling':6,'show_mpc_trajectory':False,'show_other_vehicles_predict':False})
    obs=env.reset();frames=[];done=False;merged=None;finish=None
    try:
        for step in range(41):
            if step and not done:
                action=int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
                action=env.check_action(action,'simple')
                obs,_,done,info=env.step(action)
                if merged is None and env.have_changed: merged=step*.5
                if done: finish=step*.5
            status=('CRASH' if info['crashed'] else 'GOAL' if info['success'] else 'ENDED') if done else ('MERGED' if merged is not None else 'WAITING TO MERGE')
            raw=env.render(mode='rgb_array')
            assert raw.max() > raw.min(), 'Blank simulator render'
            frame=Image.fromarray(raw).convert('RGB')
            panel=Image.new('RGB',(1000,290),'#f8fafc');panel.paste(frame,(0,60));draw=ImageDraw.Draw(panel)
            time=finish if done else step*.5
            draw.text((15,8),f'{policy} | t={time:.1f}s | {status}'+(' (frozen)' if done else ''),font=font(22),fill='#0f172a')
            draw.text((15,35),f'Ego speed: {env.vehicle.velocity[0]:.1f} m/s | Same initial traffic, final 500k policy, same safety filter',font=font(16),fill='#475569')
            frames.append(panel)
        return frames,{'merge_time_from_start_s':merged,'end_time_s':finish,'status_at_clip_end':status}
    finally: env.close()

if __name__=='__main__':
    torch.set_num_threads(1)
    results={}
    for seed in (16,100):
        a,ma=rollout('A',seed);b,mb=rollout('B',seed)
        frames=[]
        for fa,fb in zip(a,b):
            canvas=Image.new('RGB',(1000,620),'white');canvas.paste(fa,(0,40));canvas.paste(fb,(0,330))
            ImageDraw.Draw(canvas).text((15,8),f'High density | evaluation seed {seed} | first 20 simulated seconds',font=font(21),fill='#0f172a')
            frames.append(canvas)
        path=ROOT/f'docs/figures/hard_case_{seed}.gif'
        frames[0].save(path,save_all=True,append_images=frames[1:],duration=500,loop=0)
        frames[16].save(ROOT/f'docs/figures/hard_case_{seed}_still.png')
        results[str(seed)]={'A':ma,'B':mb,'clip_seconds':20}
    (ROOT/'docs/results/rendered_cases.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))
