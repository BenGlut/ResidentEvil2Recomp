#!/usr/bin/env python3
"""hd_film.py <folder> <scene> look | take <first> <pictures>: the HD film of one scene, "street" (a new game, the first street, running to
the gun shop) or "hall" (the police hall, from the save on the memory card: run tour.py before, its card in saves-test).
look: finds the buttons by steering once, keeps them (<folder>/<scene>/script.json) with a save state at their start (slot 5 street, 6 hall),
photographs the start with each dithering setting, HD on and off, and one picture in 25 of the walk (<folder>/<scene>/look).
take: from that save state, the same buttons: hd/ (HD Textures on, DITHER=0|1|2, default 1: the game does not ask for dithering in these scenes) and original/ (off, dithering on), one picture for
every picture the console would show (50 a second), from picture <first>; then 30 s of the game's sound from the first filmed picture.
Start: PLAYER_VIDEO=1 PSX_X_DEBUG_PAUSE=1 tools/heavy_lock.sh re2-film tools/run/run.sh build-quick tools/run/hd_film.py work/film street look
Needs a build that records sound (build.sh quick) with the HD pack made and turned on."""
import json, math, os, runpy, struct, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import W, call, fail, frames, put, ram, say

OUT = os.path.abspath(sys.argv[1]); SCENE = sys.argv[2]; WHAT = sys.argv[3]
D = f'{OUT}/{SCENE}'; os.makedirs(D, exist_ok=True)
P = {'1': 0x800C6A34, '2': 0x800C69CC}[os.environ.get('DISC', '1')] - 0x38
SLOT = {'street': 5, 'hall': 6}[SCENE]
# The places run or walked through (tour.py's points): the hall's from the typewriter back towards the door Leon came in by.
ROUTE = {'street': [(11500, -1850), (1600, -1200), (-8250, -1200), (-12850, -2700), (-16150, -2950), (-16800, -6100), (-17130, -10100)],
         'hall': [(-10000, -1000), (-9000, -1500), (-7750, -2750), (-6500, -4000), (-6250, -5500), (-5000, -7750), (-5000, -9500),
                  (-7500, -11750), (-9800, -13000), (-13700, -13000), (-13700, -20000)]}[SCENE]
RUN = '+SQUARE' if SCENE == 'street' else ''
LENGTH = 750                                        # pictures of the walk: 15 s

def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def state(op):
    put(1)                                          # buttons still held from a replay would play during the load
    ask('savestate', slot=SLOT, op=op); ask('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)
def step(n): ask('step', frames=n, wait=True)
def me():
    x, y, z = struct.unpack('<iii', ram(P + 0x38, 12))
    return x, z, struct.unpack('<h', ram(P + 0x76, 2))[0] % 4096
def shot(path): ask('screenshot_hires', path=path)
def hd(on, dither):
    ask('hd_textures', replacements=1 if on else 0); ask('dithering', mode=dither)
def draws(): i = call('hd_textures'); return i.get('applied_draws', 0), i.get('draw_queries', 0)

runpy.run_path(f'{HERE}/load.py' if SCENE == 'hall' else f'{HERE}/first_room.py', run_name='__main__')
frames(100)
info = call('hd_textures'); print('HD', {k: info.get(k) for k in ('active', 'replacement_count', 'diagnostic')}, flush=True)
if not info.get('replacement_count'): fail('no HD picture is loaded')
r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')

def play(script, each=None, first=0, count=None):
    """the script's buttons from where the game is; each(n) after picture n of the range is shown"""
    n = 0
    for keys, k in script:
        put(1, keys)
        if each is None: step(k); n += k; continue
        for _ in range(k):
            step(1)
            if first <= n < first + count: each(n - first)
            n += 1
    return n

if WHAT == 'look':
    hd(True, 1); step(10); state('save')
    for name, on, dither in (('hd-on', True, 1), ('hd-off', True, 0), ('hd-fine', True, 2), ('original', False, 1)):
        hd(on, dither); state('load'); step(12); shot(f'{D}/dither-{name}.png')
    hd(True, 0); state('load')
    script, n, k = [], 0, 0                          # steer once, and keep what was pressed
    while n < LENGTH:
        x, z, a = me()
        while k < len(ROUTE) - 1 and math.hypot(ROUTE[k][0] - x, ROUTE[k][1] - z) < 900: k += 1
        tx, tz = ROUTE[k]; want = int(math.atan2(-(tz - z), tx - x) * 4096 / (2 * math.pi)) % 4096; d = (want - a + 2048) % 4096 - 2048
        if abs(d) > 450: keys, j = 'LEFT' if d < 0 else 'RIGHT', min(25, abs(d) // 36)
        else: keys, j = 'UP' + RUN + ('' if abs(d) < 90 else '+LEFT' if d < 0 else '+RIGHT'), 9
        put(1, keys); step(j); script.append((keys, j)); n += j
    put(1); say('steered to', me()[:2], 'point', k)
    json.dump(script, open(f'{D}/script.json', 'w'))
    os.makedirs(f'{D}/look', exist_ok=True); state('load')
    n = 0
    for keys, j in script:
        put(1, keys)
        for _ in range(j):
            step(1); n += 1
            if n % 25 == 0: shot(f'{D}/look/f{n:04d}.png')
    put(1); say('look: end at', me()[:2])
else:
    first, count = int(sys.argv[4]), int(sys.argv[5]); dither = int(os.environ.get('DITHER', '1'))
    script = json.load(open(f'{D}/script.json')); ends = {}
    for name, on, mode in (('hd', True, dither), ('original', False, 1)):
        os.makedirs(f'{D}/{name}', exist_ok=True); hd(on, mode); state('load'); a = draws()
        play(script, lambda n, name=name: shot(f'{D}/{name}/f{n:04d}.png'), first, count); put(1); ends[name] = me()[:2]
        b = draws(); say(name, 'end at', ends[name], 'HD draws', b[0] - a[0], 'of', b[1] - a[1])
    for mode in (0, 1, 2):                           # the three dithering settings at a late picture, another camera
        hd(True, mode); state('load')
        play(script, lambda n, mode=mode: shot(f'{D}/dither-late-{mode}.png'), 600, 1)
    print('dithering late: 0, 1, 2 the same picture:', len({open(f'{D}/dither-late-{m}.png', 'rb').read() for m in (0, 1, 2)}) == 1, flush=True)
    hd(True, dither); state('load')                  # the sound: the same buttons at a stretch, then 30 s in all from the first picture
    def tap(): return ask('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
    keys_at, n = [], 0
    for keys, j in script:                           # cut the script where the first picture is
        if n < first < n + j: keys_at += [(keys, first - n), (keys, n + j - first)]
        else: keys_at.append((keys, j))
        n += j
    n = 0; start = None
    for keys, j in keys_at:
        if n == first: start = tap()
        put(1, keys); step(j); n += j
    ends['sound'] = me()[:2]; put(1); left = first + 1500 - n
    if left > 0: step(left)
    end = tap(); samples = min(end - start, 30 * 44100)
    ask('audio_wav', path=f'{D}/sound.wav', tap=0, start=str(start), count=str(samples))
    miss = call('dispatch_stats').get('miss_total')
    print(f'SOUND {samples / 44100:.2f} s; ends {ends}; same place {len({tuple(v) for v in ends.values()}) == 1}; unknown dispatches {miss}', flush=True)
    if miss != 0: fail('code was called that nobody translated')
    if len({tuple(v) for v in ends.values()}) != 1: fail('the replays did not end at the same place')
print('FILM OK', flush=True)
