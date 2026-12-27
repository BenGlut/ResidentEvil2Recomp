#!/usr/bin/env python3
"""rooms.py [disc] [from-room]: the doors, items, item box spots and typewriters written in the room files of the disc (PL0/RDT for Leon, PL1 for
Claire), and the shortest chain of doors from a room to a typewriter. Room numbers as in the file names: 100 is ROOM1000.RDT (stage 1,
room 00). Read from the room's script: Door_aot_set (0x3B, 32 bytes) and Aot_set (0x2C, 20 bytes) whose kind is 9 (save) or 10 (item box).
The script is not decoded: a command is found by its bytes, so a line with odd numbers may be data that looks like one. A locked door
says which key it wants."""
import glob, os, struct, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DISC = sys.argv[1] if len(sys.argv) > 1 else '1'; START = sys.argv[2] if len(sys.argv) > 2 else '100'
disc = open(glob.glob(f'{W}/ISO/disc{DISC}/*(Track 1).bin')[0], 'rb')

def sectors(lba, size):
    out = b''
    for i in range((size + 2047) // 2048): disc.seek((lba + i) * 2352 + 24); out += disc.read(2048)
    return out[:size]
def listing(lba, size):
    data, i = sectors(lba, size), 0
    while i < len(data):
        n = data[i]
        if not n: i = (i // 2048 + 1) * 2048; continue
        e = data[i:i + n]; i += n
        yield e[33:33 + e[32]].decode('latin1').split(';')[0], *struct.unpack_from('<I4xI', e, 2)
def folder(*path):
    lba, size = struct.unpack_from('<I4xI', sectors(16, 2048), 158)
    for want in path: lba, size = next((l, s) for n, l, s in listing(lba, size) if n == want)
    return listing(lba, size)

def rooms():
    out = {}
    for name, lba, size in folder(f'PL{int(DISC) - 1}', 'RDT'):
        if not (name.startswith('ROOM') and name.endswith('.RDT')): continue
        room = name[4:7]; d = sectors(lba, size); doors, spots = [], []
        for i in range(8, len(d) - 32, 2):
            if d[i] == 0x3B and d[i + 2] == 1:
                x, z, w, h, nx, ny, nz, ndir = struct.unpack_from('<hhHHhhhh', d, i + 6); stage, rm = d[i + 22], d[i + 23]
                if stage < 7 and rm < 0x30 and 0 < w < 8000 and 0 < h < 8000 and d[i + 1] < 32:
                    doors.append(dict(to=f'{stage + 1}{rm:02X}', x=x + w // 2, z=z + h // 2, w=w, h=h, at=(nx, ny, nz, ndir), cut=d[i + 24], key=d[i + 29], floor=d[i + 4]))
            elif d[i] == 0x2C and d[i + 2] in (9, 10):
                x, z, w, h = struct.unpack_from('<hhHH', d, i + 6)
                if 0 < w < 8000 and 0 < h < 8000 and d[i + 1] < 32:
                    spots.append(dict(kind='typewriter' if d[i + 2] == 9 else 'item box', x=x + w // 2, z=z + h // 2, w=w, h=h))
            elif d[i] == 0x4E and d[i + 2] == 2:                       # Item_aot_set, 22 bytes: item and count behind the box
                x, z, w, h, item, count = struct.unpack_from('<hhHHHH', d, i + 6)
                if 0 < w < 8000 and 0 < h < 8000 and d[i + 1] < 32 and 0 < item < 128 and count < 256:
                    spots.append(dict(kind=f'item {item} x{count}', x=x + w // 2, z=z + h // 2, w=w, h=h))
        out[room] = (doors, spots)
    return out

def chain(all_rooms, start, goal):
    """Rooms from start to the first one for which goal(spots) is true: fewest doors."""
    seen = {start: [start]}; queue = [start]
    for r in queue:
        if r != start and goal(all_rooms[r][1]): return seen[r]
        for d in all_rooms.get(r, ([], []))[0]:
            if d['to'] in all_rooms and d['to'] not in seen: seen[d['to']] = seen[r] + [d['to']]; queue.append(d['to'])

if __name__ == '__main__':
    R = rooms()
    way = chain(R, START, lambda spots: any(s['kind'] == 'typewriter' for s in spots))
    print(f'disc {DISC}: {len(R)} room files; typewriters in', ' '.join(sorted(r for r, (_, s) in R.items() if any(x['kind'] == 'typewriter' for x in s))))
    print('fewest doors from', START, 'to a typewriter:', ' > '.join(way or ['none']))
    for r in way or [START]:
        doors, spots = R[r]
        print(f'room {r}:', '; '.join(f"door to {d['to']} at {d['x']},{d['z']} ({d['w']}x{d['h']}) key {d['key']}" for d in doors), '|',
              '; '.join(f"{s['kind']} at {s['x']},{s['z']}" for s in spots))
