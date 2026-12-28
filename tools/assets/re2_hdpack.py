#!/usr/bin/env python3
"""re2_hdpack.py <disc 1 cue or bin> --out <pack folder> [--ai [folder]] [--only ROOM100,ROOM101]: the DualPass HD pictures of
Resident Evil 2, made from the player's own disc. So far the rooms' backdrops. Contains no game data; what it writes does."""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'study')]
import dualpass as d
import re2_bss
from psxfile import Disc

SIZE = re2_bss.W, re2_bss.H


def read(source, only, say):
    disc = Disc(source)
    wanted = only and only.upper().split(',')
    rooms = [(path, lba, size) for path, lba, size, kind in disc.files()
             if path.startswith('COMMON/BSS/') and path.endswith('.BSS') and (not wanted or path[11:-4] in wanted)]
    if not rooms: raise ValueError('This is not a disc of Resident Evil 2: it holds no room pictures.')
    arts, sheets, seen = [], {}, set()
    for n, (path, lba, size) in enumerate(rooms):
        say(.3 * n / len(rooms), 'Reading the disc')
        data = disc.read(lba, size)
        for camera in range(len(data) // re2_bss.SLOT):
            slot = data[camera * re2_bss.SLOT:(camera + 1) * re2_bss.SLOT]
            if slot in seen: continue
            seen.add(slot)
            px = re2_bss.decode(slot)
            if px is None: continue
            put = {(2, None): d.direct(*SIZE, [v or 0x8000 for v in px], arts)}
            for bit15 in (0, 0x8000):                       # which of the two the game asks of the chip is not known yet
                words = struct.pack('<%dH' % len(px), *[v | bit15 for v in px])
                sheets[zlib.crc32(words)] = dict(w=SIZE[0], h=SIZE[1], data=words, put=put)
    return arts, sheets


if __name__ == '__main__':
    d.run(d.Tool('Resident Evil 2', 're2_hdpack.py', 1, 're2-texture-replacements', read, __doc__,
                 only=('--only', 'rooms to make, for a test: ROOM100,ROOM101')))
