Resident Evil 2 for the PlayStation, the French version (SLES-00973 and SLES-10973), running as a native program.

**For adults**: a survival horror game with blood and violence.

New in 0.3.0, since 0.2.0:

- **HD Textures (from your disc)**, off unless you turn it on in the launcher (Mods). The rooms (backdrops, the things you walk behind,
  fire and smoke) 4 times larger, made on your computer from your own disc, in two passes: a filter, then Real-ESRGAN. Characters, menus,
  item pictures and films are as before. OpenGL only.
  - The first PLAY makes the pack: about half an hour for one disc on a Mac mini M6, longer on an older computer. It takes about 700 MB
    for each disc, and making it takes up to about 7 GB of memory (measured on a 12-core Mac mini M6). Pass 2 downloads Real-ESRGAN once
    (about 50 MB).
  - Small lettering can read less well than in the original (the "NO TRUCKS" sign of the first street).
- **Coming from 0.2.0 or 0.1.0:** unzip into the same folder, replacing the files, open each program you use and click **Generate & rebuild**.
  The program asks for it by itself. Your saves and settings stay. On macOS unzip in Terminal (see the README).

The kit:

- You build it from your own disc images (.cue and .bin). No game data is included.
- Two programs in one kit: Resident_Evil_2_Leon (disc 1) and Resident_Evil_2_Claire (disc 2). One disc is enough to play its own.
- No BIOS file to find: the free OpenBIOS is built in.
- Keyboard or controller.

Tested on macOS 27.3.1 (Apple Silicon), by scripts only, no person has played it yet:

- The kit unzipped over a 0.2.0 built from the same source as the public one: both programs asked to be built again, and were. PLAY from
  the launcher, then a game saved on the memory card and a save state made with 0.1.0 both loaded. The two commands of **Generate &
  rebuild** were run from the command line.
- HD Textures turned on, PLAY from the launcher: the pack of disc 1 was made (2,363 pictures) and the game drew the first street with it.
  Menus, difficulty choice and status screen show the disc's own pictures.
- Sound and speed, disc 1 with HD Textures on, Mac mini M4 (stand-in sound device): twenty minutes of random play at the console's speed,
  no gap in the sound. An earlier thirty-minute run of the same kit had one short gap, 11 seconds into play; its cause was not found.
- Claire: the same, her pack made by PLAY (2,345 pictures) and drawn in her first street.

With the 0.1.0 program only: Leon from a new game in Easy mode to the first typewriter, buttons only, room by room.

The Windows and Linux kits are built automatically and were not played. HD Textures was not tried there.
