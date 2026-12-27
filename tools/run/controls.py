#!/usr/bin/env python3
"""controls.py: what each button does, as pictures, to write the controls down from what the game shows: the options screen of the title menu,
then a new game and every button in the first street. Pictures in logs/shots.
Start: tools/heavy_lock.sh re2-route-controls tools/run/route.sh controls.py 1"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import fail, frames, press, put, reach, report, say, shot, u8

reach('menu', lambda: u8(0x80194A60) == 2 and u8(0x80194A61) == 1, keys='START', limit=300)     # NOTES.md, "Code"
for _ in range(4):
    if u8(0x80194A66) == 2: break
    press('DOWN', after=20)
if u8(0x80194A66) != 2: fail('the options line was not reached')
press('CROSS', after=150); shot('options')
for i in range(3): press('CROSS', after=100); shot(f'options-{i}')
for i in range(4): press('CIRCLE' if i % 2 == 0 else 'TRIANGLE', after=100); shot(f'back-{i}')
g = runpy.run_path(f'{HERE}/first_room.py')                   # waits for the title again, then a new game
frames(100); shot('street')
for keys in ('TRIANGLE', 'CIRCLE', 'SELECT', 'START', 'R1', 'L1', 'R2', 'L2', 'SQUARE'):
    put(1, keys); frames(30); shot(f'held-{keys}'); put(1); frames(120); shot(f'after-{keys}')
    for _ in range(2): press(keys, after=80)                  # close what it opened, when it did
    shot(f'closed-{keys}')
report()
