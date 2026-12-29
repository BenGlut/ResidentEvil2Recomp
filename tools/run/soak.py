#!/usr/bin/env python3
"""soak.py <minutes>: play at normal speed, without a pause and without help, for <minutes>: first_room.py's way to the street, then random
moves with the pad. A dead player comes back to the title, and a new game starts from there.
Every 30 seconds: VBlanks a second, sound gaps, unknown code, code run by the interpreter, the game's memory, and what the computer itself
had at that moment (free and compressed memory, swap, load), so that a gap can be tied to a cause or not. After each move, a change of the
gap or dropped counter is written at once ("sound event": the move, the frame, the output's fill and rate correction, the longest answer of
the game since the move before), with the clock time (rule C70: to look it up in the machine's own log); each half minute also gives the lowest fill seen and that longest answer. Fails on a stop, a half minute under
49 VBlanks a second (the game is PAL: 50), a sound gap, unknown code, a whole run without sound, a sound output that is not running and
pulling, or a device that did not take as much sound as the run lasted (steps.SOUND_FLOOR): without that, "no gap" says nothing. Over SSH
on a Mac the real device takes nothing.
Played (rule C98): a half minute counts when the player was alive and moved in it; the last line says how many minutes that is.
"Heard" is what the game's mix carried (the first tap): with SOUND=real the volume is 0, so the device takes silence on purpose.
Start: tools/heavy_lock.sh re2-soak tools/run/route.sh soak.py 1     (SOAK_MINUTES, 30 by default; the number is the disc)"""
import os, random, re, runpy, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import SOUND_FLOOR, call, frame, frames, put, ram, report, say, shot, sound_count as sound
from dbg import LONGEST

MINUTES = float(sys.argv[1] if len(sys.argv) > 1 else os.environ.get('SOAK_MINUTES', 30)); random.seed(1998)
def to_street():
    g = runpy.run_path(f'{HERE}/first_room.py'); return g['title'], g['X']
title, X = to_street()
def player(): return ram(X, 12), int.from_bytes(ram(X - 0x38 + 0x156, 2), 'little', signed=True)    # place, health
print('title code still in memory in the street:', title())
assert not title(), 'the title module stays in memory during play: it cannot tell that the game went back to the title'

def memory():
    pid = subprocess.check_output(['lsof', '-t', '-iTCP:4381', '-sTCP:LISTEN'], text=True).split()[0]
    return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024

def machine(before):
    """The computer's memory and load now; the swapped pages are those written since the line before. macOS only."""
    if sys.platform != 'darwin': return '', 0
    s = subprocess.check_output(['vm_stat'], text=True); page = int(re.search(r'page size of (\d+)', s).group(1))
    n = {k: int(v) for k, v in re.findall(r'^"?([^:"\n]+)"?:\s+(\d+)\.', s, re.M)}
    swap = re.search(r'used = ([\d.,]+)M', subprocess.check_output(['sysctl', '-n', 'vm.swapusage'], text=True)).group(1)
    mb = lambda *k: sum(n[x] for x in k) * page >> 20
    return (f'machine: free {mb("Pages free", "Pages speculative")} MB, compressed {mb("Pages occupied by compressor")} MB, swap {swap} MB, '
            f'swapped out +{(n["Swapouts"] - before) * page >> 20 if before else 0} MB, load {os.getloadavg()[0]:.1f}', n['Swapouts'])

# (buttons, frames, weight): walking and running, turns, shots (R1 aims, CROSS fires), the action button, the inventory, and doing nothing
MOVES = [('UP', 80, 6), ('UP+SQUARE', 80, 5), ('LEFT', 25, 3), ('RIGHT', 25, 3), ('DOWN', 40, 1), ('CROSS', 8, 4), ('R1', 40, 2),
         ('R1+CROSS', 30, 2), ('START', 8, 1), ('TRIANGLE', 8, 1), ('CIRCLE', 8, 1), ('', 100, 2)]
def output(): return call('audio_stats')['out']
_, swapped = machine(0); out0 = output(); lowest = 999.0; longest = 0.0; LONGEST[0] = 0.0
t0 = last = time.time(); f0 = f1 = frame(); s0 = s1 = sound(); bad = []; n = 0; slowest = 99; games = 1
place = player()[0]; moved = False; played = 0.0
while time.time() - t0 < MINUTES * 60:
    if title():
        put(1); frames(50); games += 1; say('back at the title: new game', games); title, X = to_street()
    keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
    put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(8)
    here, health = player(); moved = moved or (here != place and health >= 0 and not title()); place = here
    now = time.time(); o = output(); lowest = min(lowest, o['fill_ms']); longest = max(longest, LONGEST[0])
    if o['underruns'] != out0['underruns'] or o['overflow_drops'] != out0['overflow_drops']:
        print(f'sound event at {time.strftime("%F %T")}, {now - t0:6.1f} s, frame {frame()}, after "{keys}": gaps +{o["underruns"] - out0["underruns"]}, dropped '
              f'+{o["overflow_drops"] - out0["overflow_drops"]}, fill {o["fill_ms"]:.0f} of {o["target_ms"]:.0f} ms, correction {o["correction"]:+.4f}, '
              f'longest answer {LONGEST[0] * 1000:.0f} ms, game {games}', flush=True)
    out0 = o; LONGEST[0] = 0.0
    if now - last < 30: continue
    played += (now - last) * moved; moved = False
    f, snd, d = frame(), sound(), call('dispatch_stats'); host, swapped = machine(swapped); v = (f - f1) / (now - last); slowest = min(slowest, v); n += 1
    print(f'{time.strftime("%T")} {now - t0:6.0f} s  {v:5.2f} VBlanks a second  underruns {snd[0] - s1[0]}  dropped {snd[1] - s1[1]}  heard {(snd[2] - s1[2]) / 44100:5.1f} s  '
          f'unknown {d["miss_total"]}  interpreted {call("dirty_ram_stats").get("insns_run")}  {memory()} MB  game {games}  {host}  output: fill {o["fill_ms"]:.0f} ms, lowest {lowest:.0f}, correction {o["correction"]:+.4f}, '
          f'longest answer {longest * 1000:.0f} ms', flush=True)
    lowest = 999.0; longest = 0.0
    if v < 49: bad.append(f'{v:.1f} VBlanks a second at {now - t0:.0f} s')
    if snd[0] != s1[0]: bad.append(f'{snd[0] - s1[0]} sound underruns before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    if n % 4 == 0: shot(f'soak-{n // 4:02d}')
    last, f1, s1 = now, f, snd
played += (time.time() - last) * moved
d = time.time() - t0; end = sound(); heard = (end[2] - s0[2]) / 44100; taken = end[3] - s0[3]
if not heard: bad.append('no sound in the whole run')
if not SOUND_FLOOR <= taken / d <= 1.02: bad.append(f'the sound device took {taken:.0f} s of sound in {d:.0f} s: gaps cannot be told from this run')
out = call('audio_stats')['out']; print(f'sound output: active {out["active"]}, mode {out["mode"]}, took {taken / d:.3f} of the run')
print(f'{d / 60:.1f} minutes, {(frame() - f0) / d:.2f} VBlanks a second, slowest half minute {slowest:.2f}, {games} games, sound heard {heard:.0f} s, taken by the device {taken:.0f} s of {d:.0f}')
print(f'played {played / 60:.1f} of {d / 60:.1f} minutes, {games - 1} deaths, sound heard {heard:.0f} s')
report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
