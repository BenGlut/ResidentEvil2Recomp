# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.4.0 (2027-01-01)

- HD Textures now includes default Leon and his W02 weapon on disc 1, made from your own disc, including the coupled face palette.
- The next PLAY rebuilds older generated HD packs once. Claire and disc 2 keep their previous room coverage; other outfits, weapons, enemies and menus are unchanged.
- Validated with nearest filtering on a MacBook Pro M1: 200 consecutive buffer-linked pictures, then five minutes moving in the police hall at 49.75 game steps/s with no new audio underrun or overflow (volume 0; no listening test). An older memory-card save loaded through the game menu. These are source-build measurements, not new kit tests.

## 0.3.2 (2026-12-29)

- Corrected: with **HD Textures** on, small coloured things could lose their colour (a blue mailbox turned grey). Each HD
  backdrop now has up to 255 colours, chosen so that small coloured things count; the few that would still lose one (24 of
  the 1261 of disc 1) keep all their colours.
- The HD pack is made again, once, at the next PLAY: 20 to 35 minutes and about 750 to 770 MB for each disc on a Mac mini M6.
- Newer engine.

## 0.3.1 (2026-12-29)

- Corrected: with **HD Textures** on, 0.3.0 made characters and fire blink, every other picture showing the room without them
  (measured in the window, in two views of the first street, on a Mac). Newer engine; the correction is by rages4calm.
- The HD pack made by 0.3.0 is used as it is: its pictures did not change.

## 0.3.0 (2026-12-28)

- New, off unless you turn it on: **HD Textures (from your disc)**. The rooms (backdrops, the things you walk behind, fire and
  smoke) 4 times larger, made on your computer from your own disc. Characters are unchanged. About 700 MB for each disc.

## 0.2.0 (2026-12-28)

- Unzipping a new version over an older folder now asks to build again, for both programs. Your saves and settings stay.
- Newer engine: the setup also works with a Python that has no certificates, and after the game folder was moved or copied.
  OpenBIOS no longer cuts wrapped messages in games that use two of its text routines.
- macOS: a short sound gap could happen the first time the game met new code, while macOS checked the file just made. The file
  is now checked before the game can reach it.

## 0.1.0 (2026-12-28)

First version.

- The French PlayStation version (SLES-00973 and SLES-10973) as native programs: `Resident_Evil_2_Leon` from disc 1 and
  `Resident_Evil_2_Claire` from disc 2, from one kit. One disc is enough to build and play its own program. Both use the same memory cards.
- The code the game loads while it runs is translated with the rest when the player builds the program.
- No PlayStation BIOS needed: OpenBIOS comes with the kit.
