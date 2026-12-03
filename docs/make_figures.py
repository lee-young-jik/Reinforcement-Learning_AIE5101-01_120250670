"""Render README figures from frozen evaluation CSVs, without running training."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': 'white', 'savefig.facecolor': 'white'})
colors = {'A': '#64748b', 'B': '#2563eb'}
runs = {p: pd.read_csv(ROOT / 'results' / f'{p}.csv') for p in 'AB'}
fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), layout='constrained')
metrics = [
    ('Low-cost success (%)', lambda d: (d.goal.eq(1) & d.cost.lt(.5)).mean()*100),
    ('Not merged within 10 s (%)', lambda d: (~d.loc[d.entry_s.notna(), 'merge_delay_s'].le(10)).mean()*100),
    ('Goal time, arrivals only (s)', lambda d: d.loc[d.goal.eq(1), 'duration_s'].mean())]
for ax, (label, metric) in zip(axes, metrics):
    for i, p in enumerate('AB'):
        vals = [metric(runs[p].query('density == @density')) for density in ('high', 'low')]
        bars = ax.bar(np.arange(2)+(i-.5)*.32, vals, width=.3, color=colors[p], label=p)
        ax.bar_label(bars, fmt='%.2f', padding=4, fontsize=10)
    ax.set_xticks([0, 1], ['High density', 'Low density'])
    ax.set_title(label, fontsize=12)
    ax.set_ylim(0, max(b.get_height() for b in ax.patches)*1.22)
    ax.grid(axis='y', alpha=.15)
axes[0].legend(ncol=2, frameon=False)
fig.suptitle('Final A/B checkpoints | 500k training steps | 400 scenes per density', fontsize=14)
fig.supxlabel('One training seed. Descriptive means; paired uncertainty is reported in the README.', fontsize=10)
fig.savefig(ROOT / 'figures' / 'ab_results.png', dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(12, 3.4), layout='constrained')
ax.set(xlim=(520, 760), ylim=(-9, 7))
ax.plot([520, 760], [0, 0], color='#64748b', lw=16, alpha=.25)
ax.plot([540, 550, 630, 700], [-7, -7, -5, -5], color='#64748b', lw=12, alpha=.25)
ax.plot([630, 700], [-2.5, -2.5], '--', color='white', lw=2)
for x, text in [(540, 'Start\nx = 540 m'), (630, 'Merge-zone entry\nx = 630 m'),
                (700, 'Ramp end\nx = 700 m'), (730, 'Goal\nx > 730 m')]:
    ax.axvline(x, color='#94a3b8', ls=':', lw=1)
    ax.text(x, 5, text, ha='center', fontsize=10)
ax.annotate('', xy=(690,0), xytext=(640,-5), arrowprops={'arrowstyle':'->','lw':3,'color':'#2563eb','connectionstyle':'arc3,rad=.2'})
ax.text(655, -8, 'Ego merges into the mainline', ha='center', color='#2563eb')
ax.scatter([585, 675, 718], [0, 0, 0], color='#475569', marker='s', s=120)
ax.scatter([560], [-6.75], color='#2563eb', marker='s', s=120)
ax.axis('off')
ax.set_title('Task geometry from the released environment (schematic, not to scale)', pad=12)
fig.savefig(ROOT / 'figures' / 'task.png', dpi=180)
plt.close(fig)
from matplotlib.patches import FancyBboxPatch

def box(ax, x, y, w, h, title, detail, color='#2563eb'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02',facecolor='#f8fafc',edgecolor=color,linewidth=1.6))
    ax.text(x+w/2,y+h*.72,title,ha='center',va='center',fontsize=12,weight='bold',color=color)
    ax.text(x+w/2,y+h*.32,detail,ha='center',va='center',fontsize=10,linespacing=1.6)

def arrow(ax, start, end):
    ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'->','color':'#475569','lw':1.8})

fig, ax = plt.subplots(figsize=(13,5),layout='constrained')
ax.set(xlim=(0,13),ylim=(0,5)); ax.axis('off')
box(ax,.2,2.8,2.6,1.3,'1. Observe','10 nearby vehicles\nRelative position & velocity\n50 policy inputs')
box(ax,3.5,2.8,2.6,1.3,'2. Choose action','Discrete SAC policy\nLeft / right / keep\nFaster / slower')
box(ax,6.8,2.8,2.6,1.3,'3. Execute','Same safety filter\nLow-level controller\nPhysics every 0.1 s')
box(ax,10.1,2.8,2.6,1.3,'4. Score','Original reward\n+ one event bonus\nOriginal safety cost')
for a,b in [(2.8,3.5),(6.1,6.8),(9.4,10.1)]: arrow(ax,(a,3.45),(b,3.45))
box(ax,4.1,.3,4.8,1.25,'5. Learn from replay','Store (observation, action, reward, cost, next observation)\nUpdate policy and reward / cost critics', '#0f766e')
arrow(ax,(11.4,2.8),(8.9,.93)); arrow(ax,(4.8,1.55),(4.8,2.8))
ax.text(1.5,1.8,'Choose a new action\nevery 0.5 seconds',ha='center',fontsize=11)
ax.set_title('Shared training loop for A, B, C and D', fontsize=16, pad=10)
fig.savefig(ROOT/'figures'/'training_loop.png',dpi=180); plt.close(fig)

fig, axes = plt.subplots(1,3,figsize=(13,4.6),layout='constrained')
for ax in axes:
    ax.set(xlim=(0,10),ylim=(-1,6)); ax.axis('off')
    ax.plot([.3,9.7],[3,3],color='#cbd5e1',lw=20,zorder=0)
    ax.plot([.3,7],[1,1],color='#e2e8f0',lw=15,zorder=0)
    ax.scatter([2,8],[3,3],s=150,marker='s',color='#475569')
axes[0].scatter([4],[1],s=150,marker='s',color='#2563eb')
arrow(axes[0],(4,1.3),(5,2.9))
axes[0].text(5,4.3,'An allowed gap appears',ha='center',fontsize=11)
axes[0].text(5,-.15,'Enter now: 1.00\nWait 2 allowed seconds: 0.37',ha='center',fontsize=11,linespacing=1.6)
axes[0].set_title('B | Use the opportunity',weight='bold',color='#2563eb')
axes[1].scatter([5],[3],s=150,marker='s',color='#0f766e')
axes[1].text(2,4.1,'22 m/s',ha='center'); axes[1].text(5,2,'Ego 22 m/s',ha='center'); axes[1].text(8,4.1,'22 m/s',ha='center')
axes[1].text(5,-.15,'Match both neighboring cars\nSmaller speed mismatch = larger bonus',ha='center',fontsize=10,linespacing=1.6)
axes[1].set_title('C | Match the gap speed',weight='bold',color='#0f766e')
axes[2].scatter([5],[3],s=150,marker='s',color='#9333ea')
arrow(axes[2],(5.4,3),(7.3,3))
axes[2].text(5,4.3,'Probe acceleration for 2 s',ha='center',fontsize=11)
axes[2].text(5,-.15,'Copy the simulator at merge completion\nReward safe speed gain in the copy',ha='center',fontsize=10,linespacing=1.6)
axes[2].set_title('D | Leave room to accelerate',weight='bold',color='#9333ea')
fig.suptitle('Same task and learner; a different one-time bonus (maximum +1)',fontsize=15)
fig.supxlabel('Schematic examples. Each variant adds its own bonus to A; bonuses are not accumulated across variants.',fontsize=10)
fig.savefig(ROOT/'figures'/'reward_concepts.png',dpi=180); plt.close(fig)

fig, ax = plt.subplots(figsize=(12,3.3),layout='constrained')
ax.set(xlim=(-1,15),ylim=(-2,3)); ax.axis('off')
arrow(ax,(0,0),(14.5,0))
for x,title,color in [(0,'Episode starts','#64748b'),(4,'Cross x = 630 m','#2563eb'),(7,'Merge completed','#0f766e'),(10,'2 s after merging','#9333ea'),(14,'Reach goal','#64748b')]:
    ax.plot([x,x],[-.2,.2],color=color,lw=2)
    ax.text(x,.5,title,ha='center',fontsize=10,color=color)
ax.annotate('',xy=(7,-.7),xytext=(4,-.7),arrowprops={'arrowstyle':'<->','color':'#2563eb','lw':2})
ax.text(5.5,-1.15,'Merge delay',ha='center',color='#2563eb')
ax.annotate('',xy=(10,1.7),xytext=(7,1.7),arrowprops={'arrowstyle':'<->','color':'#9333ea','lw':2})
ax.text(8.5,2.1,'Speed change & rear braking',ha='center',color='#9333ea')
ax.text(7,-1.85,'Goal time = episode start to goal. Failed episodes are counted separately.',ha='center',fontsize=11)
ax.set_title('What is measured in each evaluation episode? (schematic timeline)',fontsize=15)
fig.savefig(ROOT/'figures'/'evaluation_timeline.png',dpi=180); plt.close(fig)
fig, axes = plt.subplots(1,2,figsize=(11,4.2),sharey=True,layout='constrained')
columns = [f'vx_{k:+d}' for k in range(-4,5)]
for ax,density in zip(axes,('high','low')):
    for p,df in runs.items():
        valid=df.loc[df.density.eq(density),columns].dropna()
        ax.plot(np.arange(-2,2.1,.5),valid.mean(),marker='o',color=colors[p],label=f'{p} (n={len(valid)})')
    ax.axvline(0,color='#94a3b8',ls=':')
    ax.set_title(f'{density.capitalize()} density')
    ax.set_xlabel('Seconds from merge completion')
    ax.legend(frameon=False)
axes[0].set_ylabel('Mean longitudinal speed (m/s)')
fig.supxlabel('Only episodes with a complete -2 to +2 second observation window; descriptive, unpaired means.',fontsize=10)
fig.savefig(ROOT/'figures'/'speed_profiles.png',dpi=180);plt.close(fig)
