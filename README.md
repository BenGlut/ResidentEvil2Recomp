<h1 align="center">Resident Evil 2 Recompiled</h1>

<p align="center">
  <b>The 1998 PlayStation survival horror, both discs, running as native programs on your computer.</b><br>
  The French version, at its original speed, no BIOS to find. Built from <i>your own</i> discs.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/resident-evil-2/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/resident-evil-2/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/resident-evil-2/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/resident-evil-2/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/ResidentEvil2Recomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/ResidentEvil2Recomp?label=version&color=8c2f45" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/ResidentEvil2Recomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/ResidentEvil2Recomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Leon and three zombies in a burning street of Raccoon City, then the owner of the gun shop. A line moves across the picture: the resolution of the console on its left, the recompiled game on its right" width="820">
</p>

<p align="center"><sub>Recorded from this port, played by a script. Left of the line: the resolution of the console. Right: the recompiled game, 4x. The backgrounds are the console's own pictures on both sides.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Both discs, one kit** | **French** |

</div>

<p align="center">

**Languages in the game:** 🇫🇷 French

</p>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/resident-evil-2/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/resident-evil-2/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/resident-evil-2/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/resident-evil-2/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/resident-evil-2/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/resident-evil-2/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/resident-evil-2/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/resident-evil-2/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/resident-evil-2/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/resident-evil-2/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the discs. The game is built on your computer from your disc images.

> [!WARNING]
> **For adults.** A survival horror game that shows blood and violence. The game says it itself when it starts: *Ce jeu contient de
> nombreuses scènes de violence.*

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The French title menu"> | <img src="docs/screenshots/leon.jpg" alt="Leon in the burning street"> | <img src="docs/screenshots/claire.jpg" alt="Claire in the same street"> |
| <img src="docs/screenshots/hall.jpg" alt="The great hall of the police station"> | <img src="docs/screenshots/typewriter.jpg" alt="The save screen of the typewriter, with one save"> | <img src="docs/screenshots/inventory.jpg" alt="Leon picks up an ink ribbon"> |

<p align="center"><sub>Pictures from this port, at four times the original resolution (4x), a new player's setting.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Played** | By a script in Easy mode, from the start of Leon's game to the first save, room by room (nine rooms): after a death the room was started again (twice) |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | Full speed in each of those nine rooms: 49.7 of the game's 50 steps a second, with a new player's settings (4x), on a Mac mini M4; 49.6 or more on a MacBook Pro M1 (measured with 0.1.0). Thirty minutes of random play with 0.2.0 on a Mac mini M4: 49.75 |
| <img src="docs/readme/i-systems.svg" width="24" height="24" alt=""> | **Memory** | The game takes up to 0.23 GB while you play (Mac mini M4, thirty minutes) |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | The music of the police hall is as loud as a second model of the console's sound chip plays the same notes (0.1 dB apart). 0.4.0 with HD Textures on, five minutes on a Mac mini M4 with its own sound device at volume 0: no gap. On a Mac mini M4 (stand-in sound device): twenty minutes with 0.3.0 and HD Textures on, no gap (one short gap in an earlier thirty-minute run of the same kit, cause not found); thirty minutes with 0.2.0, no gap. On a MacBook Pro M1 that was short of memory during other work: 11 short gaps in thirty minutes of 0.2.0. The same check on a Mac mini M4 had no sound gap. Nobody has listened to it yet |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A game saved at a typewriter, then loaded after restarting. A game saved with 0.1.0 loads in 0.2.0, 0.3.2 and 0.4.0 |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **HD rooms** | Off unless you turn on **HD Textures (from your disc)** in the launcher: the backdrops, the things you walk behind, the fire and smoke 4 times larger, made from your own disc (for each disc about 750 to 770 MB and 20 to 35 minutes on a Mac mini M6, up to about 7 GB of memory while it is made; OpenGL). Since 0.4.0, Leon in his default outfit and the weapon W02 on disc 1 are enlarged too (a small difference on screen); other outfits, weapons and enemies, Claire and disc 2 are not yet. An older pack is made again once, at the next PLAY (disc 1: 26 minutes, 750 MB on a Mac mini M4). Small lettering on a few signs reads less well than the original, and the colours are a little duller (4 to 7 % less saturated on six views of the first street) |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | French only: it is the French version of the discs |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

On Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed, sound and a
graphics card were not tested there.

This is an **early version**. Only scripts have played it, on macOS (Apple Silicon), and Leon's first steps with 0.2.0 in the burning street on
a Windows 11 PC (Core i5-6500, Intel HD Graphics 530; speed and sound were not measured there); no person has played it yet, and a real controller
is not tested. The HD rooms are off until you turn them on (see below); no wide screen yet. Tell us how far you get:
[open an issue](https://github.com/BenGlut/ResidentEvil2Recomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | Built from the kit on a Windows 11 PC; the first steps in the street played | Starts on Ubuntu 24.04, not played yet |

All three are on the **[latest release page](https://github.com/BenGlut/ResidentEvil2Recomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/ResidentEvil2`.

### 2. Have your disc images ready

You need the **French PlayStation version**: disc 1 (Leon, SLES-00973) and/or disc 2 (Claire, SLES-10973). Each disc is a `.cue`
file with its **2 `.bin` files** beside it. One disc is enough to play its own story. To make images from your own discs, use
[redumper](https://github.com/superg/redumper) with a CD drive. In the disc catalogues their names are
**`Resident Evil 2 (France) (Disc 1)`** and **`Resident Evil 2 (France) (Disc 2)`**.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer, and the development files of zlib, OpenGL, X11, Wayland and the sound system. The command for Ubuntu 24.04 is below. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

On macOS, if you use a Python from python.org instead, open its `Install Certificates.command` (Applications, Python folder) once **before** the setup. Without certificates the setup
cannot download one of its tools, and the game runs a very small part of its code more slowly.

**Ubuntu 24.04** (tried on a fresh one with the kit of Micro Machines V3: installed, built and started):

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Resident_Evil_2_Leon`** for disc 1, or **`Resident_Evil_2_Claire`** for disc 2
   (on Windows the names end in `.exe`).
2. In the setup window, click **Browse Disc** and choose the `.cue` file of that disc. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait: **about 3 minutes** for the first disc on a Mac mini M4, less for the second. With both
   discs the folder grows to about 2.7 GB.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

To add the other disc later, open the other program in the same folder and do the same with its `.cue` file.

**Coming from an earlier version?** Unzip the new one **into the same folder**, replacing the files, then open each program you use and
click **Generate & rebuild** once in each. Your saves and settings stay. On macOS, do it in Terminal: a double-click on the zip makes a
second folder, and dragging a folder onto one of the same name in the Finder replaces it (adjust the two paths):

```bash
ditto -x -k ~/Downloads/ResidentEvil2Recomp-*-macos-arm64.zip ~/Documents/ResidentEvil2
```

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Both discs use the same cards. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/ResidentEvil2
> ```

## Controls

The buttons of the original pad, on the keyboard. What each does is the game's own screen **Options → Config. touches, type A**:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad Up / Down | `↑` `↓` | Walk forward, step back |
| D-pad Left / Right | `←` `→` | Turn |
| Cross | `X` | Action, confirm, attack while aiming |
| Square | `Z` | Run |
| Circle | `S` | Status screen: health and items |
| Triangle | `A` | Cancel |
| R1 | `W` | Aim; with `↑` or `↓`, attack high or low |
| Start | `Enter` | Options |
| Select | Right `Shift` | Opens the options too |

Every key can be changed in the launcher's **Controller** page.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the French version is supported: SLES-00973 (disc 1) and SLES-10973 (disc 2). Choose the `.cue` file, not a `.bin`, keep the
2 `.bin` files in the same folder with their names unchanged, and use the program that matches the disc: `Resident_Evil_2_Leon`
for disc 1, `Resident_Evil_2_Claire` for disc 2.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/ResidentEvil2Recomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/ResidentEvil2Recomp
```

```bash
cd ResidentEvil2Recomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc 1.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Resident_Evil_2_Leon
```

For disc 2: the configuration `Resident_Evil_2_Claire.game.toml`, with `--target psx-runtime-claire` and
`--exe-basename Resident_Evil_2_Claire`.

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the discs, the rooms and the loaded code work.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `Resident_Evil_2_Claire.game.toml`, `seeds/` | Configuration of the two programs and lists of their functions |
| `aot/` | Where the code loaded while the game runs sits on each disc |
| `tools/` | Checks, the scripts that play the game, measures |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page, studies |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`CHANGELOG.md`](CHANGELOG.md) | How the game works; what each version brought |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[Gregware-p](https://github.com/Gregware-p)**: the character work (default Leon and W02 in HD, 0.4.0).
- **[rages4calm](https://github.com/rages4calm)**: the engine correction that stops HD Textures from making characters blink (0.3.1).
- **[OpenRE](https://github.com/IntelOrca/openre)** and **[biorand](https://github.com/IntelOrca/biorand)**: their work on the game's
  formats helped to understand its rooms. No code of theirs is used.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Capcom. Names and pictures belong to their owners.
No game data is distributed here: use discs you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
