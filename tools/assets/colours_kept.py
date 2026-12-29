#!/usr/bin/env python3
"""colours_kept.py [--all] <HD> <original> [<HD> <original>]...: did enlarged pictures keep the originals' colours?

<HD> and <original> are two PNG pictures, or two folders: then every PNG of the HD folder that has a file of the same name in the folder of
originals is compared. Each HD picture is shrunk back to the original's size (each dot the mean of a square; the HD size must be a whole
multiple of the original's) and compared with it:

  distance   the mean distance of the dots in red, green and blue (0 = the same, 255 = one channel from nothing to full)
  chroma     the worst 1 % of the squares of 8x8 dots: how far the square's mean colour, without its brightness, is from the original's.
             A small coloured object that turns grey shows here and hardly in the distance.
  holes      only when not 0: the dots that are see-through in one picture and not in the other, in % (they are left out of the two figures)

One line a pair, then one for all pairs together, with their size on disk and as 4 bytes a dot in memory. With more than 12 pairs only the 10
worst are listed (by chroma); --all lists every one. A pair that cannot be compared is named and left out, and the exit code is 1.

PNG of up to 8 bits a channel (grey, colour, palette, with or without transparency), not interlaced. Python 3 alone, no library.
Enlarging moves the figures a little by itself: to judge a way of reducing colours, also measure the same pictures with no reduction."""
import math, multiprocessing, os, struct, sys, zlib

SQUARE = 8
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}


def read_png(path):
    """-> (width, height, bytes of red, green, blue, bytes of opacity or None when every dot is opaque)"""
    with open(path, 'rb') as f:
        data = f.read()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(path + ' is not a PNG')
    at, idat, palette, clear, head = 8, [], None, None, None
    while at + 8 <= len(data):
        n, kind = struct.unpack_from('>I4s', data, at)
        body = data[at + 8:at + 8 + n]
        if kind == b'IHDR':
            head = struct.unpack('>IIBBBBB', body)
        elif kind == b'PLTE':
            palette = body
        elif kind == b'tRNS':
            clear = body
        elif kind == b'IDAT':
            idat.append(body)
        at += 12 + n
    if head is None:
        raise ValueError(path + ' has no header')
    w, h, depth, colour, _, _, interlace = head
    if depth not in (1, 2, 4, 8) or colour not in CHANNELS or interlace or (depth != 8 and colour not in (0, 3)):
        raise ValueError(path + ': up to 8 bits a channel, not interlaced')
    step = CHANNELS[colour]
    line, raw = (w * step * depth + 7) // 8, zlib.decompress(b''.join(idat))
    out, above = bytearray(), bytearray(line)
    for y in range(h):
        kind = raw[y * (line + 1)]
        row = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        if kind == 1:
            for i in range(step, line):
                row[i] = (row[i] + row[i - step]) & 255
        elif kind == 2:
            row = bytearray((a + b) & 255 for a, b in zip(row, above))
        elif kind == 3:
            for i in range(line):
                row[i] = (row[i] + (((row[i - step] if i >= step else 0) + above[i]) >> 1)) & 255
        elif kind == 4:
            for i in range(line):
                a, c = (row[i - step], above[i - step]) if i >= step else (0, 0)
                b = above[i]
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        above = row
        if depth == 8:
            out += row
        else:
            per, mask = 8 // depth, (1 << depth) - 1
            out += bytes((row[x // per] >> (8 - depth * (x % per + 1))) & mask for x in range(w))
    alpha = None
    if colour == 3:
        if palette is None:
            raise ValueError(path + ' has no palette')
        entries = [palette[3 * i:3 * i + 3] for i in range(len(palette) // 3)]
        if clear:
            alpha = bytes(clear[v] if v < len(clear) else 255 for v in out)
        rgb = b''.join(map(entries.__getitem__, out))
    elif colour == 0:
        if clear:
            key = clear[1]
            alpha = bytes(0 if v == key else 255 for v in out)
        if depth != 8:
            scale = 255 // ((1 << depth) - 1)
            out = bytearray(v * scale for v in out)
        rgb = bytes(v for v in out for _ in range(3))
    elif colour == 4:
        rgb = bytes(v for v in out[0::2] for _ in range(3))
        alpha = bytes(out[1::2])
    elif colour == 6:
        alpha = bytes(out[3::4])
        del out[3::4]
        rgb = bytes(out)
    else:
        rgb = bytes(out)
        if clear:
            key = bytes(clear[1::2])
            alpha = bytes(0 if rgb[i:i + 3] == key else 255 for i in range(0, len(rgb), 3))
    if alpha is not None and alpha.count(255) == len(alpha):
        alpha = None
    return w, h, rgb, alpha


def shrunk(w, h, rgb, alpha, factor):
    """each dot the mean of the opaque dots of a factor x factor square, or None when less than half of it is opaque"""
    out = []
    if alpha is None:
        n = factor * factor
        for y in range(h // factor):
            lines = [rgb[(y * factor + k) * w * 3:(y * factor + k + 1) * w * 3] for k in range(factor)]
            for x in range(w // factor):
                a, b = x * factor * 3, (x + 1) * factor * 3
                out.append(tuple(sum(sum(l[a + c:b:3]) for l in lines) / n for c in range(3)))
        return out
    for y in range(h // factor):
        for x in range(w // factor):
            total, n = [0, 0, 0], 0
            for j in range(factor):
                start = (y * factor + j) * w + x * factor
                for i in range(start, start + factor):
                    if alpha[i] >= 128:
                        n += 1
                        for c in range(3):
                            total[c] += rgb[i * 3 + c]
            out.append(tuple(t / n for t in total) if 2 * n >= factor * factor else None)
    return out


def chroma(r, g, b):
    return -0.168736 * r - 0.331264 * g + 0.5 * b, 0.5 * r - 0.418688 * g - 0.081312 * b


def compare(pair):
    """-> (distance of every compared dot, chroma distance of every square, holes, dots, bytes on disk, dots of the HD picture, fault)"""
    hd, original = pair
    try:
        w, h, rgb, alpha = read_png(hd)
        ow, oh, orgb, oalpha = read_png(original)
        factor = w // ow
        if factor < 1 or w != ow * factor or h != oh * factor:
            raise ValueError('%dx%d is not a whole multiple of the original %dx%d' % (w, h, ow, oh))
        small = shrunk(w, h, rgb, alpha, factor)
        dots = [tuple(orgb[i * 3:i * 3 + 3]) if oalpha is None or oalpha[i] >= 128 else None for i in range(ow * oh)]
        both = [p is not None and q is not None for p, q in zip(small, dots)]
        holes = sum((p is None) != (q is None) for p, q in zip(small, dots))
        distance = [math.dist(p, q) / math.sqrt(3) for p, q, k in zip(small, dots, both) if k]
        squares = []
        for y in range(0, oh, SQUARE):
            for x in range(0, ow, SQUARE):
                inside = [j * ow + i for j in range(y, min(y + SQUARE, oh)) for i in range(x, min(x + SQUARE, ow))]
                at = [n for n in inside if both[n]]
                if not at or 4 * len(at) < len(inside):
                    continue
                mine, theirs = ([sum(p[n][c] for n in at) / len(at) for c in range(3)] for p in (small, dots))
                squares.append(math.dist(chroma(*mine), chroma(*theirs)))
        return distance, squares, holes, ow * oh, os.path.getsize(hd), w * h, None
    except (OSError, ValueError, zlib.error, struct.error, IndexError) as e:
        return [], [], 0, 0, 0, 0, str(e)


def worst(squares):
    """the mean of the worst 1 % of the squares, and the worst one"""
    top = sorted(squares, reverse=True)[:max(len(squares) // 100, 1)]
    return (sum(top) / len(top), top[0]) if top else (0.0, 0.0)


def figures(distance, squares, holes, dots):
    mean = sum(distance) / len(distance) if distance else 0.0
    line = 'distance %6.2f  chroma worst 1%% %6.2f  worst square %6.2f' % ((mean,) + worst(squares))
    return line + ('  holes %5.2f%%' % (100.0 * holes / dots) if holes else '')


def pairs_of(args):
    """the command line -> ([(HD file, original file)], [HD files of a folder without an original])"""
    pairs, alone = [], []
    for hd, original in zip(args[0::2], args[1::2]):
        if not os.path.isdir(hd):
            pairs.append((hd, original))
            continue
        for name in sorted(os.listdir(hd)):
            if not name.lower().endswith('.png'):
                continue
            other = os.path.join(original, name)
            if os.path.isfile(other):
                pairs.append((os.path.join(hd, name), other))
            else:
                alone.append(os.path.join(hd, name))
    return pairs, alone


def main(args):
    every = '--all' in args
    args = [a for a in args if a != '--all']
    if not args or len(args) % 2:
        print(__doc__)
        return 2
    pairs, alone = pairs_of(args)
    if len(pairs) > 3:
        with multiprocessing.Pool(max((os.cpu_count() or 4) - 2, 1)) as pool:
            results = pool.map(compare, pairs, chunksize=1)
    else:
        results = [compare(p) for p in pairs]
    all_distance, all_squares, holes, dots, size, hd_dots, lines, faults = [], [], 0, 0, 0, 0, [], 0
    for (hd, _), (distance, squares, h, n, bytes_, big, fault) in zip(pairs, results):
        if fault:
            print('left out: %s: %s' % (hd, fault))
            faults += 1
            continue
        all_distance += distance
        all_squares += squares
        holes, dots, size, hd_dots = holes + h, dots + n, size + bytes_, hd_dots + big
        lines.append((worst(squares), '%s  %7d kB  %s' % (figures(distance, squares, h, n), bytes_ // 1024, os.path.basename(hd))))
    if every or len(lines) <= 12:
        for _, line in lines:
            print(line)
    else:
        print('the 10 worst of %d (--all lists every one):' % len(lines))
        for _, line in sorted(lines, reverse=True)[:10]:
            print(line)
    if alone:
        print('%d pictures of the HD folder have no original of the same name: not compared' % len(alone))
    if not lines:
        print('nothing compared')
        return 1
    print('%s  %7d kB on disk, %d MB in memory  ALL (%d pictures%s)' % (figures(all_distance, all_squares, holes, dots), size // 1024,
          hd_dots * 4 // 1000000, len(lines), ', %d left out' % faults if faults else ''))
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
