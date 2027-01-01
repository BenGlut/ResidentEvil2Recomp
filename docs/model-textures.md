# Model texture investigation for 0.4.0

The model-texture reader and first-player generator are diagnostic tools. The
released HD mod still generates room artwork only. A private first-player
running-game probe has succeeded within the scope below; the diagnostic
generator is not a release-ready dynamic-palette solution. No artwork or
extracted data is included in the repository.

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
header's destination. Only default Leon with W02 now has the bounded runtime
proof below; the other 66 weapon files remain unproven for generation.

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

Ten synthetic checks in `tools/assets/test_re2_models.py` cover TIM bounds,
MD1 indices/tables, palette/UV association, mixed-depth rejection and the
first-player generator. The bounded M1 real-time/save checks below have
passed; the full matched coverage-route check remains pending.

## Bounded running-game probe

On the M1, next-7 OpenGL at 4x shows default Leon with ROOM100 HD scenery. The
uniform palette is resident one row after its static declaration. The face
palette has eight overwritten entries, all unused by the complete static face
UV bounding rectangle. The used 16-bit RGB and STP words are identical. A
private replacement alias therefore tests this one runtime palette only; no
unproven aliases were added to the generator. The game-level writer and the
default-W02 coupling are now identified below; other weapon associations
remain unproven.

The active nearest filter samples with texelFetch at mip zero. This proof does
not cover other filters or mip footprints. A source enlargement made with
nearest-neighbour sampling and the HD image were compared after the same
guarded state load and neutral input, with identical player position and
direction. This source fixture is not the native rendering path and is not
used as an HD-coverage baseline.

A separate capture contains 200 consecutive composed window images: 118
distinct hashes and no byte-identical image recurring after a different one.
The character moved in ROOM100. All 418 simulated VBlanks covering the capture
have the same face-palette key and unchanged used source words. The capture
uses paused single-VBlank steps and proves neither real-time speed nor audio
quality. It establishes palette-key stability only for this tested walk, not
other scenes, weapons, costumes or filters. Evidence stays outside the
checkout. No compatibility guard or threshold was disabled.


The same private probe loads one existing allocated older memory-card save
through the ordinary game menu, then moves the player in ROOM200 with HD
scenery. Both the copied and original card hashes remain unchanged. The old
coordinate note was inaccurate, so the first controller did not complete;
its failure is preserved and the replacement proof uses observed restored
room and normal player movement, without enlarging its tolerance. This
does not validate all saves or new save creation.

After a 20-second warm-up, a 300.086-second real-time hall run measures
49.749 VBlanks/s and 24.876 displayed pictures/s. CoreAudio pulls at
100.0027% of wall time; output underrun delta and overflow-drop delta are
both zero, with the original 97..102% clock guard retained. Eight output
underruns predate the timed part and remain eight afterward. Game volume
is zero, so this is not an acoustic listening test. The player has 129
distinct sampled positions and stays in the hall. The face palette key
remains stable in each one-second sample; the separate stepped burst has
per-VBlank palette observations. No late cache compilation is observed.
This one enemy-free hall check does not establish combat performance,
full-tour coverage or an inter-picture stall count. The game was closed
and the shared heavy-job lock released afterward.


## Proven default-Leon/W02 coupling (diagnostic only)

The armed library trace identifies game caller 8003DC10, with image/palette
returns at 8003DDC0/8003DE00. Real code and GPU records agree: the weapon image
is 28 words by 32 rows at (548,480); its first 16 palette words overwrite
entries 240..255 of the player palette at (0,482). Eight words actually
change. The static source TIM header destinations are therefore insufficient.
The model relocator 80072640 changes page/CLUT fields but leaves UV bytes
unchanged. All 41 W02 polygons are accounted for: 26 use the arm region of
the player atlas; 15 use the 56x32 weapon tile at player-atlas (200,224). No
polygon crosses that partition.

The optional diagnostic selection
`--only PL0/PLD/PL00.PLD+PL0/PLD/PL00W02.PLW` computes the actual composite
palette from the two source files. It refuses any changed RGB/STP word used
by the face, any weapon pixel whose source word differs from the composite,
an unknown layout/page/CLUT, or a polygon crossing the player/weapon tile
boundary. It emits the proven face/arm key and a separate weapon upload key;
there is no guessed palette alias. Both passes remain required. This first
coupled output is pending its own on-screen weapon validation. Other players,
weapons, scenes, filters, enemies and disc 2 are not enabled by this proof.
The default released feature remains unchanged and makes room artwork only.
