#!/usr/bin/env python3
"""make_overlay_recipe.py [1|2] [--check]: write aot/overlays.json (disc 1, Leon) or aot/overlays-disc2.json (disc 2, Claire) from the disc in ISO/.
Addresses, sizes and hashes only, no game data. Two kinds of code are loaded after the program (NOTES.md, "Code"):
- COMMON/BIN/*.BIN: thirteen parts, each at a fixed address that the program's own table gives (TITLE, stages, memory card...);
- PL*/PLD/CDEMD*.EMS: the enemies. The program holds {sector, size} tables into these archives; a code member is built for one of two slots,
  0x80100000 or 0x8010D000. Which slot is read from the calls inside the member."""
import glob, hashlib, json, os, struct, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
N = 2 if '2' in sys.argv[1:] else 1
SERIAL, BOOT, PL = {1: ('SLES-00973', 'SLES_009.73', 'PL0'), 2: ('SLES-10973', 'SLES_109.73', 'PL1')}[N]
OUT = f'{ROOT}/aot/overlays{"-disc2" if N == 2 else ""}.json'
STATIC = f'generated{"-disc2" if N == 2 else ""}/overlays_static.c'
SLOTS = (0x80100000, 0x8010D000)
# name: (load address, entry that the program's table gives)
BINS = {'TITLE': (0x80190000, 0x80190090), 'DIEDEMO': (0x80190000, 0x8019008C), 'ENDING': (0x8011A000, 0x8011A0C4),
        'OPENING': (0x801BF218, 0x801BF2D8), 'MEM_CARD': (0x801BF218, 0x801BF498), 'CONFIG': (0x801BF218, 0x801BF278),
        **{f'STAGE{k}': (0x8011A000, 0x8011A004) for k in range(1, 8)}}
disc = open(glob.glob(f'{ROOT}/ISO/disc{N}/*(Track 1).bin')[0], 'rb'); sha = lambda b: hashlib.sha256(b).hexdigest()

def sectors(lba, size):
    out = b''
    for i in range((size + 2047) // 2048): disc.seek((lba + i) * 2352 + 24); out += disc.read(2048)
    return out[:size]

def listing():
    pvd = sectors(16, 2048); files = {}
    def walk(lba, size, path):
        data, i = sectors(lba, size), 0
        while i < len(data):
            n = data[i]
            if not n: i = (i // 2048 + 1) * 2048; continue
            e = data[i:i + n]; i += n; name = e[33:33 + e[32]].decode('latin1')
            if name in ('\0', '\1'): continue
            l, s = struct.unpack_from('<I4xI', e, 2); name = name.split(';')[0]
            if e[25] & 2: walk(l, s, path + name + '/')
            else: files[path + name] = (l, s)
    walk(*struct.unpack_from('<I4xI', pvd, 158), '')
    return files

def words(b): return struct.unpack(f'<{len(b) // 4}I', b[:len(b) // 4 * 4])
JR = 0x03E00008
def prologues(w): return {i * 4 for i, x in enumerate(w) if x >> 16 == 0x27BD and x & 0x8000}
def code_end(w): return max(i * 4 for i, x in enumerate(w) if x == JR) + 8

files = listing(); exe = sectors(*files[BOOT]); text = exe[0x800:]; tw = words(text)

def enemy_tables(ems):
    """Runs of {sector, size} pairs of the program that fit this archive and continue each other; a table belongs to the archive
    when every texture it lists (by its size) starts like a TIM there."""
    ok = lambda s, n: 0 < n <= 0x40000 and s * 2048 + n <= len(ems)
    pairs = {}
    for i in range(len(tw) - 3):
        s, n = tw[i], tw[i + 1]
        if ok(s, n) and ok(tw[i + 2], tw[i + 3]) and tw[i + 2] == s + (n + 2047) // 2048:
            pairs[i] = (s, n); pairs[i + 2] = (tw[i + 2], tw[i + 3])
    runs = []
    for i in sorted(pairs):
        if runs and i - runs[-1][-1] <= 10: runs[-1].append(i)
        else: runs.append([i])
    for r in runs:
        if len(r) <= 6: continue
        tims = [pairs[i] for i in r if pairs[i][1] in (0x10420, 0x20820, 0x8220)]
        if tims and all(ems[s * 2048:s * 2048 + 4] == b'\x10\0\0\0' for s, n in tims): yield [pairs[i] for i in r]

def enemy_code(ems):
    """(sector, size of the code, slot) of every member that is code built for a slot: its calls land on function starts there."""
    seen = set()
    for table in enemy_tables(ems):
        for s, n in table:
            if (s, n) in seen: continue
            seen.add((s, n)); w = words(ems[s * 2048:s * 2048 + n])
            if w[0] == 0x10 or sum(x == JR for x in w) < 3: continue
            pro = prologues(w); calls = {0x80000000 | ((x & 0x3FFFFFF) << 2) for x in w if x >> 26 == 3}
            score = {base: sum(t - base in pro for t in calls) for base in SLOTS}
            base = max(score, key=score.get)
            if score[base] and score[base] > score[SLOTS[1 - SLOTS.index(base)]]: yield s, code_end(w), base

# Addresses the program writes into its own tables of functions: an entry of a member when a function starts there.
given = set()
for i, x in enumerate(tw):
    if x >> 26 == 0x0F and (x & 0xFFFF) == 0x8010:
        r = (x >> 16) & 31
        for y in tw[i + 1:i + 6]:
            if y >> 26 == 9 and (y >> 21) & 31 == r: given.add(0x80100000 + ((y & 0xFFFF) - (0x10000 if y & 0x8000 else 0))); break

extents, members = [], {}
for name, (load, entry) in BINS.items():
    body = sectors(*files[f'COMMON/BIN/{name}.BIN']); w = words(body); size = code_end(w)
    assert entry - load < size and (entry - load) in prologues(w), f'{name}: no function at its entry'
    extents.append(dict(file=f'COMMON/BIN/{name}.BIN', file_offset='0x0', base='0x0', address='0x0', size=f'0x{size:X}',
                        sha256=sha(body[:size]), load_addr=f'0x{load:08X}', entries=[f'0x{entry:08X}']))
for path in sorted(p for p in files if p.startswith(f'{PL}/PLD/CDEMD') and p.endswith('.EMS')):
    ems = sectors(*files[path]); count = 0
    for s, size, base in enemy_code(ems):
        body = ems[s * 2048:s * 2048 + size]; key = (sha(body), base)
        if key in members: continue
        members[key] = True; count += 1
        pro = prologues(words(body))
        e = dict(file=path, file_offset=f'0x{s * 2048:X}', base=f'0x{s * 2048:X}', address=f'0x{s * 2048:X}', size=f'0x{size:X}', sha256=key[0], load_addr=f'0x{base:08X}')
        entries = [f'0x{a:08X}' for a in sorted(given) if base <= a < base + size and a - base in pro]
        if entries: e['entries'] = entries
        extents.append(e)
    print(f'{path}: {count} code parts')
table = next(i for i in range(len(tw) - 6) if tw[i:i + 6] == (0x80190000, 0x80190000, 0x8011A000, 0x801BF218, 0x801BF218, 0x801BF218))
whole = hashlib.sha256(); disc.seek(0)
while block := disc.read(1 << 22): whole.update(block)
recipe = {
    'schema': 'psxrecomp AOT methods v1', 'game_id': SERIAL,
    '_comment': [
        f'Resident Evil 2 PAL (France) disc {N} ({SERIAL}). Thirteen parts of COMMON/BIN at the addresses of the program\'s own table,',
        'and the enemy code of CDEMD*.EMS in its two slots. Listed up to the end of their code: data follows it.',
        'Written by tools/study/make_overlay_recipe.py.'],
    'disc_hashes': {'sha256': whole.hexdigest()},
    'static_output': STATIC, 'expected_records': len(extents),
    'checks': [dict(method='words', file=BOOT, file_offset='0x800', base='0x80010000',
                    values={f'0x{0x80010000 + 4 * k:08X}': f'0x{tw[k]:08X}' for k in range(table, table + 6)})],
    'images': [dict(method='fixed_address_extents', allow_missing=True, extents=extents)],
}
out = json.dumps(recipe, indent=1) + '\n'
if '--check' in sys.argv: sys.exit(0 if os.path.exists(OUT) and open(OUT).read() == out else f'{OUT} differs from the disc')
open(OUT, 'w').write(out); print(f'{OUT}: {len(extents)} parts')
