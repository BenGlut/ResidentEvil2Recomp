# Where the pictures are (read from both discs on 2026-12-26; nothing seen in the running game yet)

1. **Backgrounds:** `COMMON/BSS/ROOM*.BSS`, one MDEC picture (bitstream version 3) per 64 KB slot: 1285 on disc 1, 1257 on disc 2, **1268 different** over both.
2. **Full-screen stills that are not TIM:** `COMMON/DATA/*.CPT` (11 files, compressed, format to read: opening and room scenes) and `*.PIX` (raw: typewriter screen, maps, item sheet).
3. **TIM in `COMMON/DATA`:** menus, texts and screens (`.TIM` 246), the 100 item pictures (`.ITP`), the death screens (`.DIE`), save screen (`.TS`).
4. **TIM in room files:** `PL*/RDT/*.RDT` (598 a disc: room effects and objects); **doors:** `COMMON/DOOR/*.DO2` (55).
5. **TIM for characters:** `PL*/PLD/*.PLD` (player), `*.PLW` (weapons), `CDEMD*.EMS` (enemies, about 70 and 90 per disc).
6. **685 different TIM** over both discs; the disc-to-disc repeats are large, so one pack serves both programs.
7. **Films:** 15 `.STR` per disc, 320x160 (VIRGIN 320x240), 15 pictures a second: a film cannot be replaced as textures.
8. **No TIM header in the programs or the 13 parts of `COMMON/BIN`:** a font or cursor kept raw there would only show up in the running game (rule C29).
9. **Open, to measure:** how a decoded background reaches the screen (uploaded to video memory and drawn, or written straight to the screen) decides whether the texture-pack path can see it.
10. **Reuse:** the MDEC decoder of Micro Maniacs (`tools/assets/mmr_stills.py`, branch `hd-0.5.1`), the animation reader of MMV3 (`mmv3_gfx.py`), `shared/hd_missing/`.
