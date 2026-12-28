#!/usr/bin/env python3
"""hd_room.py: the first street with Leon, photographed at 4x with three looks of its backdrop: the console's, pass 1 alone, both passes;
then what the same 200 frames take, flat out, with and without the pack. Needs the pack folders work/hd-room and work/hd-room-p1 (re2_hdpack.py) and
build-release/mods/state.toml with HD Texture Packs on. Pictures of the game: logs/ only.
Start: PLAYER_VIDEO=1 tools/heavy_lock.sh re2-hdroom-route env DIR=build-release tools/run/route.sh hd_room.py 1"""
import os, runpy, shutil, sys, time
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
for name, pack in (('both', 'hd-room'), ('pass1', 'hd-room-p1'), ('native', None)):
    look(name, pack); r = ask('screenshot_hires', path=f'{OUT}/hd-{name}.png'); ask('step', frames=2, wait=True); time.sleep(2); say(name, r.get('width'), r.get('height'))
    print('HD', name, call('hd_textures').get('displayed_pictures'), flush=True)
# The cost: the very same 200 frames of the game, as fast as the computer can (PSX_FAST_FORWARD_SPEED), with and without the pack.
ask('turbo', enabled=1)
for _ in range(3):
    for name, pack in (('native', None), ('both', 'hd-room')):
        look(name, pack); t = time.time(); ask('step', frames=200, wait=True); d = time.time() - t
        print(f'COST {name}: 200 VBlanks in {d:.3f} s = {200 / d:.1f} a second', flush=True)
