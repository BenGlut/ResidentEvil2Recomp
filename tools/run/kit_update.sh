#!/bin/bash
# kit_update.sh <old kit zip> <new kit zip or -> <new folder>: the new macOS kit unzipped over a folder set up from the old one, as a
# player does it, on one Mac (rule C78): the old version set up and played once from its launcher; a memory card and a save state made by
# that version put where the game keeps them; the new zip over it; what each setup program then says (and a picture of its window);
# "Generate & rebuild" for both discs; saves and settings untouched; PLAY from the launcher, the card save loaded from the game's menu,
# the old state loaded; five minutes of speed and sound. "-" stops after the old version (a trial of this script).
# Sound: the stand-in device, which takes it at the normal speed (rule C46: over SSH a mini's real device may take nothing); SOUND=real
# for the computer's own device at volume 0.
# Install the old kit AFTER the new one was made: that is when the build tool would keep the old objects (codegen_setup.c,
# compile_all_again). The two commands of "Generate & rebuild" are run from the command line; the setup window is not clicked.
# The card and the state are read from logs/states-010/ (card1.mcd, state_*, saved-1.txt: "room x z"), made by the old version.
# HDPACK=<folder of a disc 1 HD pack>: the old version runs with HD Textures on and that pack; blink.py counts before and after the update
# the pictures of the first street that lack the characters, and the pack must come through the update untouched.
# In two jobs when one would be too long: "-" for the new zip sets up and plays the old version, then RESUME=1 with both zips goes on.
# STOP=setup stops once the new version is built, when PLAY has a long job of its own (a new HD pack).
# Heavy: tools/heavy_lock.sh re2-kitupdate tools/run/kit_update.sh <old.zip> <new.zip> work/kit-update
set -eo pipefail
source "$(dirname "$0")/env.sh"
abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
OLD="$(abs "$1")"; NEW="$2"; [ "$NEW" = - ] || NEW="$(abs "$2")"
[ -f "$OLD" ] && [ -n "$3" ] && { [ "$NEW" = - ] || [ -f "$NEW" ]; } || { sed -n 2,9p "$0"; exit 2; }
if [ -z "${RESUME:-}" ]; then [ -e "$3" ] && { echo "$3 exists"; exit 1; }; else [ -f "$3/kept.before" ] || { echo "$3 holds no old version"; exit 1; }; fi; mkdir -p "$3"; T="$(cd "$3" && pwd)"; K="$T/upd"; CARDS="$W/logs/states-010"
[ -f "$CARDS/card1.mcd" ] || { echo "no $CARDS/card1.mcd"; exit 1; }; cp "$CARDS/saved-1.txt" logs/saved-1.txt
CUE1="$(ls "$W/ISO/disc1"/*.cue | head -1)"; rm -rf logs/shots logs/gate-shots; mkdir -p logs/shots logs/gate-shots

setup() { # <disc> <label>: what "Generate & rebuild" runs
  local C=game.toml G=psx-runtime E=Resident_Evil_2_Leon CUE t
  [ "$1" = 2 ] && { C=Resident_Evil_2_Claire.game.toml; G=psx-runtime-claire; E=Resident_Evil_2_Claire; }
  CUE="$(ls "$W/ISO/disc$1"/*.cue | head -1)"; t=$(date +%s)
  ( cd "$K" && python3 psxrecomp/psxrecomp_cli.py generate --config $C --disc "$CUE" --project-root . --no-toolchain-download \
      && python3 psxrecomp/psxrecomp_cli.py rebuild --config $C --build-dir build-release --target $G --exe-basename $E --project-root . --no-toolchain-download ) \
      > "$W/logs/kitupdate-$2$1.log" 2>&1 || { tail -30 "$W/logs/kitupdate-$2$1.log"; echo "FAILED: setup $2 disc $1"; exit 1; }
  [ -x "$K/build-release/$E" ] || { echo "FAILED: no program $E after setup $2"; exit 1; }
  echo "setup $2 disc $1 done in $(( $(date +%s) - t )) s: $(grep -cE 'Building (C|CXX) object' "$W/logs/kitupdate-$2$1.log") objects compiled"
}
says() { # <label>: what each setup program says when the player opens it (nothing: it goes on to the game), with a picture of its window
  local E out
  for E in Resident_Evil_2_Leon Resident_Evil_2_Claire; do
    out="$( (cd "$K" && LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:90;shot:$W/logs/gate-shots/$1-$E.png;quit" SDL_AUDIODRIVER=dummy \
             python3 "$W/tools/run/limit.py" 20 "./$E") 2>&1 | grep -m1 '^codegen_setup:' || true)"
    echo "  $E says: ${out:-(nothing)}"
  done
}
# what the player keeps: every memory card, save state and settings file of the folder, with its content
kept() { (cd "$K" && for p in saves build-release/saves settings.toml build-release/settings.toml build-release/mods/state.toml; do
  if [ -e "$p" ]; then find "$p" -type f -print0; fi; done | sort -z | xargs -0 md5 -r); }

packsum() { (cd "$K/build-release/mods/texture-packs/SLES-00973-dualpass" && find . -type f -exec stat -f '%m %z %N' {} + | sort | md5 -q); }
blink() { # <label>: HD Textures on, is every picture of the walk drawn whole? Keeps the count and eight consecutive pictures.
  PLAYER_VIDEO=1 PSX_PRESENT_SHOT_BURST=200 DIR="$K/build-release" bash tools/run/route.sh blink.py 1 > "logs/kitupdate-blink-$1.log" 2>&1 || echo "FAILED: the blink count $1"
  echo "  $1: $(grep -hE '^HD |^BLINK|^FAILED' "logs/kitupdate-blink-$1.log" | tr '\n' ' ')"
  local i=0 n; mkdir -p "$T/sheet"
  for n in 100 101 102 103 104 105 106 107; do i=$((i + 1)); cp logs/disc1/blink/walk/b_${n}_r_f*.png "$T/sheet/$i.png" || true; done
  ffmpeg -v error -y -framerate 1 -i "$T/sheet/%d.png" -vf "scale=480:-1,tile=2x4" -frames:v 1 -q:v 3 "logs/kitupdate-blink-$1.jpg" || echo "no sheet $1"
  rm -rf "$T/sheet" logs/disc1/blink/walk
  grep -q '^BLINK' "logs/kitupdate-blink-$1.log"      # no count: the caller decides
}

settings() { (cd "$K" && for p in settings.toml build-release/settings.toml build-release/mods/state.toml; do
  if [ -f "$p" ]; then echo "== $p"; cat "$p"; fi; done); }
if [ -z "${RESUME:-}" ]; then
mkdir "$K"; ditto -x -k "$OLD" "$K"
echo "== old version $(cat "$K/VERSION"), set up now"; setup 1 old; setup 2 old
if [ -n "${HDPACK:-}" ]; then
  M="$K/build-release/mods"; mkdir -p "$M/texture-packs"; cp -cR "$HDPACK" "$M/texture-packs/SLES-00973-dualpass"
  printf 'format_version = 2\n\n[[package]]\nid = "resident-evil-2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "resident-evil-2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$M/state.toml"
  packsum > "$T/pack.before"
fi
python3 tools/run/from_launcher.py "$K" old "$CUE1"
S=saves; [ -f "$K/$S/card1.mcd" ] || S=build-release/saves; [ -f "$K/$S/card1.mcd" ] || { echo "FAILED: the game made no card"; exit 1; }
echo "the game keeps its cards in: $S"
cp "$CARDS/card1.mcd" "$K/$S/card1.mcd"; mkdir -p "$K/$S/openbios"; cp "$CARDS"/state_* "$K/$S/openbios/"
if [ -n "${HDPACK:-}" ]; then blink before || true; fi
settings > "$T/settings.before"; kept > "$T/kept.before"; echo "kept files: $(wc -l < "$T/kept.before" | tr -d ' ')"
fi
if [ -n "${RECOUNT:-}" ]; then blink before || { echo "FAILED: no count before: the old version stays"; exit 1; }
  settings > "$T/settings.before"; kept > "$T/kept.before"; fi
if [ "$NEW" = - ]; then cp logs/shots/*.png logs/gate-shots/ 2>/dev/null || true; find "$K" -maxdepth 3 \( -name '*.toml' -o -name '*.mcd' \) -newer "$OLD" | sed "s|$K/||"; echo "OLD ONLY done"; exit 0; fi

n="$(unzip -Z1 "$NEW" | grep -v '^psxrecomp/runtime/tests/' | grep -ciE '\.mcd$|^saves/.|state_[0-9]' || true)"; echo "save files in the new zip: $n"
# The update check looks for a program 300 s older than the build's version file: the old programs must have that age.
a=$(( $(date +%s) - $(stat -f %m "$K/build-release/Resident_Evil_2_Claire") )); [ $a -lt 310 ] && sleep $((310 - a))
ditto -x -k "$NEW" "$K"
echo "== new version $(cat "$K/VERSION") unzipped over it"; says unzipped
setup 1 upd; echo "after Leon's update:"; says leon-updated
setup 2 upd; echo "after Claire's update:"; says both-updated
kept > "$T/kept.after"; if diff "$T/kept.before" "$T/kept.after" > "$T/kept.diff"; then echo "saves, states and settings: unchanged by the update"; else echo "CHANGED by the update:"; cat "$T/kept.diff"; settings > "$T/settings.after"; diff "$T/settings.before" "$T/settings.after" || true; fi
if [ -n "${HDPACK:-}" ]; then
  if [ "$(packsum)" = "$(cat "$T/pack.before")" ]; then echo "HD pack: untouched by the update"; else echo "HD pack: CHANGED by the update"; fi
fi
echo "codegen hash, updated: $("$(find "$K/build-release" -name psxrecomp-game -type f | head -1)" --codegen-hash)"
if [ "${STOP:-}" = setup ]; then echo "KIT UPDATE built"; exit 0; fi
echo "== PLAY from the launcher, updated: the card save from the menu, then the old state"
python3 tools/run/from_launcher.py "$K" updated - load.py || echo "FAILED: card save after the update"
python3 tools/run/from_launcher.py "$K" updated-state - old_state.py,11,200 || echo "FAILED: old state after the update"     # its own launch: it starts from the title
cp logs/shots/*.png logs/gate-shots/ 2>/dev/null || true
if [ -n "${HDPACK:-}" ]; then
  if [ "$(packsum)" = "$(cat "$T/pack.before")" ]; then echo "HD pack: still untouched after PLAY"; else echo "HD pack: CHANGED after PLAY"; fi
  blink after || true
fi
echo "== five minutes, speed and sound, updated program"
SOAK_MINUTES=5 PLAYER_VIDEO=1 DIR="$K/build-release" bash tools/run/route.sh soak.py 1 > logs/kitupdate-soak.log 2>&1; echo "soak rc $?"
grep -E "VBlanks|sound event|^FAILED|sound output|unknown dispatches|TIME LIMIT" logs/kitupdate-soak.log | cut -c1-300 || true
grep -m1 "texture pack" logs/disc1/soak/game.log | cut -c1-200 || true
echo "KIT UPDATE done"
