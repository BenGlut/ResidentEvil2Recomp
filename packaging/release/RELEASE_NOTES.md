Resident Evil 2 for the PlayStation, the French version (SLES-00973 and SLES-10973), running as a native program.

**For adults**: a survival horror game with blood and violence.

New since 0.1.0:

- **Coming from 0.1.0:** unzip into the same folder, replacing the files, open each program you use and click **Generate & rebuild**.
  The program now asks for it by itself. Your saves stay. On macOS unzip in Terminal (see the README): Finder would replace the folder,
  saves included.
- macOS: a short sound gap could happen the first time the game met new code. The new code file is now checked by macOS before the game
  can reach it.
- Newer engine: the setup also works with a Python that has no certificates, and after the game folder was moved or copied.

The kit:

- You build it from your own disc images (.cue and .bin). No game data is included.
- Two programs in one kit: Resident_Evil_2_Leon (disc 1) and Resident_Evil_2_Claire (disc 2). One disc is enough to play its own.
- No BIOS file to find: the free OpenBIOS is built in.
- Keyboard or controller.

Tested on macOS (Apple Silicon), by scripts only, no person has played it yet:

- TO CHECK: the kit unzipped over the public 0.1.0, both programs built again, PLAY from the launcher, card save and save state of 0.1.0.
- TO CHECK: five minutes of the updated program, speed and sound.
- TO CHECK: thirty minutes with this engine on an M1.
- With the 0.1.0 program: Leon from a new game in Easy mode to the first typewriter, buttons only; Claire's first street.

The Windows kit starts in an automated test; the Linux kit is built only. Neither was played.
