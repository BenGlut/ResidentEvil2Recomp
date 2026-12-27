#!/usr/bin/env python3
"""limit.py <seconds> <command...>: run the command, and stop it with everything it started when it is still running after <seconds>.
For a job in a queue that others wait in."""
import os, signal, subprocess, sys, time
p = subprocess.Popen(sys.argv[2:], start_new_session=True)
try: sys.exit(p.wait(int(sys.argv[1])))
except subprocess.TimeoutExpired:
    print(f'TIME LIMIT of {sys.argv[1]} s: stopped', flush=True)
    for s in (signal.SIGTERM, signal.SIGKILL):
        try: os.killpg(p.pid, s)
        except OSError: break              # nothing left in the group (macOS answers "not permitted" for a group of ended processes)
        time.sleep(10); p.poll()
    sys.exit(124)
