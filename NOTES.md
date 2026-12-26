# Resident Evil 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 2 tracks, 1 of them CD audio.
- Track 1: 626,706,864 bytes, MD5 9ae727ed4084c15ca4710ae0eff8bd0b, SHA-1 d4ffdfea6fd637ebb493bfa2d599b9d43525384c, CRC-32 f74663fe.
- Serial SLES-00973, volume SLES_00973. Program SLES_009.73: load 0x80010000, entry 0x80073EE8, size 0xF0800.
- Disc 2 (Claire): disc-facts-2.json; serial SLES-10973, track 1 MD5 832511cd18cc53a4637796885ec509f5, 632,495,136 bytes.

## Two programs

Read on 2026-12-26 from both discs (France). Disc 1 (SLES-00973, `SLES_009.73`) is Leon's: its folder is `PL0`. Disc 2 (SLES-10973, `SLES_109.73`)
is Claire's: `PL1`. Each program: 987,136 bytes, load 0x80010000, entry 0x80073EE8 / 0x80073ECC. 498,331 bytes differ; the thirteen parts of
`COMMON/BIN` load at the same addresses on both, but every one of them differs. So an address found on one disc is looked for on the other by
its code. The disc is chosen at the start, like a second game: the two share their save (both programs use `BESLES-00973`).

## Code

- `COMMON/BIN/*.BIN`, raw code, loaded by the program over its free memory (its table of addresses: 0x80010520): TITLE and DIEDEMO at 0x80190000,
  STAGE1 to 7 and ENDING at 0x8011A000, OPENING, MEM_CARD and CONFIG at 0x801BF218.
- Enemy code in `PL*/PLD/CDEMD0.EMS` (Claire: `CDEMD1.EMS`), addressed by {sector, size} tables of the program: two slots, 0x80100000 and
  0x8010D000. 0x80100000 is under the end of the program (0x80100800; only zeros there), so `[runtime] overlay_region_floor = "0x100000"`.
- `tools/study/make_overlay_recipe.py 1|2` writes `aot/overlays.json` / `aot/overlays-disc2.json`: 60 parts each, checked against the disc by
  `aot_overlay_pipeline.py extract` ("Verified 60 images / 60 recipes"). Compiled ahead on the player's computer: not yet seen.
- `tools/study/scan_code.py` sees code in no other file (compressed code would not be seen).

## Disc facts that decide the port

- **Copy protection: none found.** (1) Volumes made on 1998-03-16; the first LibCrypt game known to the Redump wiki is of October 1998.
  (2) Neither serial is in the framework's list of LibCrypt serials (`tools/disc_companion.py`). (3) Read in both programs and the thirteen
  parts: the only `CdlGetlocP` (program, 0x80012AFC) turns the position into a sector number and compares it with the end of the sound being
  streamed; nothing writes the breakpoint registers of the processor. Still to do: play far without any subchannel file.
- **Video:** PAL program. No instruction reads the BIOS region letter (no address 0xBFC7/0xBFC8 built). Rate at the title: not yet measured.
- **Movies:** `.STR`, 320x160 (VIRGIN 320x240), MDEC with XA sound, 15 pictures a second (10 sectors a picture).
- **Music:** sequenced (`COMMON/SOUND/BGM`, `VB`) and XA (`PL*/VOICE`); the CD audio track 2 is silent from end to end.
- **Saves:** memory card, `BESLES-00973` from both discs.
- **Languages:** French only.
- **Pads:** digital and analog to be read; one player.

## What the tests wait on

The title module (`TITLE.BIN`, loaded at `0x80190000`, same data addresses on both discs) keeps its state in three bytes:
`0x80194A60` the screen (2 = title menu), `0x80194A61` its step (1 = the menu is up and listens), `0x80194A66` the line chosen
(0 load game, 1 new game, 2 options; the cursor does not wrap). "New game" opens a second menu (normal / easy).
A stage is reached when the RAM holds the code of `STAGE1.BIN` at `0x8011A004`. The intro movies and narration come after that.
The player's x is a 32-bit word of the program's data, `0x800C6A34` on disc 1 and `0x800C69CC` on disc 2: the first street is
being played once holding UP changes it. The two programs differ by `0x68` for this kind of data.

**Seen running** (2026-12-26, Mac mini M4, unmodified, no window, both discs): the legal screen, the warning, the intro movies,
the title menu, "new game", the narration and movies, then Leon and Claire walking in the first street. No unknown dispatch,
no sound underrun. This is a scripted start, not a played game, and it says nothing about speed.

## Measures

First street, standing, ten seconds, both discs alike (2026-12-26, Mac mini M4, no window, the program of `build.sh measure`,
`tools/run/measure_street.py`):

- **One step for two VBlanks**: the pads are read, the task scheduler sleeps and a picture is shown 25 times a second (PAL, 50 VBlanks).
- **Pictures:** 320 x 240, 15 bits, two buffers swapped each step. The room is a flat picture, the characters are 3D.
- **3D:** about 1 980 vertices go through the GTE per step: a 16:9 view has geometry to widen only for the characters; the background
  is a 4:3 picture.
- **Textures:** one image upload (`LoadImage`) every VBlank, 50 a second, in this street (the flames move). `DrawOTag` and
  `PutDispEnv` of the library are not called there: the game sends its drawing lists itself.
- **Host:** 24.9 pictures a second shown, median 40.1 ms, 99th percentile 47 ms, one late picture in ten seconds. A machine that
  renders nothing on a screen: this says nothing about a real window.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4381. The disc is read from `ISO/`, which git ignores.
`DISC=2` for Claire. Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh re2-gen tools/run/generate.sh
tools/heavy_lock.sh re2-build tools/run/build.sh
tools/heavy_lock.sh re2-first tools/run/run.sh build-release tools/run/first_run.py
tools/heavy_lock.sh re2-route tools/run/route.sh first_room.py     # both discs: new game, the first street, a few steps
tools/heavy_lock.sh re2-build tools/run/build.sh measure           # the counting program, in build-measure/ (DISC=2 too)
DIR=build-measure tools/heavy_lock.sh re2-route tools/run/route.sh measure_street.py
```
