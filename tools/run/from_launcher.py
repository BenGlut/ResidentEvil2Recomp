#!/usr/bin/env python3
"""from_launcher.py <kit folder> <label> <disc .cue or -> [script.py[,argument...]]...: open the game of a set-up kit as a player does,
press PLAY in its launcher (the launcher's own script, its window hidden; a picture of it before and after), then run each script against
the running game, and stop it. "-": no disc is given, the launcher must remember it. EXE=Resident_Evil_2_Claire for disc 2. Sound goes to no device.
Heavy: a game run, tools/heavy_lock.sh. Debug port 4381."""
import glob, os, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W = os.path.abspath(f'{HERE}/../..')
from dbg import call, frames

kit, label, cue, scripts = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]
out = f'{W}/logs/shots'; os.makedirs(out, exist_ok=True)
env = dict(os.environ, LNG_TEST_HIDDEN='1', PSX_DEBUG_SERVER='1', PSX_X_INPUT_INJECT_FULL='1', PSX_VSYNC='0',
           SDL_AUDIO_DRIVER='dummy', SDL_AUDIODRIVER='dummy', SDL_AUDIO_DUMMY_TIMESCALE='0.957',
           LNG_SCRIPT=f'wait:90;shot:{out}/{label}-launcher.png;play;wait:120;shot:{out}/{label}-after-play.png')

def listening():
    return subprocess.run(['lsof', '-nP', '-iTCP:4381', '-sTCP:LISTEN'], capture_output=True).returncode == 0

if listening(): sys.exit('FAILED: port 4381 is in use')
command = [f'{kit}/{os.environ.get("EXE", "Resident_Evil_2_Leon")}', '--debug-port', '4381'] + ([] if cue == '-' else ['--disc', cue])
log = open(f'{W}/logs/from-launcher-{label}.log', 'w')
game = subprocess.Popen(command, cwd=kit, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
failed = 0
try:
    limit = time.time() + float(os.environ.get('PLAY_LIMIT', 120))     # longer when PLAY first makes the HD pack
    while not listening():
        if game.poll() is not None or time.time() > limit: sys.exit(f'FAILED: no game after PLAY (exit {game.poll()})')
        time.sleep(1)
    frames(100)
    print(f'{label}: PLAY pressed, the game runs (frame {call("frame")["frame"]})', flush=True)
    for s in scripts:
        name, *arguments = s.split(',')
        r = subprocess.run([sys.executable, f'{HERE}/{name}', *arguments], capture_output=True, text=True, timeout=600)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
        print('\n'.join(l[:220] for l in lines[-6:]), flush=True)
        print(f'{label}: {name} rc {r.returncode}', flush=True)
        failed |= r.returncode != 0
    stats = call('dispatch_stats')
    print(f'{label}: unknown code {stats.get("miss_total")}', flush=True)
finally:
    for s in (signal.SIGTERM, signal.SIGKILL):
        try: os.killpg(game.pid, s)
        except OSError: break
        time.sleep(3); game.poll()
    for _ in range(120):                      # a compiler the game started keeps the port open after it
        if not listening(): break
        time.sleep(0.5)
sys.exit(1 if failed else 0)
