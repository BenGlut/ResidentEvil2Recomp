# Resident Evil 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 2 tracks, 1 of them CD audio.
- Track 1: 626,706,864 bytes, MD5 9ae727ed4084c15ca4710ae0eff8bd0b, SHA-1 d4ffdfea6fd637ebb493bfa2d599b9d43525384c, CRC-32 f74663fe.
- Serial SLES-00973, volume SLES_00973. Program SLES_009.73: load 0x80010000, entry 0x80073EE8, size 0xF0800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80100800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4381. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh re2-gen tools/run/generate.sh
tools/heavy_lock.sh re2-build tools/run/build.sh
tools/heavy_lock.sh re2-first tools/run/run.sh build-release tools/run/first_run.py
```
