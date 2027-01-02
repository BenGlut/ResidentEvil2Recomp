Resident Evil 2 for the PlayStation, the French version (SLES-00973 and SLES-10973), running as a native program.

**For adults**: a survival horror game with blood and violence.

New in 0.4.0, since 0.3.2:

- **Leon in his default outfit and the weapon W02 are in HD on disc 1**, with **HD Textures** on, made from your own disc (character work: Gregware-p). The difference on him is small; on the weapon it is hard to see.
- The next PLAY makes an older HD pack again, once. HD Textures stays off until you turn it on in Mods.
- Only this: Claire, disc 2, other outfits and weapons, enemies, menus, item pictures and films are unchanged. They come later.

HD Textures requires OpenGL. On a Mac mini M4 the disc 1 pack took 26 minutes and 750 MB, the disc 2 pack 27 minutes and 736 MB, the start of the game included in both. Memory used while it is made was not measured for this version. Small lettering on a few signs can read less well and room colours can be a little duller.

The kit:

- You build it from your own disc images (.cue and .bin). No game data is included.
- Two programs in one kit: Resident_Evil_2_Leon (disc 1) and Resident_Evil_2_Claire (disc 2). One disc is enough to play its own.
- No BIOS file to find: the free OpenBIOS is built in.
- Keyboard or controller.

Tested with the 0.4.0 kits, by scripts only, no person has played it yet:

- macOS (Mac mini M4, macOS 27.3.1): the kit unzipped over the public 0.3.2. Both programs asked to be built again and were (the two commands of **Generate & rebuild**, run from the command line). Memory cards and saves stayed as they were; the disc remembered is the last one built. A card save and a save state made with 0.1.0 loaded.
- PLAY in the launcher made the disc 1 pack again: 2366 pictures. The old pack of this test held one room only. One short gap in the sound was counted in each of the two runs that made a pack.
- With HD Textures on, 200 pictures of the window in a row were counted while the player walked down the first street: none came back without the characters.
- Five minutes of random play with HD Textures on (the player was alive and moving for 4.3 of them, two deaths): 49.75 of the game's 50 steps a second, no gap in the sound, on the computer's own sound device at volume 0. Nobody listened.
- A walk from the first street to the police hall with HD Textures on. In another run, a game saved at the hall's typewriter (disc 1, Leon) was loaded after a restart and played on.
- PLAY on disc 2 made its pack again too (2345 pictures, 27 minutes, 736 MB); Claire's new game was played to her first street.
- Linux (Ubuntu 24.04, x86-64, in a container on a Mac): built with one click and played by itself to the title screen. Speed, sound, a graphics card and HD Textures were not tested.
- Windows 11 (a Core i5-6500 PC): disc 1 built and the game started, up to its load screen. Speed, sound and HD Textures were not tested; the build was run from the command line, not from the setup window.

With the 0.1.0 program only: Leon from a new game in Easy mode to the first typewriter, buttons only, room by room.

The Windows and Linux kits are built automatically and were not played. HD Textures was not tried there.
