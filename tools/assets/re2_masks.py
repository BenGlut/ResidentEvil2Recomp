#!/usr/bin/env python3
"""re2_masks.py: the foreground pieces of Resident Evil 2's rooms (poles, signs, cars that the player walks behind). Contains no game data.

Each camera's slot of ROOMsrr.BSS holds, after its backdrop, a compressed TIM of 256 colours: the pieces. The room's RDT says where each one is
drawn over the backdrop. The compression is the one reevengi-tools reads (depack_bsssld.c, by Patrice Mandin)."""
import struct


def depack(data):
    """compressed stream -> bytes, or None"""
    total = struct.unpack_from('<I', data)[0]
    if not 32 < total <= 0x40000: return None
    s, out = 6, bytearray()
    try:
        while len(out) < total:
            while not data[s] & 0x10:
                n, off = data[s] & 0x0F, ((-256 | data[s] & 0xE0) << 3) | data[s + 1]
                if n == 0x0F: n += data[s + 2]; s += 3
                else: s += 2
                if len(out) + off < 0: return None
                for _ in range(n + 3): out.append(out[off])
            if data[s] == 0xFF: break
            n = ((data[s] | 0xFFE0) ^ 0xFFFF) + 1; s += 1
            if n == 0x10: n += data[s]; s += 1
            out += data[s:s + n]; s += n
    except IndexError:
        return None
    return bytes(out) if len(out) == total else None


def picture(slot):
    """the pieces of one camera -> (width in 16 bit words, height, image bytes, 256 colours) or None"""
    at = slot.find(b'\x10\0\0\0\x09', 1024)
    while at >= 0:
        tim = depack(slot[at - 7:]) if slot[at - 3:at - 1] == b'\xff\xff' else None
        if tim and tim[:8] == b'\x10\0\0\0\x09\0\0\0':
            length, _, _, n, rows = struct.unpack_from('<I4H', tim, 8)
            colours = struct.unpack_from('<%dH' % min(n * rows, 256), tim, 20)
            p = 8 + length
            _, _, _, w, h = struct.unpack_from('<I4H', tim, p)
            image = tim[p + 12:p + 12 + w * h * 2]
            if len(colours) == 256 and w == 128 and h and len(image) == w * h * 2: return w, h, image, colours
        at = slot.find(b'\x10\0\0\0\x09', at + 1)
    return None


def places(rdt):
    """a room's RDT -> {camera: [(u, v, x, y, w, h)]}: the rectangle (u, v, w, h) of the pieces' picture drawn at (x, y) of the screen"""
    out = {}
    cameras, table = rdt[1], struct.unpack_from('<I', rdt, 8 + 7 * 4)[0]
    for camera in range(cameras):
        at = struct.unpack_from('<I', rdt, table + 32 * camera + 28)[0]
        if at + 4 > len(rdt): continue
        groups, total = struct.unpack_from('<HH', rdt, at)
        if not 0 < groups <= 64 or not total <= 512: continue
        g = [struct.unpack_from('<HHhh', rdt, at + 4 + 8 * i) for i in range(groups)]
        p, found = at + 4 + 8 * groups, []
        for count, _, gx, gy in g:
            for _ in range(count):
                u, v, x, y, _depth, size, _zero = struct.unpack_from('<4BHBB', rdt, p); p += 8
                if size: w = h = size
                else: w, h = struct.unpack_from('<HH', rdt, p); p += 4
                if not (0 < w <= 256 and 0 < h <= 256): return out
                found.append((u, v, gx + x, gy + y, w, h))
        if len(found) == total: out[camera] = found
    return out
