#!/usr/bin/env python3
"""capture_bg.py: in the first street, keep what tells how the game puts a room's background on the screen: the GP0 packets of 6 VBlanks
(framework tool gpu_frame_capture.py), the whole video memory as logs/bg/vram.ppm and the uploads the texture-pack engine saw.
Needs the program of build.sh measure. What it writes holds game pictures: logs/ only, never committed.
Start: tools/heavy_lock.sh re2-route-bg env DIR=build-measure tools/run/route.sh capture_bg.py 1"""
import os, runpy, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import W, call, frames

runpy.run_path(f'{HERE}/first_room.py')
frames(100); OUT = f'{W}/logs/bg'; os.makedirs(OUT, exist_ok=True)
subprocess.run([sys.executable, f'{W}/psxrecomp/tools/gpu_frame_capture.py', '--port', '4381', '--frames', '6', '--tag', 'street', '--out', OUT], check=True)
rows = [bytearray() for _ in range(512)]
for ty in range(0, 512, 128):
    for tx in range(0, 1024, 128):
        h = bytes.fromhex(call('vram_peek', x=tx, y=ty, w=128, h=128)['hex'])
        for y in range(128):
            for x in range(128):
                p = h[(y * 128 + x) * 2] << 8 | h[(y * 128 + x) * 2 + 1]
                rows[ty + y] += bytes(((p >> s) & 31) * 255 // 31 for s in (0, 5, 10))
with open(f'{OUT}/vram.ppm', 'wb') as f: f.write(b'P6 1024 512 255\n' + b''.join(rows))
with open(f'{OUT}/uploads.txt', 'w') as f:
    for x, y in [(x, y) for y in (0, 128, 256, 384) for x in range(0, 1024, 64)]:
        print(x, y, call('hd_uploads', x=x, y=y).get('uploads'), file=f)
print('capture kept in logs/bg')
