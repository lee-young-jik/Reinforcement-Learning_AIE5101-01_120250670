"""A/high16: factual vs a single shield-permitted LEFT at t=7.0 s.
Both panels use A; the bottom is a counterfactual, not a new trained policy.
"""
from render_cases import ROOT,font
import gym,highway_env,torch,numpy as np,random,json
from PIL import Image,ImageDraw

def rollout(intervene):
    torch.manual_seed(16);np.random.seed(16);random.seed(16)
    actor=torch.load(ROOT/'models/A_seed2_500k.pt',map_location='cpu').eval()
    env=gym.make('merge_eval_high_density-v0').unwrapped;env.seed(16)
    env.configure({'cooperative_prob':.8,'mpc_control':True,'screen_width':1000,'screen_height':220,'scaling':7,
                   'show_mpc_trajectory':False,'show_other_vehicles_predict':False})
    obs=env.reset();frames=[];records=[];done=False;cost=0;merge=None;goal=None
    try:
        for i in range(41):
            if i and not done:
                with torch.no_grad(): requested=int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
                executed=env.check_action(requested,'simple')
                if intervene and i==15:
                    assert env.check_action(0,'simple')==0
                    executed=0
                obs,_,done,info=env.step(executed);cost+=info['cost']
                if env.have_changed and merge is None:merge=i*.5
                if info['success'] and not info['crashed']:goal=i*.5
                records.append(dict(t_s=i*.5,requested=requested,executed=executed,cost=cost,x=float(env.vehicle.position[0]),y=float(env.vehicle.position[1])))
            for v in env.road.vehicles:v.color=(70,170,230)
            env.vehicle.color=(0,170,90)
            frame=Image.fromarray(env.render(mode='rgb_array'))
            canvas=Image.new('RGB',(1000,300),'white');canvas.paste(frame,(0,80));d=ImageDraw.Draw(canvas)
            label='COUNTERFACTUAL: A + one LEFT at t=7.0s' if intervene else 'FACTUAL: unchanged A policy'
            d.text((12,5),label,font=font(22),fill='#0f172a')
            status='GOAL (frozen)' if goal else 'MERGED' if merge else 'NOT MERGED'
            d.text((12,34),f't={i*.5:.1f}s | {status} | speed={env.vehicle.velocity[0]:.1f} m/s | cost={cost:.1f}',font=font(20),fill='#334155')
            if intervene and 7<=i*.5<=8:d.text((12,58),'Only one action replaced; all subsequent actions come from A.',font=font(17),fill='#b45309')
            frames.append(canvas)
        return frames,dict(merge_s=merge,goal_s=goal,cost=cost,trace=records)
    finally:env.close()

if __name__=='__main__':
    torch.set_num_threads(1)
    a,ra=rollout(False);c,rc=rollout(True)
    assert ra['merge_s'] is None and rc['merge_s']==10 and rc['goal_s']==13.5 and rc['cost']==0
    frames=[]
    for top,bottom in zip(a,c):
        im=Image.new('RGB',(1000,635),'#e2e8f0');im.paste(top,(0,35));im.paste(bottom,(0,335))
        ImageDraw.Draw(im).text((12,5),'Same A model / same initial traffic / high density seed 16',font=font(21),fill='#0f172a');frames.append(im)
    frames[10].save(ROOT/'docs/figures/opportunity_A_high16.gif',save_all=True,append_images=frames[11:],duration=500,loop=0)
    frames[27].save(ROOT/'docs/figures/opportunity_A_high16_still.png')
    (ROOT/'docs/results/opportunity_A_high16.json').write_text(json.dumps(dict(factual=ra,counterfactual=rc),indent=2)+'\n')
    print('Verified: counterfactual merge 10.0s, goal 13.5s, cost 0; baseline no merge in clip.')
