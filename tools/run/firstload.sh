#!/bin/bash
# firstload.sh (macOS): the same five minutes from a new game twice, on an empty code cache each time, with a real sound device at volume 0:
# first with the compiler script of the engine before "load a new shard once before publishing it", then with the pinned engine's. The
# program is the same (build-release/); only its overlay_toolchain/compile_overlays.py differs. Then macOS's log of each run is read
# (STALLS: the machines' stalls.py; without it, only the counts below are made). Needs logs/maps (tour.py's) and no other run of the game.
# usage: firstload.sh <old compile_overlays.py> [stalls.py]
cd "$(dirname "$0")/../.."; OLD="$1"; STALLS="${2:-}"; [ -f "$OLD" ] || { echo "usage: firstload.sh <old compile_overlays.py> [stalls.py]"; exit 2; }
echo "macOS $(sw_vers -productVersion), $(sysctl -n machdep.cpu.brand_string), $(hostname)"
[ -d logs/saves-before-firstload ] || cp -R saves-test logs/saves-before-firstload
rm -rf build-old; cp -R build-release build-old; cp "$OLD" build-old/overlay_toolchain/compile_overlays.py
for d in build-old build-release; do echo "$d: the file is loaded before it is published: $(grep -c '_first_load_before_publication(staged)' $d/overlay_toolchain/compile_overlays.py | sed 's/^0$/no/;s/^[1-9].*/yes/')"; done
for d in build-old build-release; do
  rm -rf $d/cache $d/overlay_captures.json*; mkdir -p logs/maps; cp logs/maps-start/*.json logs/maps/
  T0=$(date '+%F %T'); echo "== $d from $T0"
  PLAYER_VIDEO=1 SOUND=real CHAIN=1 python3 tools/run/limit.py 700 tools/run/run.sh $d tools/run/firstload.py > logs/firstload-$d.log 2>&1; echo "run rc $?"
  T1=$(date '+%F %T'); echo "== $d to $T1"
  grep -E "new game chosen|sound event|sound gaps|sound output|^end at|walk ended|TIME LIMIT|the game did not" logs/firstload-$d.log | cut -c1-220
  grep -c "the game says room" logs/firstload-$d.log | sed 's/^/rooms entered: /'; echo "new code files: $(find $d/cache -name '*.so' -o -name '*.dylib' | wc -l | tr -d ' ')"
  cp logs/game.log logs/firstload-$d-game.log
  [ -n "$STALLS" ] || continue
  python3 - "$STALLS" "$T0" "$T1" <<'P'
import datetime as D, importlib.util, re, subprocess, sys
spec = importlib.util.spec_from_file_location('stalls', sys.argv[1]); s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
t0, t1 = (D.datetime.strptime(x, '%Y-%m-%d %H:%M:%S') for x in sys.argv[2:4]); half = int((t1 - t0).total_seconds() / 2) + 1
s.main('wall-e', (t0 + D.timedelta(seconds=half)).strftime('%Y-%m-%d %H:%M:%S'), half)          # "wall-e" in stalls.py: this computer
# the longest wait of the thread that shows the pictures, for a new file's check
out = subprocess.run(['/usr/bin/log', 'show', '--style', 'compact', '--start', sys.argv[2], '--end', sys.argv[3]], capture_output=True, text=True, errors='replace').stdout
pictures, waits, start = set(), [], None
for l in out.splitlines():
    m = s.LINE.match(l)
    if not m: continue
    if s.MARK in l: pictures.add(m[4])
    b = s.NEW.search(l)
    if b: start = (D.datetime.strptime(m[1], '%Y-%m-%d %H:%M:%S.%f'), m[4], b[1])
    elif start and 'GK evaluateScanResult' in l: waits.append((start, (D.datetime.strptime(m[1], '%Y-%m-%d %H:%M:%S.%f') - start[0]).total_seconds() * 1000)); start = None
mine = [(t, f, ms) for (t, tid, f), ms in waits if tid in pictures]
print(f'checks of a new file: {len(waits)}, longest {max((ms for _, ms in waits), default=0):.0f} ms; asked by the thread that shows the pictures: {len(mine)}, longest wait of that thread {max((ms for *_, ms in mine), default=0):.0f} ms')
for t, f, ms in mine: print('  ', t.time().isoformat('milliseconds'), f, f'{ms:.0f} ms')
P
done
rm -rf saves-test && cp -R logs/saves-before-firstload saves-test && rm -rf logs/saves-before-firstload build-old
