#!/usr/bin/env python3
"""re2_hdpack.py <disc 1 cue or bin> --out <pack folder> [--ai [folder]] [--only ROOM100,ROOM101]: the DualPass HD pictures of
Resident Evil 2, made from the player's own disc. So far the rooms: backdrops, the foreground pieces drawn over them, and the rooms' effects (fire, smoke, water).
Contains no game data; what it writes does.

A foreground piece (pole, sign, car) is a copy of a part of its backdrop, so its HD picture is cut out of the HD backdrop, with the
piece's own shape: no second upscaling, no joint. Every backdrop and piece is a PNG of COLOURS colours."""
import array, collections, functools, shutil, os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'study')]
import dualpass as d
import shrink
import re2_bss, re2_masks
from psxfile import Disc

W, H = re2_bss.W, re2_bss.H
PART = int(os.environ.get('RE2_HD_PART', 80))        # backdrops enlarged at a time
WORD = list(range(32769))    # one number object for each colour: a disc's backdrops are 100 million dots
COLOURS = 128                # colours of a backdrop's picture: about 500 MB a disc, against 800 with 256
FAR = 4.0                    # mean distance, in levels of 31, above which a piece is not a copy of its backdrop


def distance(a, b):
    return (abs((a & 31) - (b & 31)) + abs((a >> 5 & 31) - (b >> 5 & 31)) + abs((a >> 10 & 31) - (b >> 10 & 31))) / 3


def copied(px, piece, rect):
    """is this rectangle of the pieces a copy of the backdrop where it is drawn?"""
    w, h, image, colours = piece
    u, v, x, y, rw, rh = rect
    total = n = 0
    for j in range(max(0, -y), min(rh, H - y, h - v)):
        for i in range(max(0, -x), min(rw, W - x, w * 2 - u)):
            c = colours[image[(v + j) * w * 2 + u + i]]
            if c: total += distance(c, px[(y + j) * W + x + i]); n += 1
    return not n or total / n <= FAR


def cut_pieces(pieces, path):
    """the backdrop picture at path is finished: make it 256 colours, and cut its pieces out of it"""
    bw, bh, channels, data = d.read_png(path)
    if channels == 3: data = b''.join(data[i:i + 3] + b'\xff' for i in range(0, len(data), 3))
    palette, dots = fewer(data)
    drawn = [(i, c) for i, c in enumerate(palette) if c >> 24]
    write(path, bw, bh, palette, dots)
    empty, palette = len(palette), palette + [0]                   # the pieces' pictures: the same colours, and "not drawn"
    out = os.path.dirname(path)
    for name, (w, h, image, colours), rects in pieces:
        nearest = {}
        for c in set(colours):
            if not c: nearest[c] = empty; continue
            r, g, b = d.c16(c)[:3]
            nearest[c] = min(drawn, key=lambda e: ((e[1] & 255) - r) ** 2 + ((e[1] >> 8 & 255) - g) ** 2 + ((e[1] >> 16 & 255) - b) ** 2)[0]
        of = bytes(nearest[c] for c in colours)
        tw = w * 2; line = tw * 4; new = bytearray(line * h * 4)
        for y in range(h):                                        # where no piece is drawn: the disc's own dots
            r = b''.join(bytes((of[i],)) * 4 for i in image[y * tw:(y + 1) * tw])
            for k in range(4): new[(y * 4 + k) * line:(y * 4 + k + 1) * line] = r
        for u, v, x, y, rw, rh in rects:
            for j in range(max(0, -y), min(rh, H - y, h - v)):
                for i in range(max(0, -x), min(rw, W - x, tw - u)):
                    if not colours[image[(v + j) * tw + u + i]]: continue
                    for k in range(4):
                        a, b = ((v + j) * 4 + k) * line + (u + i) * 4, ((y + j) * 4 + k) * bw + (x + i) * 4
                        new[a:a + 4] = dots[b:b + 4]
        write(os.path.join(out, name), line, h * 4, palette, bytes(new))


def fewer(rgba):
    """an opaque picture -> (at most COLOURS colours as 32-bit RGBA, one byte a dot)"""
    view = memoryview(rgba).cast('I')
    count = collections.Counter(view)
    palette, where = [], {}
    for box in shrink.cut([[c & 255, c >> 8 & 255, c >> 16 & 255, n, c] for c, n in count.items()], COLOURS):
        total = sum(c[3] for c in box)
        r, g, b = (int(sum(c[k] * c[3] for c in box) / total + .5) for k in range(3))
        for c in box: where[c[4]] = len(palette)
        palette.append(r | g << 8 | b << 16 | 255 << 24)
    return palette, bytes(map(where.__getitem__, view))


def effects(rdt):
    """the pictures of 16 or 256 colours that a room's file holds (its effects) -> (width in dots, height, dots as palette indices, palette)"""
    at = rdt.find(b'\x10\0\0\0')
    while at >= 0:
        if at + 20 < len(rdt):
            flags, length, _, _, n, rows = struct.unpack_from('<II4H', rdt, at + 4)
            p = at + 8 + length
            if flags in (8, 9) and length == 12 + n * rows * 2 and p + 12 < len(rdt):
                size, _, _, w, h = struct.unpack_from('<I4H', rdt, p)
                if size == 12 + w * h * 2 and 0 < w <= 128 and 0 < h <= 256 and p + size <= len(rdt):
                    data, count = rdt[p + 12:p + size], 16 if flags == 8 else 256
                    for i in range(n * rows // count):
                        yield data, w, h, flags & 1, struct.unpack_from('<%dH' % count, rdt, at + 20 + i * count * 2)
        at = rdt.find(b'\x10\0\0\0', at + 4)


def write(path, w, h, palette, dots):
    """a PNG of 256 colours"""
    chunk = lambda name, data: struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    colours = b''.join(struct.pack('<I', c)[:3] for c in palette)
    alphas = bytes(c >> 24 for c in palette).rstrip(b'\xff')
    lines = b''.join(b'\0' + dots[y * w:(y + 1) * w] for y in range(h))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0)) + chunk(b'PLTE', colours)
                + (chunk(b'tRNS', alphas) if alphas else b'') + chunk(b'IDAT', zlib.compress(lines, 9)) + chunk(b'IEND', b''))


def read(source, only, say):
    """what the disc holds -> (backdrops, pieces, effect drawings); made() turns a part of it into the pictures to enlarge"""
    disc = Disc(source)
    files = {path: (lba, size) for path, lba, size, kind in disc.files()}
    wanted = only and only.upper().split(',')
    rooms = sorted(p for p in files if p.startswith('COMMON/BSS/') and p.endswith('.BSS') and (not wanted or p[11:-4] in wanted))
    if not rooms: raise ValueError('This is not a disc of Resident Evil 2: it holds no room pictures.')
    backdrops, pieces, drawings, other = {}, {}, {}, 0            # pieces: name -> [backdrop, pieces' picture, rectangles]
    for n, path in enumerate(rooms):
        say(.3 * n / len(rooms), 'Reading the disc')
        data, room = disc.read(*files[path]), path[11:-4]         # ROOMsrr
        places = []
        for player in '01':
            rdt = 'PL%s/RDT/%s%s.RDT' % (path_player(files), room, player)
            if rdt not in files: continue
            content = disc.read(*files[rdt])
            places.append(re2_masks.places(content))
            for data_, w, h, mode, colours in effects(content):
                name = zlib.crc32(data_), colours
                if name not in drawings and any(colours): drawings[name] = (data_, w, h, mode)
        for camera in range(len(data) // re2_bss.SLOT):
            slot = data[camera * re2_bss.SLOT:(camera + 1) * re2_bss.SLOT]
            if not re2_bss.is_picture(slot): continue
            key = zlib.crc32(slot)
            if key not in backdrops:
                px = re2_bss.decode(slot)
                if px is None: continue
                backdrops[key] = array.array('H', px)     # 150 kB a picture instead of 3 MB
            px = backdrops[key]
            piece = re2_masks.picture(slot)
            if not piece: continue
            w, h, image, colours = piece
            name = '%08x-%08x.png' % (zlib.crc32(image), d.crc_words(colours))
            entry = pieces.setdefault(name, [key, piece, set()])
            for p in places:
                for rect in p.get(camera, ()):
                    if not copied(px, piece, rect): other += 1
                    elif entry[0] == key or copied(backdrops[entry[0]], piece, rect): entry[2].add(rect)
                    else: other += 1
    if other: print('%d places of pieces are not a copy of their backdrop: the disc\'s own dots are kept there' % other, file=sys.stderr)
    return backdrops, pieces, drawings


def made(keys, backdrops, pieces, drawings):
    """-> (arts, sheets) as dualpass wants them, for these backdrops and these effect drawings"""
    arts, sheets = [], {}
    for (crc, colours), (data, w, h, mode) in drawings.items():
        dots = data if mode else bytes(v for b in data for v in (b & 15, b >> 4))
        sheet = sheets.setdefault(crc, dict(w=w, h=h, data=data, put={}, finish=shrink.full))
        width = w * (2 if mode else 4)
        sheet['put'][mode, colours] = {(0, 0, width, h): len(arts)}
        arts.append(d.Art(width, h, dots, colours))
    for key in keys:
        px = backdrops[key]
        put = {(2, None): d.direct(W, H, [WORD[v or 0x8000] for v in px], arts)}
        mine = [(name, piece, sorted(rects)) for name, (back, piece, rects) in pieces.items() if back == key and rects]
        words = px.tobytes()                                        # as the game asks them of the chip: bit 15 clear
        sheets[zlib.crc32(words)] = dict(w=W, h=H, data=words, put=put, finish=functools.partial(cut_pieces, mine))
    return arts, sheets


class Step(d.Report):
    """the shared tool's progress, one part of the disc after the other"""
    share, which = (0, 1), None
    def __call__(self, part, text, first=False):
        low, high = self.share
        d.Report.__call__(self, low + part * (high - low), '%s (part %d of %d)' % (text, *self.which) if self.which else text, first)


def in_parts(build):
    """dualpass.build for PART backdrops at a time: a whole disc at once held every enlarged picture in memory (13 GB)"""
    def parts(tool, a, say, tmp, pool):
        say.__class__ = Step
        try: backdrops, pieces, drawings = read(a.source, a.only, say)
        except (OSError, ValueError, struct.error) as e: sys.exit(str(e))
        keys, new, done = list(backdrops), os.path.join(tmp, 'new'), os.path.join(tmp, 'done'); os.makedirs(done)
        cut = [keys[i:i + PART] for i in range(0, len(keys), PART)]
        passes, notes, again = 2 if a.ai else 1, [], False
        for k, part in enumerate(cut):
            say.share, say.which = (.1 + .87 * k / len(cut), .1 + .87 * (k + 1) / len(cut)), (k + 1, len(cut))
            tool.read = lambda *_: made(part, backdrops, pieces, drawings if k == 0 else {})
            got, why, later = build(tool, a, say, tmp, pool)
            if not got: return 0, why, later
            for f in os.listdir(new): os.replace(os.path.join(new, f), os.path.join(done, f))
            for f in ('new', 'src', 'ask-0', 'ask-1'): shutil.rmtree(os.path.join(tmp, f), ignore_errors=True)
            if why and why not in notes: notes.append(why)
            if got < passes: passes, again = got, later
            if got == 1: a.ai = None                        # a card that failed is not asked again
        say.share, say.which = (0, 1), None
        os.rename(done, new)
        return passes, ' '.join(notes) or None, again
    return parts


def path_player(files):
    """the folder of this disc's rooms: PL0 (Leon first) or PL1 (Claire first)"""
    return '0' if any(p.startswith('PL0/RDT/') for p in files) else '1'


def at_once():
    """the engine decodes this pack's pictures when the game loads them: a backdrop never shows the disc's picture first"""
    ini = os.path.join(sys.argv[sys.argv.index('--out') + 1], 'Hashes.ini') if '--out' in sys.argv[:-1] else ''
    if os.path.isfile(ini):
        with open(ini, 'r+') as f:
            if 'decode = at once' not in f.read(): f.write('decode = at once\n')


if __name__ == '__main__':
    d.build = in_parts(d.build)
    d.run(d.Tool('Resident Evil 2', 're2_hdpack.py', 3, 're2-texture-replacements', None, __doc__,
                 only=('--only', 'rooms to make, for a test: ROOM100,ROOM101')))
    at_once()
