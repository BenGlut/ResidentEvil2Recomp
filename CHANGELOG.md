# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.2.0 - not released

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
