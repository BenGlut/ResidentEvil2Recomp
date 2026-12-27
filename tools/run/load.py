#!/usr/bin/env python3
"""load.py: after tour.py saved, in a new run of the program: title menu, "load game", the first save, and wait until the player stands
where tour.py left them (logs/saved-<disc>.txt); then walk a few steps. Buttons only, no engine state. Pictures in logs/shots.
Start: tools/heavy_lock.sh re2-route-load tools/run/route.sh load.py 1"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import W, fail, frames, pixels, press, put, ram, reach, report, say, shot, u8

DISC = os.environ.get('DISC', '1'); X = {'1': 0x800C6A34, '2': 0x800C69CC}[DISC]
room, sx, sz = open(f'{W}/logs/saved-{DISC}.txt').read().split(); sx, sz = int(sx), int(sz)
def there():
    x, y, z = struct.unpack('<iii', ram(X, 12)); return abs(x - sx) < 100 and abs(z - sz) < 100
reach('menu', lambda: u8(0x80194A60) == 2 and u8(0x80194A61) == 1, keys='START', limit=300)     # NOTES.md, "Code"
if there(): fail('the player stands at the saved place before anything was loaded: this run cannot tell')
frames(60); shot('title-menu')
if u8(0x80194A66) != 0: fail('the menu does not start on "load game"')
reach('loaded', there, keys='CROSS', limit=240)
for _ in range(40):                                # the room fades in after it is in memory
    frames(50); b = pixels(shot('look'))
    if sum(b) / len(b) > 25: break
else: fail('the room that was loaded never showed')
frames(100); shot(f'loaded-{room}')
if not there(): fail('the player left the saved place')
say('the save was loaded: room', room, 'at', sx, sz)
# And the game goes on: the player walks (back first: what was saved at is in front).
for keys in ('DOWN', 'UP', 'DOWN'):
    put(1, keys); frames(40); put(1); frames(10)
    if not there(): break
else: fail('the player does not walk after the load')
say('walked on to', struct.unpack('<iii', ram(X, 12))); shot(f'walked-on-{room}')
report()
