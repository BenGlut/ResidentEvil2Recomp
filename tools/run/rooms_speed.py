#!/usr/bin/env python3
"""rooms_speed.py: speed and sound in every room of the way to the first save, 15 seconds each, from the state tour.py kept at the room's
door (run tour.py with CHAIN=1 before). Writes for each the room number the game gives, VBlanks a second, sound gaps and the sound the
device took, and keeps a picture. Fails on a wrong room number, under 49 VBlanks a second (the game is PAL: 50), a sound gap or unknown code.
Start: PLAYER_VIDEO=1 tools/heavy_lock.sh re2-gate tools/run/route.sh rooms_speed.py 1     (disc 1)"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import runpy
from steps import call, fail, frame, frames, pixels, ram, report, say, shot
runpy.run_path(f'{HERE}/first_room.py')

WAY = ['100', '101', '102', '118', '119', '11A', '11B', '103', '200']; BASE = 3; bad = []
def sound():
    a = call('audio_stats'); return a.get('out', {}).get('underruns', 0), a['taps'][0]['audible'], a['taps'][-1]['frames'] / 44100
for k, room in enumerate(WAY):
    say('state', call('savestate', slot=BASE + k, op='load')); frames(150)
    f0, s0, t0 = frame(), sound(), time.time(); time.sleep(15); f1, s1, t1 = frame(), sound(), time.time()
    b = ram(0x800CB620, 3); seen = f'{b[0] + 1}{b[2]:02X}'; p = shot(f'speed-{seen}'); light = sum(pixels(p)) / len(pixels(p))
    v = (f1 - f0) / (t1 - t0); gaps = s1[0] - s0[0]; taken = s1[2] - s0[2]; heard = (s1[1] - s0[1]) / 44100
    print(f'room {seen}: {v:5.2f} VBlanks a second, underruns {gaps}, sound taken by the device {taken:.1f} s of {t1 - t0:.1f}, heard {heard:.1f} s, '
          f'picture brightness {light:.0f}', flush=True)
    if seen != room: bad.append(f'room {seen} where {room} was expected')
    if v < 49: bad.append(f'{v:.1f} VBlanks a second in {room}')
    if gaps: bad.append(f'{gaps} sound underruns in {room}')
    if abs(taken / (t1 - t0) - 1) > 0.03: bad.append(f'the sound device took {taken:.1f} s of {t1 - t0:.1f} in {room}')
if call('dispatch_stats')['miss_total']: bad.append('unknown code')
report()
sys.exit('FAILED: ' + '; '.join(bad) if bad else 0)
