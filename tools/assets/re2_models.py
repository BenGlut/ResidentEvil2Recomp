#!/usr/bin/env python3
"""Read model TIMs and per-polygon palette/UV use from the owner's RE2 discs.

This reader contains no game data. Its optional outputs contain private disc
metadata and must stay outside the source checkout. TIM coordinates are the
file's declared VRAM destinations; runtime residency is a separate check.
"""
from dataclasses import dataclass
from pathlib import Path
import collections
import hashlib
import json
import re
import struct
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'study'))
from psxfile import Disc


@dataclass
class Tim:
    offset: int
    end: int
    mode: int
    rect: tuple
    data: bytes
    clut_rect: tuple | None
    palette_words: tuple

    @property
    def pixels_per_word(self):
        return (4, 2, 1)[self.mode]

    @property
    def width(self):
        return self.rect[2] * self.pixels_per_word

    @property
    def height(self):
        return self.rect[3]

    def indices(self):
        if self.mode == 1:
            return self.data
        if self.mode == 0:
            return bytes(v for b in self.data for v in (b & 15, b >> 4))
        raise ValueError('Direct-colour TIM has no palette indices')

    def palettes(self):
        if self.mode == 2:
            return []
        n = 16 if self.mode == 0 else 256
        return [self.palette_words[i:i + n] for i in range(0, len(self.palette_words), n)]

    def palette_places(self):
        if not self.clut_rect:
            return []
        x, y, w, h = self.clut_rect
        n = 16 if self.mode == 0 else 256
        return [(x + (i * n) % w, y + (i * n) // w) for i in range(len(self.palettes()))]

    def metadata(self):
        use = set(self.indices()) if self.mode != 2 else None
        palettes = []
        for i, (pal, place) in enumerate(zip(self.palettes(), self.palette_places())):
            native = struct.pack('<%dH' % len(pal), *pal)
            palettes.append(dict(index=i, declared_clut=list(place),
                                 crc32=f'{zlib.crc32(native):08x}',
                                 entries=len(pal), unique_words=len(set(pal)),
                                 unique_rgb15=len({c & 0x7fff for c in pal}),
                                 colours_used_by_atlas=len({pal[j] & 0x7fff for j in use}),
                                 transparent_entries=sum(c == 0 for c in pal),
                                 semitransparent_entries=sum(bool(c & 0x8000) for c in pal)))
        return dict(offset=self.offset, bytes=self.end - self.offset, mode=self.mode,
                    width_pixels=self.width, height=self.height,
                    declared_vram=list(self.rect),
                    declared_clut_rect=list(self.clut_rect) if self.clut_rect else None,
                    texture_crc32=f'{zlib.crc32(self.data):08x}',
                    palette_count=len(palettes), palettes=palettes)


def _block(data, offset):
    if offset + 12 > len(data):
        raise ValueError('Truncated TIM block')
    size, x, y, w, h = struct.unpack_from('<I4H', data, offset)
    expected = 12 + w * h * 2
    if not (w and h and x < 1024 and y < 512 and w <= 1024 and h <= 512):
        raise ValueError('Invalid TIM rectangle')
    if size < expected or size > expected + 3 or offset + size > len(data):
        raise ValueError('TIM block size does not match its rectangle')
    return (x, y, w, h), data[offset + 12:offset + expected], offset + size


def parse_tim(data, offset=0):
    if offset + 8 > len(data):
        raise ValueError('Truncated TIM header')
    magic, flags = struct.unpack_from('<II', data, offset)
    mode, clut = flags & 3, bool(flags & 8)
    if magic != 16 or flags & ~11 or mode > 2 or clut != (mode < 2):
        raise ValueError('Not a supported model TIM')
    at, clut_rect, palette = offset + 8, None, ()
    if clut:
        clut_rect, words, at = _block(data, at)
        n = 16 if mode == 0 else 256
        if len(words) % (n * 2):
            raise ValueError('Incomplete TIM palette')
        if clut_rect[2] % n:
            raise ValueError('Palette crosses a declared CLUT row')
        palette = struct.unpack('<%dH' % (len(words) // 2), words)
    rect, words, end = _block(data, at)
    return Tim(offset, end, mode, rect, words, clut_rect, palette)


def scan_tims(data):
    found, at = [], 0
    while True:
        at = data.find(b'\x10\0\0\0', at)
        if at < 0:
            return found
        try:
            t = parse_tim(data, at)
        except (ValueError, struct.error):
            at += 4
        else:
            found.append(t)
            at = t.end


def sections(data):
    if len(data) < 8:
        return []
    at, count = struct.unpack_from('<II', data)
    if not (1 <= count <= 32 and 8 <= at and at + count * 4 <= len(data)):
        return []
    starts = struct.unpack_from('<%dI' % count, data, at)
    if list(starts) != sorted(set(starts)) or starts[0] < 8 or starts[-1] >= at:
        return []
    return [(x, y) for x, y in zip(starts, starts[1:] + (at,))]


def parse_md1(data):
    """MD1: 12-byte header, alternating 28-byte triangle/quad descriptors.

    All offsets are relative to the byte after the header. Each polygon's
    texture record stores (u,v,CLUT), (u,v,page), then the remaining UV pairs.
    Geometry, texture tables, indices and page depths are bounded before use.
    """
    if len(data) < 12:
        raise ValueError('Truncated model header')
    texture_start, zero, count = struct.unpack_from('<III', data)
    if zero or not (0 < count <= 128 and count % 2 == 0):
        raise ValueError('Not a supported MD1 header')
    if not (12 + count * 28 <= texture_start <= len(data)):
        raise ValueError('Invalid MD1 section boundary')
    polygons = []
    for submesh in range(count):
        vo, nv, no, nn, fo, nf, to = struct.unpack_from('<7I', data, 12 + submesh * 28)
        stride = 16 if submesh & 1 else 12
        if any(12 + off + amount > texture_start for off, amount in ((vo, nv * 8), (no, nn * 8), (fo, nf * stride))):
            raise ValueError('MD1 geometry is out of bounds')
        if nf and not (texture_start <= 12 + to and 12 + to + nf * stride <= len(data)):
            raise ValueError('MD1 texture records are out of bounds')
        for i in range(nf):
            face = struct.unpack_from('<%dH' % (stride // 2), data, 12 + fo + i * stride)
            if any(face[j] >= nn or face[j + 1] >= nv for j in range(0, len(face), 2)):
                raise ValueError('MD1 polygon index is out of bounds')
            q = data[12 + to + i * stride:12 + to + (i + 1) * stride]
            clut, page = struct.unpack_from('<H', q, 2)[0], struct.unpack_from('<H', q, 6)[0]
            if page >> 7 & 3 > 2:
                raise ValueError('Invalid MD1 texture depth')
            polygons.append(dict(object=submesh // 2, kind='quad' if submesh & 1 else 'triangle',
                                 clut=clut, page=page, uv=[(q[j], q[j + 1]) for j in range(0, stride, 4)]))
    return polygons


def model_sections(data):
    found = []
    for start, end in sections(data):
        try:
            polygons = parse_md1(data[start:end])
        except (ValueError, struct.error):
            continue
        found.append(dict(offset=start, end=end, polygons=polygons))
    return found


def coverage(tim, models):
    places = {p: i for i, p in enumerate(tim.palette_places())}
    groups, outside, unmatched, total, skipped_depth = {}, 0, 0, 0, 0
    for model in models:
        for p in model['polygons']:
            total += 1
            depth = p['page'] >> 7 & 3
            if depth != tim.mode:
                skipped_depth += 1
                continue
            clut = ((p['clut'] & 63) * 16, (p['clut'] >> 6) & 511)
            if clut not in places:
                unmatched += 1
                continue
            page_x, page_y = (p['page'] & 15) * 64, ((p['page'] >> 4) & 1) * 256
            uv = [((page_x - tim.rect[0]) * tim.pixels_per_word + u, page_y - tim.rect[1] + v) for u, v in p['uv']]
            if any(not (0 <= x < tim.width and 0 <= y < tim.height) for x, y in uv):
                outside += 1
                continue
            entry = groups.setdefault(places[clut], dict(polygons=0, uv=[]))
            entry['polygons'] += 1
            entry['uv'].extend(uv)
    out = []
    for pal, entry in sorted(groups.items()):
        uv = entry['uv']
        out.append(dict(palette=pal, polygons=entry['polygons'],
                        bounds=[min(x for x, y in uv), min(y for x, y in uv),
                                max(x for x, y in uv) + 1, max(y for x, y in uv) + 1]))
    return dict(proven_static_model_tables=bool(models), total_polygons=total,
                skipped_depth_polygons=skipped_depth, covered_polygons=sum(e['polygons'] for e in out),
                palette_regions=out, out_of_bounds_polygons=outside, unmatched_clut_polygons=unmatched)


def file_list(disc):
    root = disc.sector(16)[156:190]
    return dict((p, (lba, size)) for p, lba, size in disc._walk(
        struct.unpack_from('<I', root, 2)[0], struct.unpack_from('<I', root, 10)[0], ''))


def inventory(source, selected=None):
    disc = Disc(str(source))
    rows = []
    try:
        files = file_list(disc)
        for path, (lba, size) in sorted(files.items()):
            if not re.fullmatch(r'PL[01]/PLD/(?:[^/]+\.PL[DW]|CDEMD\d+\.EMS)', path):
                continue
            if selected and path not in selected:
                continue
            data = disc.read(lba, size)
            models = model_sections(data)
            images = []
            for t in scan_tims(data):
                row = t.metadata()
                row['model_use'] = coverage(t, models)
                images.append(row)
            rows.append(dict(file=path, bytes=size, sha256=hashlib.sha256(data).hexdigest(),
                             model_sections=[dict(offset=m['offset'], end=m['end'], polygons=len(m['polygons'])) for m in models],
                             tim_count=len(images), images=images))
    finally:
        disc.f.close()
    return dict(source=Path(source).name, source_read_only=True, files=rows,
                file_count=len(rows), tim_count=sum(r['tim_count'] for r in rows),
                palette_pairs=sum(i['palette_count'] for r in rows for i in r['images']))


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('disc', type=Path)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--select', action='append')
    a = p.parse_args()
    # Metadata can contain UVs or hashes derived from the owner's files. Keep
    # all diagnostic output outside the checkout, like the image outputs.
    root = HERE.parents[1]
    if a.out.resolve().is_relative_to(root):
        p.error('Choose an output outside the source checkout')
    report = inventory(a.disc, a.select)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}))


if __name__ == '__main__':
    main()
