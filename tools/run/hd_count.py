#!/usr/bin/env python3
"""hd_count.py: how many of the game's draws are made with an HD picture, screen by screen (docs/hd-coverage.json). Each scene counts from
zero: the engine's counters are read before and after the same number of frames. Disc 1. Needs a build whose HD pack is made and turned on.
Pictures in logs/shots (never in a commit unless looked at first).
Start: PLAYER_VIDEO=1 DIR=<build folder> tools/run/route.sh hd_count.py 1"""
import glob, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import OUT, W, call, fail, frames, press, put, ram, reach, report, say, shot, u8, u32

_disc = open(glob.glob(f'{W}/ISO/disc1/*(Track 1).bin')[0], 'rb')

def sectors(lba, size):
    out = b''
    for i in range((size + 2047) // 2048): _disc.seek((lba + i) * 2352 + 24); out += _disc.read(2048)
    return out[:size]

def disc_file(*path):
    lba, size = struct.unpack_from('<I4xI', sectors(16, 2048), 158)
    for want in path:
        data, i = sectors(lba, size), 0
        while i < len(data):
            n = data[i]
            if not n: i = (i // 2048 + 1) * 2048; continue
            e = data[i:i + n]; i += n
            if e[33:33 + e[32]].decode('latin1').split(';')[0] == want: lba, size = struct.unpack_from('<I4xI', e, 2); break
        else: sys.exit(f'FAILED: no {"/".join(path)} on the disc')
    return sectors(lba, size)

def part(name, address, entry):
    code = disc_file('COMMON', 'BIN', f'{name}.BIN')[entry - address:entry - address + 0x400]
    return lambda: ram(entry, len(code)) == code

def count(name, n=90):
    keys = ('applied_draws', 'matched_draws', 'draw_queries')
    a = call('hd_textures'); frames(n); b = call('hd_textures')
    print(f'SCENE {name}: ' + ' '.join(f'{k}={b[k] - a[k]}' for k in keys), flush=True)
    shot(name.replace(' ', '-'))
    call('screenshot_hires', path=f'{OUT}/hires-{name.replace(" ", "-")}.png'); frames(2)

title = part('TITLE', 0x80190000, 0x80190090)      # the title module's state: see first_room.py
reach('menu', lambda: title() and u8(0x80194A60) == 2 and u8(0x80194A61) == 1, keys='START', limit=300)
i = call('hd_textures'); print('HD', {k: i.get(k) for k in ('root', 'active', 'replacement_count', 'diagnostic')}, flush=True)
if not i.get('replacement_count'): fail('no HD picture is loaded')
frames(60); count('title menu')
for _ in range(4):
    if u8(0x80194A66) == 1: break
    press('DOWN')
if u8(0x80194A66) != 1: fail('the menu does not go to "new game"')
press('CROSS', after=60); count('choice of the difficulty')
reach('stage1', part('STAGE1', 0x8011A000, 0x8011A004), keys='CROSS CROSS START', limit=300)
for _ in range(60):                                # the movies and the narration come first
    frames(25); x0 = u32(0x800C6A34); put(1, 'UP'); frames(16); x1 = u32(0x800C6A34); put(1)
    if 0 < x0 < 60000 and 0 < x1 < 60000 and x1 != x0: break
else: fail('the player never moved in the first street')
say('control: x went from', x0, 'to', x1)
frames(100); count('first street')
press('CIRCLE', after=120); count('status screen')
press('CIRCLE', after=120); count('first street after the status screen')
put(1, 'UP+SQUARE'); count('first street running', 150); put(1)
report()
