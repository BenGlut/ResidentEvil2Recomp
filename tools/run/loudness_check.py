#!/usr/bin/env python3
"""loudness_check.py <folder of loudness.py>: is the room's music as loud as the console plays it? Adapted from the tool of the same name of
CrashBashRecomp, without numpy. The music is notes played by the sound chip. This plays the same notes again (key-on and key-off, pitch,
volume, envelope, samples from the sound memory) with a second, small model of the chip written from the public documentation (psx-spx),
without echo, and compares its level with what the game's 24 voices gave. Fails when the two are more than 1 dB apart."""
import json, math, sys, wave
from array import array
D = sys.argv[1]; s = json.load(open(f'{D}/state.json')); R = open(f'{D}/spu_ram.bin', 'rb').read(); N = 6 * 44100; HZ = 49.7505
def tap(n):
    w = wave.open(f'{D}/tap{n}.wav'); a = array('h', w.readframes(N)); return a[0::2], a[1::2]
F = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)]
def samples(at, want):                    # ADPCM blocks from the key-on address, with the loop
    out = []; h1 = h2 = 0; loop = at
    while len(out) < want:
        b = R[at:at + 16]
        if len(b) < 16: break
        sh, f, fl = b[0] & 15, min(b[0] >> 4 & 7, 4), b[1]
        if fl & 4: loop = at
        for x in b[2:]:
            for v in (x & 15, x >> 4):
                v = (v - 16 if v > 7 else v) << 12 >> min(sh, 12); v += (h1 * F[f][0] + h2 * F[f][1] + 32) >> 6; v = max(-32768, min(32767, v)); h2, h1 = h1, v; out.append(v)
        at += 16
        if fl & 1:
            if not fl & 2: break
            at = loop
    return out[:want]
def envelope(lo, hi, off, n):             # one level per sample; key-off after <off> samples
    e = [0] * n; lv = 0; st = 0; wait = 0
    for i in range(n):
        if i == off: st = 3; wait = 0
        e[i] = lv
        if wait > 0: wait -= 1; continue
        ex, down, sh, k = [(lo >> 15, 0, lo >> 10 & 31, 7 - (lo >> 8 & 3)), (1, 1, lo >> 4 & 15, -8),
                           (hi >> 15, hi >> 14 & 1, hi >> 8 & 31, (-8 + (hi >> 6 & 3)) if hi >> 14 & 1 else 7 - (hi >> 6 & 3)), (hi >> 5 & 1, 1, hi & 31, -8)][st]
        c = 1 << max(0, sh - 11); d = k << max(0, 11 - sh)
        if ex and not down and lv > 0x6000: c *= 4
        if ex and down: d = d * lv >> 15
        lv = max(0, min(0x7FFF, lv + d)); wait = c - 1
        if st == 0 and lv == 0x7FFF: st = 1
        elif st == 1 and lv <= ((lo & 15) + 1) * 0x800: st = 2
        elif st == 3 and lv == 0: break
    return e
ev = [e for e in s['events']['events'] if e['kind'] in ('KEYON', 'KEYOFF')]; end = s['voices'][1].get('frame') or max(e['frame'] for e in s['events']['events'])
mix = [[0.0] * N, [0.0] * N]; notes = 0
h = lambda e, k: int(e[k], 16); at_ = lambda e: int((e['frame'] - end) / HZ * 44100) + N
vol = lambda v: ((v & 0x7FFF) << 1 ^ 0x8000) / 32768 - 1 if not v & 0x8000 else 0
for i, e in enumerate(ev):
    if e['kind'] != 'KEYON': continue
    rest = [x for x in ev[i + 1:] if x['v'] == e['v']]
    stop = next((at_(x) for x in rest if x['kind'] == 'KEYON'), N); off = next((at_(x) for x in rest if x['kind'] == 'KEYOFF'), 1 << 30)
    a, z = at_(e), min(stop, N)
    if z <= 0 or z <= a: continue
    n = z - a; env = envelope(h(e, 'adsr_lo'), h(e, 'adsr_hi'), off - a, n); step = h(e, 'pitch') / 4096
    w = samples(h(e, 'addr'), int((n - 1) * step) + 2); m = len(w)
    if m < 2: continue
    k = max(0, -a); notes += 1; left, right = vol(h(e, 'vol_l')), vol(h(e, 'vol_r'))
    for j in range(k, n):
        if not env[j]: continue
        q = j * step; p = int(q)
        if p + 1 >= m: break
        y = (w[p] + (w[p + 1] - w[p]) * (q - p)) * env[j] / 32768
        mix[0][a + j] += y * left; mix[1][a + j] += y * right
def db(*channels):
    total = sum(sum(float(x) * x for x in c) for c in channels); n = sum(len(c) for c in channels)
    return 20 * math.log10(max(math.sqrt(total / n), 1) / 32768)
v, out, host = tap(3), tap(0), tap(2); mine, game = db(*mix), db(*v)
print(f'{notes} notes. The second model {mine:.1f} dB, the game\'s 24 voices {game:.1f} dB, after the main volume and echo {db(*out):.1f} dB, '
      f'to the speakers {db(*host):.1f} dB; peak {max(max(map(abs, c)) for c in host)}')
print('second by second (model, game):', [(round(db(*(c[i:i + 44100] for c in mix)), 1), round(db(*(c[i:i + 44100] for c in v)), 1)) for i in range(0, N, 44100)])
if game < -80: sys.exit('FAILED: the voices are silent: nothing was compared')
sys.exit(0 if abs(mine - game) < 1 and abs(db(*host) - db(*out)) < 1 else 'FAILED: more than 1 dB apart')
