#!/usr/bin/env python3
"""blink.py: are the characters and the fire on every picture? A new game (first_room.py), then the first street walked with the buttons of
walk_street.json; while Leon runs, the engine keeps the next pictures the window draws, one after the other with none left out
(PSX_PRESENT_SHOT_BURST). 0.3.0 with HD Textures on showed every other picture without the characters: the same bare backdrop came back again
and again. So a picture counts as "back" when it is byte for byte one that was already shown before a different one: a running game never
shows that.
Start: PLAYER_VIDEO=1 PSX_PRESENT_SHOT_BURST=200 DIR=<build folder> tools/run/route.sh blink.py 1   (count in the output, pictures in logs/disc1/blink)"""
import glob, hashlib, json, os, runpy, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import steps
from steps import OUT, call, fail, frames, put, ram

wanted = int(os.environ.get('PSX_PRESENT_SHOT_BURST', 0))
if not wanted: fail('PSX_PRESENT_SHOT_BURST is missing')
steps.picture = lambda path: call('screenshot_file', path=path)   # with a burst set, a window picture would be a whole burst
runpy.run_path(f'{HERE}/first_room.py', run_name='__main__'); frames(100)
info = call('hd_textures'); print('HD', {k: info.get(k) for k in ('active', 'replacement_count')}, flush=True)
os.makedirs(f'{OUT}/walk', exist_ok=True); a = info.get('applied_draws', 0)
walk = [keys for keys, k in json.load(open(f'{HERE}/walk_street.json')) for _ in range(k)]     # one entry a VBlank

start = call('frame')['frame']; seq = held = None; places = []
while (n := call('frame')['frame'] - start) < len(walk):
    if walk[n] != held: held = walk[n]; put(1, held)
    if seq is None and n >= 150:                                           # Leon runs, the car park and the fire in view
        r = call('present_shot', path=f'{OUT}/walk/b')
        if not r.get('ok'): fail(f'present_shot: {r}')
        seq = r.get('seq'); places.append(ram(0x800C6A34, 12))
    elif len(places) == 1 and call('present_shot_seq').get('seq') != seq:
        places.append(ram(0x800C6A34, 12))
    time.sleep(0.004)
put(1); b = call('hd_textures').get('applied_draws', 0)
end = time.time() + 180
while call('present_shot_seq').get('seq') == seq:
    if time.time() > end: fail(f'the window did not draw {wanted} pictures')
    time.sleep(0.5)

files = sorted(glob.glob(f'{OUT}/walk/b_*.png'), key=lambda p: int(os.path.basename(p).split('_')[1]))   # b_<n>_r_f<flip>.png
if len(files) < wanted: fail(f'only {len(files)} pictures of {wanted}')
runs = []                                                                  # [picture, how many times in a row]
for p in files:
    h = hashlib.md5(open(p, 'rb').read()).hexdigest()
    if runs and runs[-1][0] == h: runs[-1][1] += 1
    else: runs.append([h, 1])
seen, back = set(), 0
for h, times in runs:
    if h in seen: back += times
    seen.add(h)
moved = len(places) > 1 and places[0] != places[1]
print(f'BLINK: {len(files)} pictures of the window in a row, {len(seen)} different, HD draws {b - a}, the player moved: {moved}; '
      f'pictures that came back after another one: {back}', flush=True)
if len(seen) < 20 or b <= a: fail('the walk did not show what was wanted')
