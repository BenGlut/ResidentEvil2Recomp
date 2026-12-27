#!/usr/bin/env python3
"""firstload.py: five minutes from a new game while the game meets all its code for the first time: tour.py's walk (buttons only, CHAIN=1),
with every sound gap written with its clock time (to look it up in macOS's log, rule C70). Empty the program's cache/ before it, or nothing
is new. Stops itself 5 minutes (FIRSTLOAD_MINUTES) after "new game" was chosen: the walk need not end.
Start: SOUND=real PLAYER_VIDEO=1 CHAIN=1 tools/run/run.sh <build folder> tools/run/firstload.py"""
import os, runpy, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dbg
MINUTES = float(os.environ.get('FIRSTLOAD_MINUTES', 5)); plain = dbg.call
t0 = None; last = 0.0; seen = None; gaps = {'before the new game': [0, 0], 'from the new game': [0, 0]}; busy = False

def check():
    global seen
    o = plain('audio_stats')['out']; now = (o['underruns'], o['overflow_drops'])
    if seen and now != seen:
        part = 'from the new game' if t0 else 'before the new game'; g = gaps[part]; g[0] += now[0] - seen[0]; g[1] += now[1] - seen[1]
        print(f'sound event at {time.strftime("%F %T")} ({part}): gaps +{now[0] - seen[0]}, dropped +{now[1] - seen[1]}, fill {o["fill_ms"]:.0f} of {o["target_ms"]:.0f} ms', flush=True)
    seen = now

def stop(why):
    check(); o = plain('audio_stats')['out']
    for part, (n, d) in gaps.items(): print(f'{part}: {n} sound gaps, {d} samples dropped')
    print(f'sound output: active {o["active"]}, mode {o["mode"]}; unknown code {plain("dispatch_stats")["miss_total"]}')
    print(f'end at {time.strftime("%F %T")}: {why}', flush=True); os._exit(0)     # not an exception: the walk would take it for a failed room

def call(cmd, *a, **kw):
    global last, busy
    r = plain(cmd, *a, **kw)
    if not busy and time.time() - last > 0.25:
        busy = True; last = time.time(); check()
        if t0 and time.time() - t0 > MINUTES * 60: stop(f'{MINUTES:g} minutes after the new game')
        busy = False
    return r
dbg.call = call
import steps
shot0 = steps.shot
def shot(name):
    global t0
    p = shot0(name)
    if name == 'new-game-chosen': check(); t0 = time.time(); print(f'new game chosen at {time.strftime("%F %T")}', flush=True)
    return p
steps.shot = shot
try: runpy.run_path(f'{HERE}/tour.py', run_name='__main__')
except SystemExit as e: print(f'the walk ended early: {e}', flush=True)
stop('the walk is over')
