#!/usr/bin/env python3
"""film.py <folder> <take>: one take of the film, one picture for every picture the console would show (50 a second; f0000.png and up), its
sound (sound.wav) and take.txt, in <folder>/<take>. A take is (buttons played before, buttons filmed): what is filmed is played once picture by
picture, then again from the same save state at a stretch for the sound. Takes: street (a new game, the zombies of the first street), door
and face (from the state kept in front of the gun shop's door: run STOP_AT_DOOR=100 tour.py before, with the same program), hall (the
typewriter, after loading the first save: run tour.py before). Together under 500 pictures.
film.py <folder> join <take> <take>...: the takes end to end in <folder>: frames/, sound.wav, take.txt.
Start: IR=4x DIFFICULTY=easy PSX_X_DEBUG_PAUSE=1 tools/heavy_lock.sh re2-route-film tools/run/run.sh build-release tools/run/film.py work/film street"""
import glob, os, runpy, shutil, struct, sys, time, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

# (buttons held, pictures)
SHOTS = [('R1+CROSS', 8), ('R1', 42)]
TAKES = {
    'street': ([('', 50), ('R1', 50), *SHOTS, *SHOTS, ('R1+CROSS', 8), ('R1', 32)], [('R1', 10), *SHOTS, ('', 100), ('R1', 20)]),    # zombies close
    'door': ([('', 25), ('CROSS', 8), ('', 180)], [('', 130)]),                                                  # the gun shop's door opens
    'face': ([('CROSS', 8), ('', 472), ('UP', 80), ('', 50)], [('', 110)]),                                      # its owner: "Qui es-tu ?"
    'hall': ([('', 25), ('UP', 40), ('', 15)], [('CROSS', 8), ('', 62)]),                                        # the typewriter
}

OUT = os.path.abspath(sys.argv[1]); TAKE = sys.argv[2]
if TAKE == 'join':
    shutil.rmtree(f'{OUT}/frames', ignore_errors=True); os.makedirs(f'{OUT}/frames'); n = 0; sound = []; notes = []
    for t in sys.argv[3:]:
        for p in sorted(glob.glob(f'{OUT}/{t}/frames/f*.png')): os.link(p, f'{OUT}/frames/f{n:04d}.png'); n += 1
        w = wave.open(f'{OUT}/{t}/sound.wav'); params = w.getparams(); sound.append(w.readframes(w.getnframes())); w.close()
        notes.append(f'--- {t} ---\n' + open(f'{OUT}/{t}/take.txt').read())
    w = wave.open(f'{OUT}/sound.wav', 'wb'); w.setparams(params); w.writeframes(b''.join(sound)); w.close()
    open(f'{OUT}/take.txt', 'w').write(f'pictures: frames/f0000.png to f{n - 1:04d}.png, {n}, 50 a second ({n / 50:.1f} s); sound: sound.wav\n' + ''.join(notes))
    print(open(f'{OUT}/take.txt').read()); sys.exit()

from steps import W, call, fail, frames, pixels, press, put, ram, reach, report, say, shot, u8
D = f'{OUT}/{TAKE}'; shutil.rmtree(D, ignore_errors=True); os.makedirs(f'{D}/frames')
def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def state(op):
    ask('savestate', slot=2, op=op); ask('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)

if TAKE == 'hall':
    runpy.run_path(f'{HERE}/load.py')              # title, "load game", the first save, the room shows
else:
    runpy.run_path(f'{HERE}/first_room.py'); frames(100)
    if TAKE in ('door', 'face'): ask('savestate', slot=1, op='load'); frames(60)
r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
before, shown = TAKES[TAKE]
for keys, n in before: put(1, keys); ask('step', frames=n, wait=True)
state('save')
pictures = 0
for keys, n in shown:
    put(1, keys)
    for _ in range(n):
        ask('step', frames=1, wait=True); ask('screenshot_hires' if os.environ.get('IR') else 'screenshot_file', path=f'{D}/frames/f{pictures:04d}.png'); pictures += 1
    say(f'picture {pictures}: held {keys or "nothing"}')
def place(): return struct.unpack('<iii', ram({'1': 0x800C6A34, '2': 0x800C69CC}[os.environ.get('DISC', '1')], 12))
ended = place()
def tap(): return ask('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
state('load'); first = tap()
for keys, n in shown: put(1, keys); ask('step', frames=n, wait=True)
last = tap(); ask('audio_wav', path=f'{D}/sound.wav', tap=0, start=str(first), count=str(last - first))
miss = call('dispatch_stats').get('miss_total'); put(1)
open(f'{D}/take.txt', 'w').write(f'''Resident Evil 2 (France) disc {os.environ.get("DISC", "1")}, take "{TAKE}"
pictures: {pictures}, every picture the console would show, 50 a second
internal resolution: {os.environ.get('IR', 'native')}
sound: 44100 Hz stereo, {last - first} samples ({(last - first) / 44100:.2f} s), the same buttons played again from the same save state
played by a script, not a person, buttons only
second play ends at the same place: {"yes" if place() == ended else "no"}
unknown dispatches: {miss}
''')
print(open(f'{D}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
print('FILM OK')
