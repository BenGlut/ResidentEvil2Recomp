#!/usr/bin/env python3
"""Make one RE2 player's palette-specific model textures from the owner's disc.

Diagnostic first-player path: --only PL0/PLD/PL00.PLD for Leon. Both passes
are required; an existing second-pass installation must be supplied. Only UV
bounding boxes proven by that model's polygon tables are enlarged. Outputs contain
the owner's artwork and must stay outside the source checkout.
"""
from pathlib import Path
import sys
import zlib
import dualpass as d
import re2_models as m

IMAGES = 're2-model-texture-replacements'
VERSION = 1


def model_arts(data):
    models = m.model_sections(data)
    if len(models) != 1:
        raise ValueError('Exactly one bounded model section is required for this first-player test')
    tims = m.scan_tims(data)
    if len(tims) != 1 or tims[0].mode != 1:
        raise ValueError('Exactly one 256-colour model TIM is required')
    tim = tims[0]
    use = m.coverage(tim, models)
    if (use['out_of_bounds_polygons'] or use['unmatched_clut_polygons'] or use['skipped_depth_polygons']
            or use['covered_polygons'] != use['total_polygons'] or not use['palette_regions']):
        raise ValueError('The model palette and UV use is not fully proven')
    pixels, palettes = tim.indices(), tim.palettes()
    arts = []
    sheet = dict(w=tim.rect[2], h=tim.height, data=tim.data, put={})
    for region in use['palette_regions']:
        x0, y0, x1, y1 = region['bounds']
        crop = b''.join(pixels[y * tim.width + x0:y * tim.width + x1] for y in range(y0, y1))
        palette = palettes[region['palette']]
        sheet['put'][(tim.mode, palette)] = {(x0, y0, x1 - x0, y1 - y0): len(arts)}
        arts.append(d.Art(x1 - x0, y1 - y0, crop, palette))
    return arts, {zlib.crc32(tim.data): sheet}


def read(source, only, say):
    disc = m.Disc(source)
    try:
        files = m.file_list(disc)
        wanted = only or ('PL0/PLD/PL00.PLD' if 'PL0/PLD/PL00.PLD' in files else 'PL1/PLD/PL01.PLD')
        if wanted not in files or not wanted.endswith('.PLD') or '/' not in wanted:
            raise ValueError('Choose one player PLD path present on this disc')
        say(.1, 'Reading the selected player model', True)
        data = disc.read(*files[wanted])
    finally:
        disc.f.close()
    return model_arts(data)


def main():
    if '--out' not in sys.argv or sys.argv.index('--out') + 1 >= len(sys.argv):
        raise SystemExit('Choose a private output with --out')
    out = Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
    if out.is_relative_to(Path(__file__).resolve().parents[2]):
        raise SystemExit('The output must be outside the source checkout')
    if '--ai' not in sys.argv or sys.argv.index('--ai') + 1 >= len(sys.argv):
        raise SystemExit('Both passes require an existing installation path after --ai')
    folder = sys.argv[sys.argv.index('--ai') + 1]
    if folder == 'download' or folder.startswith('--') or not d.find_ai(folder):
        raise SystemExit('Choose an existing second-pass installation; automatic downloads are disabled')
    d.run(d.Tool('Resident Evil 2 player models', 're2_model_hdpack.py', VERSION, IMAGES,
                 read, __doc__, only=('--only', 'one player path, for example PL0/PLD/PL00.PLD')))


if __name__ == '__main__':
    main()
