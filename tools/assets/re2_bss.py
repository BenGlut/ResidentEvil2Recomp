"""The rooms' backdrops of Resident Evil 2 (COMMON/BSS/ROOMnnn.BSS), decoded to the very 16-bit words the game puts in video
memory: one 64 KB slot per camera, each a PlayStation MDEC picture of 320x240 (bitstream versions 2 and 3). The maths are the engine's
(psxrecomp runtime/src/mdec.c, itself Beetle's), because a picture's replacement is found by the CRC of those words.
Start: re2_bss.py ROOM100.BSS <camera> out.ppm   (game pictures: ignored folders only)"""
import struct, sys

SLOT, W, H = 0x10000, 320, 240
# The tables the game gives the chip (the standard ones of the PlayStation library, found as such in the program).
QUANT = bytes.fromhex(
    '02101013101316161616161 61a181a1b1b1b1a1a1a1a1b1b1b1d1d1d2222221d1d1d1b1b1d1d2020222225262523232223262628282830302e2e38383a454553'
    .replace(' ', ''))
_S = """5a82 5a82 5a82 5a82 5a82 5a82 5a82 5a82 7d8a 6a6d 471c 18f8 e707 b8e3 9592 8275 7641 30fb cf04 89be 89be cf04 30fb 7641
6a6d e707 8275 b8e3 471c 7d8a 18f8 9592 5a82 a57d a57d 5a82 5a82 a57d a57d 5a82 471c 8275 18f8 6a6d 9592 e707 7d8a b8e3
30fb 89be 7641 cf04 cf04 7641 89be 30fb 18f8 b8e3 6a6d 8275 7d8a 9592 471c e707""".split()
SCALE = [0] * 64
for _i, _h in enumerate(_S):
    _v = int(_h, 16); _v -= 0x10000 if _v >= 0x8000 else 0
    SCALE[(_i & 7) << 3 | _i >> 3] = _v >> 3
ROWS = [SCALE[x * 8:x * 8 + 8] for x in range(8)]
ZIGZAG = (0, 8, 1, 2, 9, 16, 24, 17, 10, 3, 4, 11, 18, 25, 32, 40, 33, 26, 19, 12, 5, 6, 13, 20, 27, 34, 41, 48, 56, 49, 42, 35,
          28, 21, 14, 7, 15, 22, 29, 36, 43, 50, 57, 58, 51, 44, 37, 30, 23, 31, 38, 45, 52, 59, 60, 53, 46, 39, 47, 54, 61, 62, 55, 63)

# MPEG-1 run/level codes without their sign bit: "code run level".
_VLC = """11 0 1|011 1 1|0100 0 2|0101 2 1|00101 0 3|00111 3 1|00110 4 1|000110 1 2|000111 5 1|000101 6 1|000100 7 1|0000110 0 4
0000100 2 2|0000111 8 1|0000101 9 1|00100110 0 5|00100001 0 6|00100101 1 3|00100100 3 2|00100111 10 1|00100011 11 1|00100010 12 1
00100000 13 1|0000001010 0 7|0000001100 1 4|0000001011 2 3|0000001111 4 2|0000001001 5 2|0000001110 14 1|0000001101 15 1
0000001000 16 1|000000011101 0 8|000000011000 0 9|000000010011 0 10|000000010000 0 11|000000011011 1 5|000000010100 2 4
000000011100 3 3|000000010010 4 3|000000011110 6 2|000000010101 7 2|000000010001 8 2|000000011111 17 1|000000011010 18 1
000000011001 19 1|000000010111 20 1|000000010110 21 1|0000000011010 0 12|0000000011001 0 13|0000000011000 0 14|0000000010111 0 15
0000000010110 1 6|0000000010101 1 7|0000000010100 2 5|0000000010011 3 4|0000000010010 5 3|0000000010001 9 2|0000000010000 10 2
0000000011111 22 1|0000000011110 23 1|0000000011101 24 1|0000000011100 25 1|0000000011011 26 1"""
_CODES = [(c, int(r), int(l)) for c, r, l in (e.split() for e in _VLC.replace('\n', '|').split('|'))]
_CODES += [(format(31 - i, '014b'), 0, 16 + i) for i in range(16)]                                 # (0,16..31)
_CODES += [(format(24 - i, '015b'), 0, 32 + i) for i in range(9)]                                  # (0,32..40)
_CODES += [(format(31 - i, '015b'), 1, 8 + i) for i in range(7)]                                   # (1,8..14)
_CODES += [(format(19 - i, '016b'), 1, 15 + i) for i in range(4)] + [(format(20, '016b'), 6, 3)]   # (1,15..18), (6,3)
_CODES += [(format(26 - i, '016b'), 11 + i, 2) for i in range(6)]                                  # (11..16,2)
_CODES += [(format(31 - i, '016b'), 27 + i, 1) for i in range(5)]                                  # (27..31,1)
EOB, ESCAPE = -1, -2
TABLE = [None] * (1 << 17)
for _c, _r, _l in _CODES + [('10', EOB, 0), ('000001', ESCAPE, 0)]:
    _signed = [(_c, _l)] if _r < 0 else [(_c + '0', _l), (_c + '1', -_l)]
    for _code, _level in _signed:
        _n, _first = len(_code), int(_code, 2) << (17 - len(_code))
        TABLE[_first:_first + (1 << (17 - _n))] = [(_n, _r, _level)] * (1 << (17 - _n))


# Version 3: the first value of a block is the difference with the one before (of red, of blue, of brightness), in MPEG-1 codes.
DC_SIZE_C = ('00', '01', '10', '110', '1110', '11110', '111110', '1111110', '11111110')
DC_SIZE_Y = ('100', '00', '01', '101', '110', '1110', '11110', '111110', '1111110')


def mask9(v):
    v &= 0x1FF
    if v & 0x100: v -= 0x200
    return -128 if v < -128 else 127 if v > 127 else v


def idct(block, ac):
    """block[64] -> 64 samples in -128..127, the two passes of the chip."""
    if not ac:
        dc = block[0]
        first = [(dc * r[0] + 0x4000) >> 15 for r in ROWS]
        return [mask9((first[c] * ROWS[x][0] + 0x4000) >> 15) for c in range(8) for x in range(8)]
    tmp = [0] * 64
    for col in range(8):
        src = block[col * 8:col * 8 + 8]
        if any(src):
            for x in range(8):
                r = ROWS[x]
                v = (src[0]*r[0] + src[1]*r[1] + src[2]*r[2] + src[3]*r[3] + src[4]*r[4] + src[5]*r[5] + src[6]*r[6] + src[7]*r[7]
                     + 0x4000) >> 15
                tmp[x * 8 + col] = ((v + 0x8000) & 0xFFFF) - 0x8000
    out = [0] * 64
    for col in range(8):
        src = tmp[col * 8:col * 8 + 8]
        if any(src):
            for x in range(8):
                r = ROWS[x]
                out[col * 8 + x] = mask9((src[0]*r[0] + src[1]*r[1] + src[2]*r[2] + src[3]*r[3] + src[4]*r[4] + src[5]*r[5]
                                          + src[6]*r[6] + src[7]*r[7] + 0x4000) >> 15)
    return out


def is_picture(slot):
    return len(slot) >= 8 and struct.unpack_from('<H', slot, 2)[0] == 0x3800 and struct.unpack_from('<H', slot, 6)[0] in (2, 3)


def decode(slot, bit15=0):
    """One camera's slot -> (320*240 words, as a list, line by line), or None when the slot holds no picture."""
    if not is_picture(slot): return None
    qscale = struct.unpack_from('<H', slot, 4)[0] & 0x3F
    words = struct.unpack_from(f'<{(len(slot) - 8) // 2}H', slot, 8)
    bits, count, at = 0, 0, 0

    def take(n):
        nonlocal bits, count, at
        while count < n:
            bits = (bits << 16 | (words[at] if at < len(words) else 0)) & 0xFFFFFFFFFFFF
            at += 1; count += 16
        count -= n
        return bits >> count & ((1 << n) - 1)

    version = struct.unpack_from('<H', slot, 6)[0]
    previous = [0, 0, 0]                                   # red, blue, brightness

    def first_value(component):
        if version == 2:
            dc = take(10)
            return dc - (1024 if dc >= 512 else 0)
        sizes, code = DC_SIZE_Y if component == 2 else DC_SIZE_C, ''
        while code not in sizes:
            code += '1' if take(1) else '0'
            if len(code) > 8: raise ValueError('not a picture: unknown size')
        n = sizes.index(code)
        if n:
            d = take(n)
            previous[component] += (d if d >> (n - 1) else d - (1 << n) + 1) * 4
        return ((previous[component] + 512) & 1023) - 512

    def block(component):
        nonlocal count
        b = [0] * 64
        dc = first_value(component)
        v = ((dc * QUANT[0]) << 4) + (0 if not dc else 8 if dc < 0 else -8) if QUANT[0] else (dc * 2) << 4
        b[0] = max(-0x4000, min(0x3FFF, v))
        k, ac = 0, False
        while True:
            look = take(17); count += 17
            entry = TABLE[look]
            if entry is None: raise ValueError('not a picture: unknown code')
            n, run, level = entry
            take(n)
            if run == EOB: break
            if run == ESCAPE:
                run = take(6); level = take(10); level -= 1024 if level >= 512 else 0
            k += run + 1
            if k >= 64: raise ValueError('not a picture: too many values')
            q = qscale * QUANT[k]
            if q: v = (((level * q) >> 3) << 4) + (0 if not level else 8 if level < 0 else -8)
            else: v = (level * 2) << 4
            b[ZIGZAG[k]] = max(-0x4000, min(0x3FFF, v)); ac = True
        return idct(b, ac)

    out = [0] * (W * H)
    for mx in range(W // 16):
        for my in range(H // 16):
            cr, cb = block(0), block(1)
            y4 = [block(2), block(2), block(2), block(2)]
            for c in range(64):
                r_, b_ = cr[c], cb[c]
                dr = (359 * r_ + 0x80) >> 8
                dg = (((-88 * b_) & ~0x1F) + ((-183 * r_) & ~0x07) + 0x80) >> 8
                db = (454 * b_ + 0x80) >> 8
                cx, cy = c & 7, c >> 3
                for py, px in ((cy * 2, cx * 2), (cy * 2, cx * 2 + 1), (cy * 2 + 1, cx * 2), (cy * 2 + 1, cx * 2 + 1)):
                    lum = y4[(py >> 3) * 2 + (px >> 3)][(py & 7) * 8 + (px & 7)]
                    r = min((((mask9(lum + dr) ^ 0x80) & 0xFF) + 4) >> 3, 31)
                    g = min((((mask9(lum + dg) ^ 0x80) & 0xFF) + 4) >> 3, 31)
                    b = min((((mask9(lum + db) ^ 0x80) & 0xFF) + 4) >> 3, 31)
                    out[(my * 16 + py) * W + mx * 16 + px] = r | g << 5 | b << 10 | bit15
    return out


def main():
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    with open(sys.argv[1], 'rb') as f: data = f.read()
    camera = int(sys.argv[2])
    px = decode(data[camera * SLOT:(camera + 1) * SLOT])
    if px is None: raise SystemExit('no picture in this slot')
    with open(sys.argv[3], 'wb') as f:
        f.write(b'P6 320 240 255\n' + bytes(c for p in px for c in ((p & 31) * 255 // 31, (p >> 5 & 31) * 255 // 31, (p >> 10 & 31) * 255 // 31)))


if __name__ == '__main__': main()
