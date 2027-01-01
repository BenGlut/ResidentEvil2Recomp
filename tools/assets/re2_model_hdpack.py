#!/usr/bin/env python3
"""Make one RE2 player's palette-specific model textures from the owner's disc.

Diagnostic first-player path: --only PL0/PLD/PL00.PLD for Leon. The optional
--only PL0/PLD/PL00.PLD+PL0/PLD/PL00W02.PLW includes the proven first weapon
and its coupled face/arm palette. That pair is validated for nearest filtering
only; other players, weapons and filters are not enabled by this probe. Both passes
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
VERSION = 2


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



def weapon_palette(base, weapon, face_used, weapon_used):
    """The proven first-weapon loader overwrites CLUT entries 240..255."""
    if len(base) != 256 or len(weapon) != 256 or any(i < 240 or i > 255 for i in weapon_used):
        raise ValueError('The first-weapon palette layout is not supported')
    combined = tuple(base[:240]) + tuple(weapon[:16])
    if any(base[i] != combined[i] for i in face_used):
        raise ValueError('The weapon changes a colour or STP word used by the face')
    if any(weapon[i] != combined[i] for i in weapon_used):
        raise ValueError('The weapon source colours do not match the live palette composition')
    return combined


def weapon_model_regions(polygons):
    """Default Leon W02: the same model contains player arms and the weapon tile.

    LoadWeaponModelAndTexture places a 56x32 tile at player-atlas (200,224).
    The model's source page starts at x128, so its tile-local UV is 72..127.
    A polygon crossing that partition is refused rather than guessed.
    """
    counts = dict(arms=0, weapon=0)
    for p in polygons:
        if p['page'] != 0x81 or p['clut'] != (481 << 6):
            raise ValueError('The first-weapon model page or CLUT is not proven')
        us, vs = zip(*p['uv'])
        if min(us) >= 72 and max(us) <= 127 and min(vs) >= 224 and max(vs) <= 255:
            counts['weapon'] += 1
        elif 0 <= min(us) <= max(us) <= 127 and 0 <= min(vs) <= max(vs) <= 255 and (max(us) < 72 or max(vs) < 224):
            counts['arms'] += 1
        else:
            raise ValueError('A weapon polygon crosses the player/weapon tile boundary')
    if not all(counts.values()):
        raise ValueError('Both arm and weapon texture regions must be accounted for')
    return counts


def first_weapon_arts(player_data, weapon_data):
    """Bounded default-Leon/W02 composition; nearest-filter diagnostic only."""
    arts, sheets = model_arts(player_data)
    player = m.scan_tims(player_data)[0]
    tims, models = m.scan_tims(weapon_data), m.model_sections(weapon_data)
    if ((player.width, player.height) != (384, 256) or len(tims) != 1 or len(models) != 1
            or tims[0].mode != 1 or (tims[0].width, tims[0].height) != (56, 32)):
        raise ValueError('Only the proven default-Leon/W02 texture layout is supported')
    weapon_model_regions(models[0]['polygons'])
    tim = tims[0]
    use = m.coverage(player, m.model_sections(player_data))
    regions = [r for r in use['palette_regions'] if r['palette'] == 1]
    if len(regions) != 1 or regions[0]['bounds'] != [128, 0, 256, 256]:
        raise ValueError('The default face/arm region is not fully proven')
    pixels = player.indices()
    face_used = {pixels[y * player.width + x] for y in range(256) for x in range(128, 256)}
    palettes = player.palettes()
    if len(palettes) < 2 or len(tim.palettes()) != 1:
        raise ValueError('The first-weapon palette count is unsupported')
    combined = weapon_palette(palettes[1], tim.palettes()[0], face_used, set(tim.indices()))
    sheet = sheets[zlib.crc32(player.data)]
    old = (player.mode, palettes[1])
    puts = sheet['put'].pop(old)
    sheet['put'][(player.mode, combined)] = puts
    for number in puts.values():
        arts[number].pal = combined
    index = len(arts)
    arts.append(d.Art(tim.width, tim.height, tim.indices(), combined))
    key = zlib.crc32(tim.data)
    if key in sheets:
        raise ValueError('Unexpected duplicate first-weapon texture upload')
    sheets[key] = dict(w=tim.rect[2], h=tim.height, data=tim.data,
                      put={(tim.mode, combined): {(0, 0, tim.width, tim.height): index}})
    return arts, sheets


def read(source, only, say):
    disc = m.Disc(source)
    try:
        files = m.file_list(disc)
        wanted = only or ('PL0/PLD/PL00.PLD' if 'PL0/PLD/PL00.PLD' in files else 'PL1/PLD/PL01.PLD')
        if '+' in wanted:
            if wanted != 'PL0/PLD/PL00.PLD+PL0/PLD/PL00W02.PLW':
                raise ValueError('Only default Leon with W02 has a proven coupled palette')
            player, weapon = wanted.split('+')
            if player not in files or weapon not in files:
                raise ValueError('The selected player/weapon pair is not on this disc')
            say(.1, 'Reading the proven first player and weapon', True)
            return first_weapon_arts(disc.read(*files[player]), disc.read(*files[weapon]))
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
                 read, __doc__, only=('--only', 'one player path; optional proven pair PL0/PLD/PL00.PLD+PL0/PLD/PL00W02.PLW')))


if __name__ == '__main__':
    main()
