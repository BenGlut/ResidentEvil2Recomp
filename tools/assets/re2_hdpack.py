#!/usr/bin/env python3
"""re2_hdpack.py <disc 1 cue or bin> --out <pack folder> [--ai [folder]] [--only ROOM100,ROOM101]: the DualPass HD pictures of
Resident Evil 2, made from the player's own disc: rooms, their foreground pieces and effects, plus default Leon and W02 on disc 1.
Claire and disc 2 keep their room-only coverage. Leon/W02 were validated with nearest filtering.
Contains no game data; what it writes does.

A foreground piece (pole, sign, car) is a copy of a part of its backdrop, so its HD picture is cut out of the HD backdrop, with the
piece's own shape: no second upscaling, no joint. A backdrop and its pieces are PNGs of COLOURS colours, or of all their colours when
so few would turn a small coloured object grey."""
import array, bisect, collections, functools, math, shutil, os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'study')]
import dualpass as d
import shrink
import re2_bss, re2_masks
import re2_model_hdpack
from colours_kept import chroma
from psxfile import Disc

W, H = re2_bss.W, re2_bss.H
VERSION = 5                  # invalidate room-only packs, including launcher cache
PART = int(os.environ.get('RE2_HD_PART', 80))        # backdrops enlarged at a time
WORD = list(range(32769))    # one number object for each colour: a disc's backdrops are 100 million dots
COLOURS = 255                # colours of a backdrop's picture; one entry more is left for "not drawn" in its pieces
LOST = 5.0                   # see lost(): above it the COLOURS colours are not enough and the picture keeps all of its own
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


def cut_pieces(pieces, words, path):
    """the backdrop picture at path is finished: reduce it to COLOURS colours if the disc's dots (words) keep theirs that way, and cut its
    pieces out of it"""
    bw, bh, channels, data = d.read_png(path)
    if channels == 3: data = b''.join(data[i:i + 3] + b'\xff' for i in range(0, len(data), 3))
    palette, dots = reduced(data)
    if lost(palette, dots, bw, words) <= LOST:
        write(path, bw, bh, palette, dots)
        drawn = [(i, c) for i, c in enumerate(palette) if c >> 24]
        empty, palette = bytes((len(palette),)), palette + [0]     # the pieces' pictures: the same colours, and "not drawn"
        size, source = 1, dots                                     # bytes a dot
        def dot(c):                                                # one of the disc's colours, as the pieces' pictures hold it
            r, g, b = d.c16(c)[:3]
            return bytes((min(drawn, key=lambda e: ((e[1] & 255) - r) ** 2 + ((e[1] >> 8 & 255) - g) ** 2 + ((e[1] >> 16 & 255) - b) ** 2)[0],))
        save = lambda p, w, h, new: write(p, w, h, palette, new)
    else:
        write_all(path, bw, bh, data, False)
        size, source, empty, dot = 4, data, bytes(4), d.c16
        save = lambda p, w, h, new: write_all(p, w, h, new, True)
    out = os.path.dirname(path)
    for name, (w, h, image, colours), rects in pieces:
        of = {c: dot(c) if c else empty for c in set(colours)}
        of = [of[c] for c in colours]
        tw = w * 2; line = tw * 4 * size; new = bytearray(line * h * 4)
        for y in range(h):                                        # where no piece is drawn: the disc's own dots
            r = b''.join(of[i] * 4 for i in image[y * tw:(y + 1) * tw])
            for k in range(4): new[(y * 4 + k) * line:(y * 4 + k + 1) * line] = r
        for u, v, x, y, rw, rh in rects:
            for j in range(max(0, -y), min(rh, H - y, h - v)):
                for i in range(max(0, -x), min(rw, W - x, tw - u)):
                    if not colours[image[(v + j) * tw + u + i]]: continue
                    for k in range(4):
                        a, b = ((v + j) * 4 + k) * line + (u + i) * 4 * size, (((y + j) * 4 + k) * bw + (x + i) * 4) * size
                        new[a:a + 4 * size] = source[b:b + 4 * size]
        save(os.path.join(out, name), tw * 4, h * 4, bytes(new))


def reduced(rgba):
    """an opaque picture -> (at most COLOURS colours as 32-bit RGBA, one byte a dot). Colour counts twice as much as brightness, so that
    a small coloured object on a dark backdrop gets entries of its own: the box with the largest summed error is split, then every entry
    moves to the mean of the dots it serves. Measured with colours_kept.py"""
    view = memoryview(rgba).cast('I')
    cells = {}                                                    # colours 4 apart count as one
    for c, n in collections.Counter(view).items():
        e = cells.get(c & 0x00FCFCFC)
        if e is None: e = cells[c & 0x00FCFCFC] = [0, 0, 0, 0, []]
        e[0] += (c & 255) * n; e[1] += (c >> 8 & 255) * n; e[2] += (c >> 16 & 255) * n; e[3] += n; e[4].append(c)
    cells = list(cells.values())
    points = []                                                   # (brightness, two colour axes counted twice, dots)
    for e in cells:
        r, g, b = e[0] / e[3], e[1] / e[3], e[2] / e[3]
        u, v = chroma(r, g, b)
        points.append((0.299 * r + 0.587 * g + 0.114 * b, 2 * u, 2 * v, e[3]))

    def box(of):
        n = sum(points[j][3] for j in of)
        mean = [sum(points[j][k] * points[j][3] for j in of) / n for k in range(3)]
        spread = [sum(points[j][3] * (points[j][k] - mean[k]) ** 2 for j in of) for k in range(3)]
        axis = spread.index(max(spread))
        return (sum(spread) if len(of) > 1 else -1, axis, mean, of)

    boxes = [box(range(len(points)))]
    while len(boxes) < COLOURS:
        i = max(range(len(boxes)), key=lambda n: boxes[n][0])
        if boxes[i][0] <= 0: break
        _, axis, mean, of = boxes[i]
        low = [j for j in of if points[j][axis] <= mean[axis]]; high = [j for j in of if points[j][axis] > mean[axis]]
        if not low or not high:
            of = sorted(of, key=lambda j: points[j][axis]); low, high = of[:len(of) // 2], of[len(of) // 2:]
        boxes[i] = box(low); boxes.append(box(high))
    centres = [b[2] for b in boxes]
    where = nearest(points, centres)
    for _ in range(3):
        total = [[0.0, 0.0, 0.0, 0] for _ in centres]
        for p, at in zip(points, where):
            t = total[at]; n = p[3]
            t[0] += p[0] * n; t[1] += p[1] * n; t[2] += p[2] * n; t[3] += n
        centres = [(t[0] / t[3], t[1] / t[3], t[2] / t[3]) if t[3] else c for t, c in zip(total, centres)]
        where = nearest(points, centres)
    sums = [[0, 0, 0, 0] for _ in centres]
    for e, at in zip(cells, where):
        t = sums[at]
        for k in range(4): t[k] += e[k]
    palette, number = [], {}                                      # an entry that serves nothing is dropped
    for i, t in enumerate(sums):
        if not t[3]: continue
        number[i] = len(palette)
        r, g, b = (int(t[k] / t[3] + .5) for k in range(3))
        palette.append(r | g << 8 | b << 16 | 255 << 24)
    index = {}
    for e, at in zip(cells, where):
        for c in e[4]: index[c] = number[at]
    return palette, bytes(map(index.__getitem__, view))


def nearest(points, centres):
    """for each point the number of its nearest centre; the centres are walked outwards from the point's brightness, until that alone
    is further than the best one"""
    order = sorted(range(len(centres)), key=lambda i: centres[i][0])
    near = [centres[i] for i in order]; levels = [c[0] for c in near]; n = len(near); found = []
    for y, u, v, _ in points:
        up = bisect.bisect_left(levels, y); down = up - 1; best, at = math.inf, 0
        while down >= 0 or up < n:
            if up < n:
                cy, cu, cv = near[up]; far = (cy - y) * (cy - y)
                if far >= best: up = n
                else:
                    far += (cu - u) * (cu - u) + (cv - v) * (cv - v)
                    if far < best: best, at = far, up
                    up += 1
            if down >= 0:
                cy, cu, cv = near[down]; far = (cy - y) * (cy - y)
                if far >= best: down = -1
                else:
                    far += (cu - u) * (cu - u) + (cv - v) * (cv - v)
                    if far < best: best, at = far, down
                    down -= 1
        found.append(order[at])
    return found


def lost(palette, dots, width, words):
    """how far the reduced picture is from the disc's colours where it is furthest: the worst square of 8x8 of the disc's dots, its mean
    colour without its brightness (the "worst square" of colours_kept.py)"""
    f = width // W
    disc = [d.c16(v or 0x8000) for v in memoryview(words).cast('H')]
    rgb = [(c & 255, c >> 8 & 255, c >> 16 & 255) for c in palette]
    worst = 0.0
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            count = collections.Counter()
            for line in range(y * f, (y + 8) * f): count.update(dots[line * width + x * f:line * width + (x + 8) * f])
            mine = [sum(rgb[i][k] * n for i, n in count.items()) / (64 * f * f) for k in range(3)]
            theirs = [sum(disc[j * W + i][k] for j in range(y, y + 8) for i in range(x, x + 8)) / 64 for k in range(3)]
            worst = max(worst, math.dist(chroma(*mine), chroma(*theirs)))
    return worst


def write_all(path, w, h, rgba, see_through):
    """a PNG with all its colours (24 bits, or 32 with see_through), each line told as its difference from the one above"""
    size = 4 if see_through else 3
    chunk = lambda name, data: struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    lines, above = bytearray(), bytes(w * size)
    for y in range(h):
        line = bytearray(rgba[y * w * 4:(y + 1) * w * 4])
        if not see_through: del line[3::4]
        lines.append(2); lines += bytes((a - b) & 255 for a, b in zip(line, above)); above = line
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6 if see_through else 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(bytes(lines), 9)) + chunk(b'IEND', b''))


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
        sheets[zlib.crc32(words)] = dict(w=W, h=H, data=words, put=put, finish=functools.partial(cut_pieces, mine, words))
    return arts, sheets


class Step(d.Report):
    """the shared tool's progress, one part of the disc after the other"""
    share, which = (0, 1), None
    def __call__(self, part, text, first=False):
        low, high = self.share
        d.Report.__call__(self, low + part * (high - low), '%s (part %d of %d)' % (text, *self.which) if self.which else text, first)


def default_models(source, say):
    """Only disc 1's proven default Leon/W02 pair; never infer a Claire pairing."""
    disc = Disc(source)
    try:
        files = {path for path, *_ in disc.files()}
    finally:
        disc.f.close()
    if not any(path.startswith('PL0/RDT/') for path in files):
        return None
    return re2_model_hdpack.read(source, 'PL0/PLD/PL00.PLD+PL0/PLD/PL00W02.PLW', say)


def in_parts(build):
    """dualpass.build for PART backdrops at a time: a whole disc at once held every enlarged picture in memory (13 GB)"""
    def parts(tool, a, say, tmp, pool):
        say.__class__ = Step
        try: backdrops, pieces, drawings = read(a.source, a.only, say)
        except (OSError, ValueError, struct.error) as e: sys.exit(str(e))
        keys, new, done = list(backdrops), os.path.join(tmp, 'new'), os.path.join(tmp, 'done'); os.makedirs(done)
        cut = [keys[i:i + PART] for i in range(0, len(keys), PART)]
        try: models = default_models(a.source, say)
        except (OSError, ValueError, struct.error) as e: sys.exit(str(e))
        if models is not None: cut.append(None)
        passes, notes, again = 2 if a.ai else 1, [], False
        for k, part in enumerate(cut):
            say.share, say.which = (.1 + .87 * k / len(cut), .1 + .87 * (k + 1) / len(cut)), (k + 1, len(cut))
            tool.read = (lambda *_: models) if part is None else (lambda *_: made(part, backdrops, pieces, drawings if k == 0 else {}))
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
    d.run(d.Tool('Resident Evil 2', 're2_hdpack.py', VERSION, 're2-texture-replacements', None, __doc__,
                 only=('--only', 'rooms to make, for a test: ROOM100,ROOM101')))
    at_once()
