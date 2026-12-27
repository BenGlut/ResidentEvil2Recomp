#!/usr/bin/env python3
"""loudness.py: keep the sound of a room with music for a comparison: the police hall, from the first save (run tour.py before), standing still.
6 seconds of what each stage gives (logs/sound/tap*.wav), the voices and the sound memory. Needs a quick build (a player build refuses the
recorder). Adapted from the tool of the same name of CrashBashRecomp.
Start: tools/heavy_lock.sh re2-route-loud tools/run/run.sh build-quick tools/run/loudness.py ; python3 tools/run/loudness_check.py logs/sound"""
import json, os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import W, call, fail, frames, say, shot
runpy.run_path(f'{HERE}/load.py')
D = f'{W}/logs/sound'; os.makedirs(D, exist_ok=True)
frames(400); shot('music-room'); v = [call('spu_voices')]
say(call('pause'))
v.append(call('spu_voices')); st = call('spu_status'); ev = call('spu_events', count=4096)
for t in (0, 2, 3):
    total = call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=0, count=1)['tap_total']
    say(t, call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=str(total - 6 * 44100), count=str(6 * 44100)))
mem = b''.join(bytes.fromhex(call('spu_ram', addr=a, len=4096)['hex']) for a in range(0, 0x80000, 4096)); open(f'{D}/spu_ram.bin', 'wb').write(mem)
v.append(call('spu_voices')); json.dump(dict(voices=v, status=st, events=ev), open(f'{D}/state.json', 'w'))
say('main', st['main_l'], st['main_r'], 'cd', st['cd_l'], 'sound memory', len(mem), 'events', len(ev.get('events', [])))
if not ev.get('events'): fail('no sound events kept: nothing to compare')
