#!/usr/bin/env python3
"""measure_street.py: first_room.py, then ten seconds of measure.py standing in the first street. Needs the program of `build.sh measure`:
DIR=build-measure tools/run/route.sh measure_street.py. The counted functions are in the program, at their disc's own addresses."""
import os, runpy, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(os.path.dirname(HERE)); DISC = os.environ.get('DISC', '1')
runpy.run_path(f'{HERE}/first_room.py', run_name='__main__')
pcs = {'1': dict(pad=0x80036BE0, drawotag=0x8008C488, putdispenv=0x8008C754, loadimage=0x8008C144, task_sleep=0x800312A4),
       '2': dict(pad=0x80036C10, drawotag=0x8008C46C, putdispenv=0x8008C738, loadimage=0x8008C128, task_sleep=0x800312D4)}[DISC]
subprocess.run([sys.executable, f'{HERE}/measure.py', '10', *(f'{k}=0x{v:08x}' for k, v in pcs.items())], check=True)
shutil.rmtree(f'{W}/logs/disc{DISC}/measure', ignore_errors=True); shutil.move(f'{W}/logs/measure', f'{W}/logs/disc{DISC}/measure')
