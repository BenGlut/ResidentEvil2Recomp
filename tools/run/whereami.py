#!/usr/bin/env python3
"""whereami.py: which room file of the disc is in memory in the first street, and at which address: the collision data of every room
file is searched for in the whole memory. Start: tools/heavy_lock.sh re2-route-where tools/run/route.sh whereami.py 1"""
import os, runpy, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import frames, ram

g = runpy.run_path(f'{HERE}/first_room.py')
sys.argv = ['rooms', os.environ.get('DISC', '1')]; R = runpy.run_path(f'{HERE}/rooms.py')
frames(100); memory = ram(0x80000000, 0x200000); X = g['X']
print('player', struct.unpack_from('<iii', memory, X - 0x80000000))
for name, lba, size in R['folder'](f'PL{int(os.environ.get("DISC", "1")) - 1}', 'RDT'):
    d = R['sectors'](lba, size); at = struct.unpack_from('<I', d, 8 + 6 * 4)[0]; sig = d[at + 16:at + 112]
    i = memory.find(sig) if 0 < at < size - 112 and len(set(sig)) > 8 else -1
    if i >= 0: print(f'{name}: in memory, file starts at 0x{0x80000000 + i - at - 16:08X}')
