#!/usr/bin/env python3
"""hd_tour.py: tour.py (from the first street of a new game to the first typewriter) with the HD pack on, then how many of the draws of the
whole walk were made with an HD picture. Disc 1. Start: PLAYER_VIDEO=1 CHAIN=1 DIR=<build folder> tools/run/route.sh hd_tour.py 1"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import call

try: runpy.run_path(f'{HERE}/tour.py', run_name='__main__')
finally:
    i = call('hd_textures')
    print('SCENE walk to the first typewriter: ' + ' '.join(f'{k}={i.get(k)}' for k in ('applied_draws', 'matched_draws', 'draw_queries', 'replacement_count')), flush=True)
