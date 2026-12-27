#!/usr/bin/env python3
"""interp_list.py: the code the interpreter ran in the test runs (logs/interp-disc<n>.json, written by steps.report()), by module.
Nothing is started."""
import json, os
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# NOTES.md, "Code": where each part is loaded. Several parts share an address: the run cannot say which of them it was.
MODULES = ((0x0, 0x10000, 'console kernel in memory (BIOS)'), (0x10000, 0x100000, 'main program'),
           (0x100000, 0x10D000, 'enemy code, first slot'), (0x10D000, 0x11A000, 'enemy code, second slot'),
           (0x11A000, 0x190000, 'STAGE1 to 7 / ENDING'), (0x190000, 0x1BF218, 'TITLE / DIEDEMO'),
           (0x1BF218, 0x200000, 'OPENING / MEM_CARD / CONFIG'), (0x1FC00000, 0x1FC80000, 'BIOS'))
for disc in ('1', '2'):
    path = f'{W}/logs/interp-disc{disc}.json'
    if not os.path.exists(path): print(f'disc {disc}: no run kept'); continue
    rows = {int(pc, 16) & 0x1FFFFFFF: n for pc, n in json.load(open(path)).items()}
    print(f'disc {disc}: {len(rows)} addresses, {sum(rows.values())} instructions interpreted')
    for lo, hi, name in MODULES:
        mine = sorted(a for a in rows if lo <= a < hi)
        if mine: print(f'  {name}: {len(mine)} addresses, {sum(rows[a] for a in mine)} instructions, 0x{mine[0]:08X} to 0x{mine[-1]:08X}')
