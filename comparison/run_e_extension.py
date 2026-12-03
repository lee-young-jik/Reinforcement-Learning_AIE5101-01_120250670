"""Run E after the existing D queue completes, then audit reversal metrics A-D.
Run with nohup .venv/bin/python -u comparison/run_e_extension.py.
An exclusive lock prevents accidental duplicate launch. No running ABCD files changed.
"""
import fcntl,os,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
lock=(ROOT/'comparison/E_queue.lock').open('w')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
python=str(ROOT/'.venv/bin/python')
env=dict(os.environ,PATH=str(ROOT/'.venv/bin')+os.pathsep+os.environ['PATH'],
 OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
 WANDB_MODE='disabled',PYTHONWARNINGS='ignore',PYTHONUNBUFFERED='1',FI_TCP_IFACE='lo0',IN_MPI='1',MERGE_VARIANT='E')
print('Waiting for D final checkpoint evaluation (800 rows).',flush=True)
while True:
    csv=ROOT/'comparison/D_training_shield.csv'
    if csv.exists() and sum(1 for _ in csv.open())==801:
        break
    time.sleep(30)
print('D evaluation complete. Starting E from scratch, seed 2, 500000 steps.',flush=True)
log=ROOT/'comparison/E.log'
# Never overwrite an existing E run automatically.
if log.exists(): raise RuntimeError('E.log already exists; inspect before restarting.')
with log.open('w') as f:
    result=subprocess.run(['mpirun','-np','4',python,'comparison/train_variant.py','--safe_check',
        '--run_name','E','--seed','2','--num_steps','500000','--save_every','25000'],env=env,stdout=f,stderr=subprocess.STDOUT)
if result.returncode:
    text=log.read_text()
    if 'MPI_Finalize failed' not in text or not __import__('re').search(r'TotalEnvInteracts\s*\|\s*5e\+05\s*\|',text):
        raise RuntimeError(f'E training failed with {result.returncode}')
with open('comparison/eval_E.log','w') as f:
    subprocess.run([python,'comparison/evaluate_checkpoint.py','trained_models/Lagrangian_MPC_E_2.pt',
        'comparison/E_training_shield.csv'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
for p in 'ABCD':
    print(f'Auditing {p} reversal events on all 800 scenes.',flush=True)
    with open(f'comparison/{p}_reversal_audit.log','w') as f:
        subprocess.run([python,'comparison/evaluate_checkpoint.py',f'trained_models/Lagrangian_MPC_{p}_2.pt',
            f'comparison/{p}_reversal_audit.csv'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
subprocess.run([python,'comparison/reversal_report.py'],check=True,env=env)
print('E and full A-E reversal comparison complete.',flush=True)
