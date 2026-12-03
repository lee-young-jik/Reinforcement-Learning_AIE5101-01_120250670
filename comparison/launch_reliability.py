"""Launch a persistent queue independent of the interactive tool session."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'comparison/reliability';out.mkdir(exist_ok=True)
pidfile=out/'queue.pid'
if pidfile.exists():
 try:os.kill(int(pidfile.read_text()),0)
 except ProcessLookupError:pass
 else:raise SystemExit('Queue process already exists; inspect status.json.')
with (out/'queue.log').open('a') as f:
 p=subprocess.Popen([str(ROOT/'.venv/bin/python'),'-u',str(ROOT/'comparison/run_reliability.py')],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
pidfile.write_text(str(p.pid)+'\n');print('Queue PID',p.pid)
