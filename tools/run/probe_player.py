#!/usr/bin/env python3
"""probe_player.py: in the first street, check where the player's position, direction and health are in memory: print them before and
after turning and walking. The layout tried: x (0x800C6A34 on disc 1) at +0x38 of the player, y +0x3C, z +0x40, direction +0x76, health
+0x156. Start: tools/heavy_lock.sh re2-route-probe tools/run/route.sh probe_player.py 1"""
import os, runpy, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import frames, put, ram, shot

X = runpy.run_path(f'{HERE}/first_room.py')['X']; P = X - 0x38
def state(label):
    b = ram(P, 0x160); x, y, z = struct.unpack_from('<iii', b, 0x38); rx, ry, rz = struct.unpack_from('<hhh', b, 0x74); hp = struct.unpack_from('<h', b, 0x156)[0]
    print(f'{label:12} x {x:7} y {y:6} z {z:7}  direction {rx} {ry} {rz}  health {hp}', flush=True)
frames(100); state('start'); shot('start')
for i in range(3): put(1, 'LEFT'); frames(20); put(1); frames(10); state('left 20')
for i in range(3): put(1, 'UP'); frames(30); put(1); frames(10); state('up 30')
put(1, 'RIGHT'); frames(40); put(1); frames(10); state('right 40')
put(1, 'UP+SQUARE'); frames(30); put(1); frames(10); state('run 30'); shot('after')
