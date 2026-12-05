"""Durable follow-up B+D five-seed study; completed A/B/D are reused as controls. No baseline files overwritten.
Start with comparison/launch_bd_study.py; resume only after inspecting failures.
Each job has unique output paths. Completed training requires 500k log + model.
"""
import csv,fcntl,json,os,subprocess,sys,time,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'comparison/bd_study';OUT.mkdir(exist_ok=True)
PY=str(ROOT/'.venv/bin/python')
VARIANTS=['BD'];SEEDS=[2,3,4,5,6]

def write_status(**kw):
 p=OUT/'status.tmp';p.write_text(json.dumps(dict(updated_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),**kw),indent=2));p.replace(OUT/'status.json')
def complete(progress,model):
 if not progress.exists() or not model.exists():return False
 rows=list(csv.DictReader(progress.open(),delimiter='\t'))
 return bool(rows) and float(rows[-1]['TotalEnvInteracts'])==500000

def run():
 lock=(OUT/'queue.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 env=dict(os.environ,PATH=str(ROOT/'.venv/bin')+os.pathsep+os.environ['PATH'],PYTHONPATH=str(ROOT)+os.pathsep+str(ROOT/'src/agent'),
  OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',WANDB_MODE='disabled',PYTHONWARNINGS='ignore',PYTHONUNBUFFERED='1',FI_TCP_IFACE='lo0',IN_MPI='1')
 jobs=[('BD',seed) for seed in SEEDS]
 manifest=dict(variants=VARIANTS,seeds=SEEDS,training_steps=500000,initial_random_steps=20000,mpi_workers=4,
  diagnostic_seeds=[5,404],holdout_seeds=[1005,1404],episodes_per_density=400,
  combination='r_BD = r_A + b_B + b_D; original weights unchanged',
  new_training_runs=5,controls='Completed A/B/D seeds 2-6 in comparison/reliability; not retrained',
  selection='Exploratory follow-up selected after inspecting all prior five-seed results; both traffic splits previously inspected',
  code_sha256={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['comparison/train_variant.py','comparison/evaluate_checkpoint.py','src/agent/sac_discrete_nstep.py','comparison/run_bd_study.py','comparison/report_bd_study.py']})
 mp=OUT/'manifest.json'
 if mp.exists():assert json.loads(mp.read_text())==manifest,'Manifest changed; use a new study directory.'
 else:mp.write_text(json.dumps(manifest,indent=2)+'\n')
 completed=[]
 for v,seed in jobs:
  job=f'{v}_s{seed}';existing=False;name=f'R5_{v}'
  model=ROOT/f'trained_models/Lagrangian_MPC_{v if existing else name}_{seed}.pt'
  progress=ROOT/f'data/Lagrangian_MPC/{v if existing else name}/{v if existing else name}_s{seed}/progress.txt'
  if not complete(progress,model):
   assert not existing,'Existing baseline is not complete'
   log=OUT/f'{job}_train.log'
   if log.exists() or progress.exists() or model.exists():raise RuntimeError(f'Partial training exists: {job}; refusing to overwrite')
   write_status(stage='training',variant=v,seed=seed,completed_jobs=completed,total_jobs=5,log=str(log))
   script='src/agent/sac_discrete_nstep.py' if v=='A' else 'comparison/train_variant.py'
   cmd=['mpirun','-np','4',PY,script,'--safe_check','--run_name',name,'--seed',str(seed),'--num_steps','500000','--save_every','25000']
   print('TRAIN',job,flush=True)
   with log.open('w') as f:result=subprocess.run(cmd,cwd=ROOT,env=dict(env,MERGE_VARIANT=v),stdout=f,stderr=subprocess.STDOUT)
   if not complete(progress,model):raise RuntimeError(f'Training incomplete {job}, exit={result.returncode}')
   if result.returncode and 'MPI_Finalize failed' not in log.read_text():raise RuntimeError(f'Unexpected training exit {result.returncode}: {job}')
  for split,start in [('diagnostic',5),('holdout',1005)]:
   output=OUT/f'{job}_{split}.csv'
   if output.exists():
    rows=list(csv.DictReader(output.open()))
    assert len(rows)==800 and {(r['density'],int(r['seed'])) for r in rows}=={(d,i) for d in ['high','low'] for i in range(start,start+400)},f'Partial evaluation {output}'
    continue
   write_status(stage='evaluation',variant=v,seed=seed,split=split,completed_jobs=completed,total_jobs=5)
   print('EVAL',job,split,flush=True)
   temp=output.with_suffix('.partial.csv')
   with (OUT/f'{job}_{split}.log').open('w') as f:
    subprocess.run([PY,'comparison/evaluate_checkpoint.py',str(model),str(temp),'--seed-start',str(start),'--workers','4'],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
   rows=list(csv.DictReader(temp.open()));assert len(rows)==800
   temp.replace(output)
  completed.append(job)
  subprocess.run([PY,'comparison/report_bd_study.py'],cwd=ROOT,env=env,check=True)
 write_status(stage='complete',completed_jobs=completed,total_jobs=5)
 print('ALL 5 BD MODEL EVALUATIONS COMPLETE',flush=True)

if __name__=='__main__':
 try:run()
 except Exception as e:
  old=json.loads((OUT/'status.json').read_text()) if (OUT/'status.json').exists() else {}
  old.update(stage='failed',error=repr(e));write_status(**{k:v for k,v in old.items() if k!='updated_at'});raise
