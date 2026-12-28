#!/usr/bin/env python3
"""hd_room.py: the first street with Leon, photographed at 4x with and without the HD pack; which of the pack's names the game really
loads; then what the same 200 frames take with and without the pack. Needs the pack folder work/hd-room (re2_hdpack.py) and
build-release/mods/state.toml with HD Texture Packs on. Pictures of the game: logs/ only.
Start: PLAYER_VIDEO=1 tools/heavy_lock.sh re2-hdroom-route env DIR=build-release tools/run/route.sh hd_room.py 1"""
import os, runpy, shutil, struct, sys, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import W, OUT, call, frames, say

PACK = f'{W}/build-release/mods/texture-packs/SLES-00973'

def use(name):
    shutil.rmtree(f'{PACK}/re2-texture-replacements', ignore_errors=True)
    shutil.copytree(f'{W}/work/{name}/re2-texture-replacements', f'{PACK}/re2-texture-replacements')
    print('pack', name, call('hd_textures', reload=1).get('replacement_count'), flush=True)

def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): sys.exit(f'FAILED: {cmd}: {r}')
    return r

def state(op):
    ask('savestate', slot=1, op=op); ask('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: sys.exit(f'FAILED: state {op} never happened')
        time.sleep(0.05)

def peek(x, y, n):
    """n words of video memory from (x, y)"""
    out = b''
    for at in range(0, n, 128):
        h = ask('vram_peek', x=x + at, y=y, w=min(128, n - at), h=1)['hex']
        out += struct.pack('<%dH' % (len(h) // 4), *[int(h[i:i + 4], 16) for i in range(0, len(h), 4)])
    return out

def loaded():
    """the pictures and palettes the game has in video memory, against the pack's names"""
    names = os.listdir(f'{PACK}/re2-texture-replacements')
    for x, y in ((0, 240), (0, 0), (320, 256), (960, 0), (896, 0), (896, 168), (960, 216), (832, 0)):
        for u in ask('hd_uploads', x=x, y=y).get('uploads', [])[:3]:
            print(f"UPLOAD {x},{y}: {u['hash']} {u['w']}x{u['h']} rect {u['rect']} in pack {u['in_pack']}: {[n for n in names if n.startswith(u['hash'])]}", flush=True)
    wanted = {n[9:17] for n in names if not n.endswith('-00000000.png')}
    at = {}
    for y in range(480, 512):
        row = peek(0, y, 1024)
        if '%08x' % zlib.crc32(row[:512]) in wanted: at.setdefault('%08x' % zlib.crc32(row[:512]), []).append((0, y))
        for x in range(0, 1024, 16):
            crc = '%08x' % zlib.crc32(row[x * 2:x * 2 + 32])
            if crc in wanted: at.setdefault(crc, []).append((x, y))
    for crc in sorted(wanted): print(f"PALETTE {crc}: at {at.get(crc, [])[:4]}", flush=True)

def look(name, pack):
    """the same moment every time: the pack is set, the state loaded, the same frames played"""
    if pack: use(pack); ask('hd_textures', replacements=1)
    else: ask('hd_textures', replacements=0)
    state('load'); ask('step', frames=40, wait=True)

runpy.run_path(f'{HERE}/first_room.py')
frames(100)
info = call('hd_textures'); print('HD', {k: info.get(k) for k in ('root', 'active', 'format', 'replacement_count', 'displayed_pictures', 'applied_draws', 'diagnostic')}, flush=True)
r = call('pause')
if not r.get('ok'): sys.exit(f'FAILED: no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
state('save')
for name, pack in (('both', 'hd-room'), ('native', None)):
    look(name, pack)
    if pack: loaded()
    r = ask('screenshot_hires', path=f'{OUT}/hd-{name}.png'); ask('step', frames=2, wait=True); time.sleep(2); say(name, r.get('width'), r.get('height'))
    d = call('hd_textures'); print('HD', name, {k: d.get(k) for k in ('displayed_pictures', 'applied_draws', 'matched_draws', 'draw_queries', 'replacement_count')}, flush=True)
# The cost: the very same 200 frames of the game, as fast as the computer can (PSX_FAST_FORWARD_SPEED), with and without the pack.
ask('turbo', enabled=1)
for _ in range(3):
    for name, pack in (('native', None), ('both', 'hd-room')):
        look(name, pack); t = time.time(); ask('step', frames=200, wait=True); d = time.time() - t
        print(f'COST {name}: 200 VBlanks in {d:.3f} s = {200 / d:.1f} a second', flush=True)
