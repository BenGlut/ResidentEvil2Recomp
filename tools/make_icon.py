#!/usr/bin/env python3
"""make_icon.py: draws this project's own icon (a typewriter with a sheet of paper, under a street lamp's light) into assets/psxrecomp.png
and .ico, the names the build reads. Drawn here, shape by shape: no picture of the game is used. Needs nothing but Python.
Same way as the Myst project's."""
import os, struct, zlib

N = 1024
img = [bytearray(4 * N) for _ in range(N)]

def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def fill(points, colour, to=None):
    """Fill a polygon; with `to`, shade from colour at its top to `to` at its bottom."""
    top, bottom = min(y for _, y in points), max(y for _, y in points)
    for y in range(int(top), int(bottom)):
        xs = sorted(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])
                    if (y0 <= y + 0.5) != (y1 <= y + 0.5))
        c = bytes((*(mix(colour, to, (y - top) / (bottom - top)) if to else colour), 255))
        for a, b in zip(xs[::2], xs[1::2]):
            a, b = max(0, round(a)), min(N, round(b))
            img[y][4 * a:4 * b] = c * (b - a)

def rounded(radius):
    import math
    arc = lambda cx, cy, a0: [(cx + radius * math.cos(math.radians(a0 + k * 6)), cy + radius * math.sin(math.radians(a0 + k * 6))) for k in range(16)]
    r = radius
    return arc(r, r, 180) + arc(N - r, r, 270) + arc(N - r, N - r, 0) + arc(r, N - r, 90)

def disc(cx, cy, r, colour, to=None):
    import math
    fill([(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 6)], colour, to)

fill(rounded(200), (46, 20, 22), to=(14, 9, 11))
fill([(300, 130), (724, 130), (724, 520), (300, 520)], (240, 234, 216), to=(206, 196, 172))                      # the sheet
for k in range(5):                                                                                               # lines typed on it
    y = 196 + 62 * k
    fill([(352, y), (672 - (130 if k == 4 else 0), y), (672 - (130 if k == 4 else 0), y + 22), (352, y + 22)], (120, 108, 92))
fill([(196, 470), (828, 470), (828, 548), (196, 548)], (38, 40, 46), to=(20, 21, 26))                            # the carriage
disc(196, 509, 46, (150, 152, 160), to=(84, 86, 96)); disc(828, 509, 46, (150, 152, 160), to=(84, 86, 96))     # its knobs
fill([(228, 548), (796, 548), (900, 884), (124, 884)], (176, 36, 40), to=(104, 20, 26))                          # the body
fill([(262, 588), (762, 588), (846, 850), (178, 850)], (30, 22, 26), to=(18, 14, 18))                            # the key well
for row, (n, y, x0, step) in enumerate(((7, 640, 314, 66), (8, 718, 268, 70), (7, 796, 290, 74))):
    for k in range(n):
        disc(x0 + step * k, y, 27, (236, 230, 214), to=(176, 168, 150))

def png(size):
    k = N // size; rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            r = g = b = a = 0
            for j in range(k):
                p = img[y * k + j][4 * x * k:4 * (x + 1) * k]
                r += sum(p[0::4]); g += sum(p[1::4]); b += sum(p[2::4]); a += sum(p[3::4])
            row += bytes((r * 255 // a, g * 255 // a, b * 255 // a, a // (k * k))) if a else bytes(4)
        rows.append(bytes(row))
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b'')

assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
sizes = (16, 32, 64, 128, 256); parts = [png(s) for s in sizes]
with open(os.path.join(assets, 'psxrecomp.png'), 'wb') as f: f.write(parts[-1])
with open(os.path.join(assets, 'psxrecomp.ico'), 'wb') as f:
    f.write(struct.pack('<HHH', 0, 1, len(sizes))); at = 6 + 16 * len(sizes)
    for s, p in zip(sizes, parts):
        f.write(struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(p), at)); at += len(p)
    f.write(b''.join(parts))
print('assets/psxrecomp.png and .ico written')
