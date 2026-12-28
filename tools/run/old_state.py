#!/usr/bin/env python3
"""old_state.py <slot> <room>: does this program load a state kept by an earlier version? A new game is started (first_room.py), the state of
<slot> is loaded, then the game must say <room> (disc 1: "200" is the police hall) and the player must walk.
Start: tools/heavy_lock.sh re2-state-route tools/run/run.sh build-release tools/run/old_state.py 11 200"""
import os, runpy, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
slot, want = int(sys.argv[1]), sys.argv[2]
from steps import call, fail, frames, put, ram, report, say, shot
X = runpy.run_path(f'{HERE}/first_room.py')['X']
def room(): b = ram(0x800CB620, 3); return f'{b[0] + 1}{b[2]:02X}'
def me(): x, y, z = struct.unpack('<iii', ram(X, 12)); return x, z
r = call('savestate', slot=slot, op='load'); say('load', r)
frames(200); at = me(); say('the game says room', room(), 'player at', at); shot(f'state-{slot}')
if room() != want: fail(f'the state of slot {slot} did not load: the game says room {room()}, not {want}')
for turn in range(20):                                # the state may sit in the room's entry scene: the pad is dead until it ends
    put(1, ('UP', 'DOWN', 'LEFT+UP')[turn % 3]); frames(40); put(1); frames(10)
    if me() != at: break
    frames(150)
else: fail('the player does not walk after the state was loaded')
say('control after', turn, 'waits')
say('walked to', me()); shot(f'state-{slot}-walked'); report()
