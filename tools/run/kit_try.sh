#!/bin/bash
# kit_try.sh <kit zip> <new folder>: the kit as a new player gets it (macOS). Unpack it, then disc after disc (DISCS, "1 2" by default) the
# two commands the setup window runs (generate, rebuild) from this computer's disc images, and the route to the first room with every program
# built so far. DISCS="2 1" is a player who has disc 2 first and adds disc 1 later.
# The setup window itself is not driven. Heavy: tools/heavy_lock.sh re2-kittry tools/run/kit_try.sh <zip> work/kit-try
set -eo pipefail
source "$(dirname "$0")/env.sh"; Z="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; [ -f "$Z" ] && [ -n "$2" ] || { sed -n 2,4p "$0"; exit 2; }
[ -e "$2" ] && { echo "$2 exists"; exit 1; }; mkdir -p "$2"; T="$(cd "$2" && pwd)"; ditto -x -k "$Z" "$T"
cli() { ( cd "$T" && python3 psxrecomp/psxrecomp_cli.py "$@" --project-root . --no-toolchain-download ); }
BUILT=""
for D in ${DISCS:-1 2}; do
  CUE="$(ls "$W/ISO/disc$D"/*.cue | head -1)"
  if [ $D = 1 ]; then C=game.toml; G=psx-runtime; E=Resident_Evil_2_Leon; else C=Resident_Evil_2_Claire.game.toml; G=psx-runtime-claire; E=Resident_Evil_2_Claire; fi
  cli generate --config $C --disc "$CUE" > logs/kittry-generate$D.log 2>&1 || { tail -20 logs/kittry-generate$D.log; exit 1; }
  cli rebuild --config $C --build-dir build-release --target $G --exe-basename $E > logs/kittry-rebuild$D.log 2>&1 || { tail -20 logs/kittry-rebuild$D.log; exit 1; }
  [ -x "$T/build-release/$E" ] || { echo "no program $E"; ls "$T/build-release" | head; exit 1; }
  echo "disc $D built from the kit"; BUILT="$BUILT $D"
  DIR="$T/build-release" bash tools/run/route.sh first_room.py "$BUILT" 2>&1 | tail -30
done
echo "KIT TRY done"
