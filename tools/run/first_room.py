#!/usr/bin/env python3
"""first_room.py: from the start of the program to the first room of a new game, then one step. Disc 1 (Leon) or 2 (Claire): DISC.
It waits on the memory: a part of the game counts as there when the RAM holds the code this disc has for it (NOTES.md, "Code").
Pictures in logs/shots."""
import glob, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import W, call, fail, frames, press, put, ram, reach, report, say, shot, u32, u8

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

# The title module's own state (the same addresses on both discs): 0x80194A60 the screen (2 = title menu), 0x80194A61 its step
# (1 = the menu is up and listens), 0x80194A66 the line chosen (0 load game, 1 new game, 2 options).
title = part('TITLE', 0x80190000, 0x80190090)
reach('menu', lambda: title() and u8(0x80194A60) == 2 and u8(0x80194A61) == 1, keys='START', limit=300)
frames(60); shot('title-menu')
for _ in range(4):
    if u8(0x80194A66) == 1: break
    press('DOWN')
if u8(0x80194A66) != 1: fail('the menu does not go to "new game"')
shot('new-game'); press('CROSS', after=60); shot('new-game-chosen')
# The game then asks "normal / facile", side by side; DIFFICULTY=easy answers "facile".
if os.environ.get('DIFFICULTY') == 'easy': press('RIGHT', after=20); shot('new-game-easy')
reach('stage1', part('STAGE1', 0x8011A000, 0x8011A004), keys='CROSS CROSS START', limit=300)
# The player's x, one word of the program's data: disc 2's program has it 0x68 lower. The street is played once UP moves it.
X = {'1': 0x800C6A34, '2': 0x800C69CC}[DISC]
for _ in range(60):                                # the movies and the narration come first
    frames(25); x0 = u32(X); put(1, 'UP'); frames(16); x1 = u32(X); put(1)
    if 0 < x0 < 60000 and 0 < x1 < 60000 and x1 != x0: break
else: fail('the player never moved in the first street')
say('control: x went from', x0, 'to', x1)
shot('walked')
report()
