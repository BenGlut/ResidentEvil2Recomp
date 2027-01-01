# Model texture investigation for 0.4.0

The model-texture reader and first-player generator are diagnostic tools. The
released HD mod still generates room artwork only. No running-game model-HD
validation is claimed by this document yet. No artwork or extracted data is
included in the repository.

## Disc inventory

Read from the owner's French discs on the M1, with the original files unchanged:

| Disc | Kind | Files | TIM images | Declared texture/palette pairs |
|---|---|---:|---:|---:|
| 1 | Players, PL0/PLD/*.PLD | 10 | 10 | 29 |
| 1 | Weapons, *.PLW | 35 | 35 | 35 |
| 1 | CDEMD0.EMS and CDEMD2.EMS | 2 | 70 | 163 |
| 2 | Players, PL1/PLD/*.PLD | 8 | 8 | 24 |
| 2 | Weapons, *.PLW | 32 | 32 | 32 |
| 2 | CDEMD1.EMS and CDEMD3.EMS | 2 | 91 | 205 |

These are per-file declarations, before deduplication. The reader records each
image's size, colour count, palette keys and declared VRAM/CLUT rectangle. A TIM
header destination is not proof of where the game later places the image.
Enemy archive model-to-TIM association is not yet proven. Weapon tables are
bounded MD1 data, but their encoded CLUT addresses differ from their TIM
header's destination. Their runtime relocation is not proven, so generation
must not assume those palette associations.

## Verified first-player structure

The default Leon PLD has a bounded four-section directory. Its MD1 section has
a 12-byte header followed by 30 alternating 28-byte triangle/quad descriptors.
The descriptor offsets are relative to the byte after the header. Each texture
record contains a CLUT, a texture page and three or four UV pairs. Geometry,
indices and texture-table bounds are checked before using those fields.

The image is 384x256 pixels, stored as 192x256 16-bit words, with three declared
256-entry palettes. All 454 polygons are accounted for: 205 use CLUT (0,480),
UV bounding box x0..127/y0..255; 249 use CLUT (0,481), x128..255/y0..255. No
polygon has an unhandled depth, unmatched CLUT or out-of-image UV. The third
palette is unused by this player's static model.

## Diagnostic tools

`tools/assets/re2_models.py` writes the inventory outside the source checkout.
`tools/assets/re2_model_hdpack.py` accepts one player, requires an already
installed second-pass tool, and enlarges only each proven UV bounding box. It
writes one full-upload image per used texture/palette pair, retaining source
pixels outside that region. It refuses incomplete model coverage. It does not
alter the room generator, the launcher, or the default feature.

The first local generation made two Leon images through both passes. Separate
ROOM100 generation made 24 room images through both passes. Atlas comparisons
show smoother face/clothing; they do not prove palette assignment, seams or
flashing during gameplay. Native and enlarged atlas files remain private.

The colour check compares each enlarged region reduced back to source size.
Mean RGB distances were 3.642 and 2.812 on a 0..255 scale. Worst-one-percent
chroma distances were 2.793 and 2.331. Neither region changed its reduced
opaque/transparent classification at threshold 128; this does not prove that
all alpha values or native STP bits are unchanged. No quality threshold was
relaxed.

Eight synthetic checks in `tools/assets/test_re2_models.py` cover TIM bounds,
MD1 indices/tables, palette/UV association, mixed-depth rejection and the
first-player generator. The full on-screen, 200-picture, five-minute speed/
audio, saved-game and coverage-route checks remain pending.
