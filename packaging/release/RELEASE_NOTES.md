Resident Evil 2 for the PlayStation, the French version (SLES-00973 and SLES-10973), running as a native program.

**For adults**: a survival horror game with blood and violence.

New since 0.1.0:

- **Coming from 0.1.0:** unzip into the same folder, replacing the files, open each program you use and click **Generate & rebuild**.
  The program now asks for it by itself. Your saves and settings stay. On macOS unzip in Terminal (see the README).
- macOS: a short sound gap could happen the first time the game met new code. The new code file is now checked by macOS before the game
  can reach it. Our tests did not show a gap that this removes.
- Newer engine: the setup also works with a Python that has no certificates, and after the game folder was moved or copied (both not
  tested on this game).

The kit:

- You build it from your own disc images (.cue and .bin). No game data is included.
- Two programs in one kit: Resident_Evil_2_Leon (disc 1) and Resident_Evil_2_Claire (disc 2). One disc is enough to play its own.
- No BIOS file to find: the free OpenBIOS is built in.
- Keyboard or controller.

Tested on macOS 27.3.1 (Apple Silicon M4 and M6), by scripts only, no person has played it yet:

- The kit unzipped over the public 0.1.0: both programs asked to be built again, and were. PLAY from the launcher, then a game saved on
  the memory card with 0.1.0 and a save state made with 0.1.0 both loaded. Cards and states unchanged; in the settings, only the remembered
  disc path moved to disc 2, built last. The two commands of **Generate & rebuild** were run from the command line.
- Thirty minutes of random play with the 0.2.0 kit: 49.75 of the game's 50 steps a second (slowest half minute 49.71), no sound gap,
  on a stand-in sound device that takes the sound at its normal speed.
- Claire: a new game to the first street.

Also: on a MacBook Pro M1 that was short of memory during other work, thirty minutes with a build of the same code had 11 short sound
gaps, and one half minute at 47 steps a second.

With the 0.1.0 program only: Leon from a new game in Easy mode to the first typewriter, buttons only, room by room.

The Windows and Linux kits are built automatically and were not played.
