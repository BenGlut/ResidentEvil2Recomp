#!/usr/bin/env python3
"""hd_claire.py: Claire's new game to the first street, then how many draws are made with an HD picture, and a picture at 4x. Run by
from_launcher.py with DISC=2 EXE=Resident_Evil_2_Claire, or by route.sh hd_claire.py 2."""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import OUT, call, frames

runpy.run_path(f'{HERE}/first_room.py', run_name='__main__')
frames(100)
keys = ('applied_draws', 'matched_draws', 'draw_queries')
a = call('hd_textures'); frames(90); b = call('hd_textures')
call('screenshot_hires', path=f'{OUT}/hires-claire-first-street.png'); frames(2)
print('HD', b.get('replacement_count'), 'SCENE first street (Claire): ' + ' '.join(f'{k}={b[k] - a[k]}' for k in keys), flush=True)
