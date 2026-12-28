#!/bin/bash
# kit_update.sh <old kit zip> <new kit zip> <new folder>: the new macOS kit unzipped over a folder set up from the old one, as a player
# does it, both programs, then a fresh setup of the new zip beside it. Install the old kit AFTER the new one was made: that is when the
# build tool would keep the old objects (codegen_setup.c, compile_all_again). The two commands of the setup window are run from the
# command line; the window itself is not driven. What the setup program says is read from its error output.
# Heavy: tools/heavy_lock.sh re2-kitupdate tools/run/kit_update.sh <old.zip> <new.zip> work/kit-update
set -eo pipefail
source "$(dirname "$0")/env.sh"
abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
OLD="$(abs "$1")"; NEW="$(abs "$2")"; [ -f "$OLD" ] && [ -f "$NEW" ] && [ -n "$3" ] || { sed -n 2,6p "$0"; exit 2; }
[ -e "$3" ] && { echo "$3 exists"; exit 1; }; mkdir -p "$3"; T="$(cd "$3" && pwd)"

setup() { # <folder> <disc> <label>: what "Generate & rebuild" runs
  local C=game.toml G=psx-runtime E=Resident_Evil_2_Leon CUE
  [ "$2" = 2 ] && { C=Resident_Evil_2_Claire.game.toml; G=psx-runtime-claire; E=Resident_Evil_2_Claire; }
  CUE="$(ls "$W/ISO/disc$2"/*.cue | head -1)"
  ( cd "$1" && python3 psxrecomp/psxrecomp_cli.py generate --config $C --disc "$CUE" --project-root . --no-toolchain-download \
      && python3 psxrecomp/psxrecomp_cli.py rebuild --config $C --build-dir build-release --target $G --exe-basename $E --project-root . --no-toolchain-download ) \
      > "$W/logs/kitupdate-$3$2.log" 2>&1 || { tail -30 "$W/logs/kitupdate-$3$2.log"; echo "FAILED: setup $3 disc $2"; exit 1; }
  [ -x "$1/build-release/$E" ] || { echo "FAILED: no program $E after setup $3"; exit 1; }
  echo "setup $3 disc $2 done: $(grep -cE 'Building (C|CXX) object' "$W/logs/kitupdate-$3$2.log") objects compiled"
}
says() { # <folder>: what each setup program says when the player opens it (nothing: it goes on to the game)
  local E out
  for E in Resident_Evil_2_Leon Resident_Evil_2_Claire; do
    out="$( (cd "$1" && SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 "$W/tools/run/limit.py" 8 "./$E") 2>&1 | grep -m1 '^codegen_setup:' || true)"
    echo "  $E says: ${out:-(nothing)}"
  done
}
hash_of() { "$(find "$1/build-release" -name psxrecomp-game -type f | head -1)" --codegen-hash; }

mkdir "$T/upd" "$T/new"; ditto -x -k "$OLD" "$T/upd"
echo "== old version $(cat "$T/upd/VERSION"), set up now"; setup "$T/upd" 1 old; setup "$T/upd" 2 old
echo "codegen hash, old: $(hash_of "$T/upd")"; says "$T/upd"
n="$(unzip -Z1 "$NEW" | grep -ciE '\.mcd$|^saves/.|state_[0-9]' || true)"; echo "save files in the new zip: $n"
# The update check looks for a program 300 s older than the build's version file: the old programs must have that age.
a=$(( $(date +%s) - $(stat -f %m "$T/upd/build-release/Resident_Evil_2_Claire") )); [ $a -lt 310 ] && sleep $((310 - a))
ditto -x -k "$NEW" "$T/upd"
echo "== new version $(cat "$T/upd/VERSION") unzipped over it"; says "$T/upd"
setup "$T/upd" 1 upd; echo "after Leon's update:"; says "$T/upd"
setup "$T/upd" 2 upd; echo "after Claire's update:"; says "$T/upd"
echo "codegen hash, updated: $(hash_of "$T/upd")"
ditto -x -k "$NEW" "$T/new"; echo "== fresh setup of the new zip"; setup "$T/new" 1 new; setup "$T/new" 2 new
echo "codegen hash, fresh: $(hash_of "$T/new")"
for E in Resident_Evil_2_Leon Resident_Evil_2_Claire; do
  u="$T/upd/build-release/$E"; f="$T/new/build-release/$E"
  echo "$E: updated $(stat -f %z "$u") bytes, fresh $(stat -f %z "$f") bytes, bytes that differ: $( (cmp -l "$u" "$f" 2>/dev/null || true) | wc -l | tr -d ' ')"
done
echo "== the updated programs play"; DIR="$T/upd/build-release" bash tools/run/route.sh first_room.py " 1 2" 2>&1 | tail -30
echo "KIT UPDATE done"
