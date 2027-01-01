Resident Evil 2 for the PlayStation, the French version (SLES-00973 and SLES-10973), running as a native program.

**For adults**: a survival horror game with blood and violence.

New in 0.4.0, since 0.3.2:

- **Default Leon and W02 in HD on disc 1**, made from your own disc, including their coupled face palette. Validated with nearest filtering.
- **The next PLAY rebuilds older generated packs once.** HD Textures is off until turned on in Mods. Existing room pictures remain included.
- Claire and disc 2 keep their previous room-only coverage. Other outfits, weapons, enemies, menus, item pictures and films are unchanged.
- Source build on a MacBook Pro M1: 200 consecutive pictures linked to the actual presented buffers; five minutes moving in the police hall at 49.75 game steps/s, no new audio underrun/overflow (volume 0, no listening test); an older memory-card save loaded through the normal menu.
- New kits, update-over-0.3.2 saves/settings and other platforms still require release trials. Earlier measurements below describe older versions.

HD Textures requires OpenGL. The previous room-only pack took 20 to 35 minutes and about 750 to 770 MB per disc on a Mac mini M6; the complete 0.4.0 pack has not yet been timed. Small lettering on a few signs can read less well and room colours can be a little duller.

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
