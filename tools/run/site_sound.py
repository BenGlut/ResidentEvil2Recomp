#!/usr/bin/env python3
"""site_sound.py <out.wav>: the save in the police hall is loaded from the memory card (load.py), then 30 s of the game's own sound (the
hall's music, footsteps as the player walks) are written as 44.1 kHz stereo. Needs a build that records sound (build.sh quick).
Start: tools/heavy_lock.sh re2-route-sound tools/run/run.sh build-quick tools/run/site_sound.py <out.wav>"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import call, fail, frames, put

OUT = os.path.abspath(sys.argv[1])
def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def tap(): return ask('audio_wav', path=OUT, tap=0, start=-1, count=1)['tap_total']

runpy.run_path(f'{HERE}/load.py', run_name='__main__')
frames(100); first = tap()
# 1500 pictures at 50 a second: standing, walking there and back, standing
for keys, n in (('', 200), ('DOWN', 60), ('', 120), ('UP', 120), ('', 200), ('LEFT', 30), ('UP', 110), ('', 160), ('RIGHT', 30), ('UP', 90), ('', 380)):
    put(1, keys); frames(n)
put(1); last = tap(); n = min(last - first, 30 * 44100)
ask('audio_wav', path=OUT, tap=0, start=str(last - n), count=str(n))
print(f'SOUND {n / 44100:.2f} s written; unknown dispatches {call("dispatch_stats").get("miss_total")}', flush=True)
