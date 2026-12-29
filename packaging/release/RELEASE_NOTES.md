Resident Evil 2 for the PlayStation, the French version (SLES-00973 and SLES-10973), running as a native program.

**For adults**: a survival horror game with blood and violence.

New in 0.3.2, since 0.3.1:

- **Corrected: with HD Textures on, small coloured things could lose their colour** (a blue mailbox turned grey).
- **The HD pack is made again, once**, at the next PLAY: 20 to 35 minutes for each disc on a Mac mini M6.
- Newer engine.
- **Coming from an older version:** unzip into the same folder, replacing the files, open each program you use and click
  **Generate & rebuild**. The program asks for it by itself. Your saves and settings stay. On macOS unzip in Terminal (see the
  README).

HD Textures (from your disc), new in 0.3.0, is off unless you turn it on in the launcher (Mods). The rooms (backdrops, the things
you walk behind, fire and smoke) 4 times larger, made on your computer from your own disc, in two passes: a filter, then
Real-ESRGAN. Characters, menus, item pictures and films are as before. OpenGL only.

- The first PLAY makes the pack: 20 to 35 minutes for one disc on a Mac mini M6, longer on an older computer. It takes about
  750 to 770 MB for each disc, and making it takes up to about 7 GB of memory (measured on a 12-core Mac mini M6). Pass 2
  downloads Real-ESRGAN once (about 50 MB).
- Small lettering can read less well than in the original (the "NO TRUCKS" sign of the first street).
- The colours are a little duller than the original (4 to 7 % less saturated on six views of the first street).

The kit:

- You build it from your own disc images (.cue and .bin). No game data is included.
- Two programs in one kit: Resident_Evil_2_Leon (disc 1) and Resident_Evil_2_Claire (disc 2). One disc is enough to play its own.
- No BIOS file to find: the free OpenBIOS is built in.
- Keyboard or controller.

Tested on macOS (Apple Silicon), by scripts only, no person has played it yet:

- The 0.3.2 Mac kit unzipped over the public 0.3.1 (Mac mini M6, macOS 27.3.1): both programs asked to be built again, and were
  (opened, then the two commands of **Generate & rebuild** run from the command line). A memory card save and a save state, both
  made with 0.1.0, loaded. Saves stayed; the disc remembered is the last one built, and each program mounts its own.
- PLAY in the launcher made the HD pack again for both discs: 2363 pictures for disc 1 in about 20 minutes, 2345 for disc 2 in
  about 23, up to 6.3 GB of memory (read for disc 2 only). Every room picture of both discs was compared with the original for
  its colours. Claire's new game was played to her first street.
- With HD Textures on, 200 pictures of the window in a row were counted while the player walked down the first street: none came
  back without the characters.
- Five minutes of random play with HD Textures on (the player was alive and moving for 3.9 of them, one death): the console's
  speed (49.7 pictures a second), no gap in the sound, on the computer's own sound device at volume 0.
- A walk from the first street to the police hall with HD Textures on (on a build from the sources).
- Twenty minutes of random play: done with 0.3.0 (no gap on a Mac mini M4; an earlier thirty-minute run of the same kit had one
  short gap, 11 seconds into play, cause not found), not repeated since.

With the 0.1.0 program only: Leon from a new game in Easy mode to the first typewriter, buttons only, room by room.

The Windows and Linux kits are built automatically and were not played. HD Textures was not tried there.
