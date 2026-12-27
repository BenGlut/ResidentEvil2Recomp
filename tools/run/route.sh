#!/bin/bash
# route.sh <route.py> [discs]: play one route with the programs already built, disc after disc. Pictures to logs/disc<n>/<route>.
# Heavy: tools/heavy_lock.sh re2-route tools/run/route.sh first_room.py     (DIR=build-measure: the counting program)
cd "$(dirname "$0")/../.."; R="$1"; shift; NAME="${R%.py}"; RC=0
for d in ${*:-1 2}; do
  lsof -nP -iTCP:4381 -sTCP:LISTEN >/dev/null 2>&1 && { echo "another run of this game is playing: nothing done"; exit 1; }
  mkdir -p "logs/disc$d"; rm -rf "logs/disc$d/$NAME"
  DISC=$d tools/run/run.sh "${DIR:-build-release}" "tools/run/$R" || RC=1
  mv logs/shots "logs/disc$d/$NAME"; cp logs/game.log "logs/disc$d/$NAME/game.log"
  echo "ROUTE $NAME disc$d done, failed so far: $RC"
done
exit $RC
