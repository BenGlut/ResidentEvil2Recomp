#!/bin/bash
# boot.sh <1|2>: one disc from nothing to a first look (generate, build, run with presses), in one place of the queue.
# The pictures of the run go to logs/disc<n>. Heavy: tools/heavy_lock.sh re2-boot<n> tools/run/boot.sh <n>
set -eo pipefail
cd "$(dirname "$0")/../.."; export DISC="$1"
# A recipe that does not compile must not cost the place in the queue: the run then goes on without the ahead-of-time parts, and says so.
tools/run/generate.sh || { echo "BOOT: generate failed, again without the ahead-of-time parts"; cp logs/generate$DISC.log logs/generate$DISC-aot-failed.log; NOAOT=1 tools/run/generate.sh; }
tools/run/build.sh
RC=0; tools/run/run.sh build-release tools/run/first_run.py 200 40 || RC=$?
rm -rf "logs/disc$DISC"; mv logs/shots "logs/disc$DISC"; cp logs/game.log "logs/disc$DISC/game.log"
[ "$RC" = 0 ] || exit $RC
tools/run/run.sh build-release tools/run/first_room.py || RC=$?
mv logs/shots "logs/disc$DISC/route"; cp logs/game.log "logs/disc$DISC/route/game.log"
exit $RC
