#!/usr/bin/env python3
"""first_room.py: from the start of the program to the first room of a new game, then a few steps. Disc 1 (Leon) or 2 (Claire): DISC.
It waits on the memory: a part of the game counts as there when the RAM holds the code this disc has for it (NOTES.md, "Code").
Pictures in logs/shots; the 2 MB of RAM before and after walking in logs/ram (stays on the computer, never in a commit)."""
import glob, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import W, call, fail, frames, press, put, ram, reach, report, say, shot

DISC = os.environ.get('DISC', '1')
_disc = open(glob.glob(f'{W}/ISO/disc{DISC}/*(Track 1).bin')[0], 'rb')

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
    """True while the RAM holds the first KB of code of this part of the game."""
    at = entry - address; code = disc_file('COMMON', 'BIN', f'{name}.BIN')[at:at + 0x400]
    return lambda: ram(entry, len(code)) == code

def keep(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/disc{DISC}-{name}.bin', 'wb') as f:
        for a in range(0, 0x200000, 0x1000): f.write(ram(0x80000000 + a, 0x1000))

reach('title', part('TITLE', 0x80190000, 0x80190090), limit=240)
frames(150); shot('title-screen')
reach('stage1', part('STAGE1', 0x8011A000, 0x8011A004), keys='CROSS CROSS START', limit=300)
for i in range(30):                                # the opening of the story, then the first room: one picture every two seconds
    frames(100); shot(f'room-{i:02d}')
    if i % 6 == 5: press('CROSS')                  # a message that waits
keep('before'); shot('before-walk')
put(1, 'UP'); frames(60); shot('walking'); put(1)
frames(30); shot('after-walk'); keep('after')
report()
