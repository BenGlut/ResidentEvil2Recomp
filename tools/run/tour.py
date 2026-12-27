#!/usr/bin/env python3
"""tour.py: from the first street of a new game, walk door after door (rooms.py) to a room with a typewriter, take the ink ribbon beside
it and save, on the game's "facile" setting (DIFFICULTY=normal for the other one). The pad does the walking: the script reads the player's place and direction in memory, plans a way round the room's
collision shapes and presses the buttons. Pictures in logs/shots.
The proof of a release is this run as it is: buttons only, NO write into the game. It fails where the walk fails.
EXPLORE=1 is for finding the way and code nobody translated, and proves nothing about playing. It maps each room with the game's own
collision (the player is put on a point; a point the game does not push them off is free), keeps the maps and the places where the action
button answers in logs/maps, and writes health back to 200 when it falls under 200. After mapping the way to a door, the state from before
is loaded and the way is walked with the pad. Where the walk still fails the player is put in front of the door. All writes are counted and
said at the end. A run without EXPLORE walks by those maps with the pad only.
Exploring keeps a state in slot 1 after each door; RESUME=1 (with EXPLORE=1) starts again from the last one. DIRECT=1 goes to
each door by writing the position before anything else: no walk, no map.
CHAIN=1 is the proof when the zombies are too much for the script: see the comment by CHAIN.
To work on one room: MAKE=1 keeps a state at the entry of every room (slot 3 for the first, and so on); LAB=<room> TRIES=3
then loads that room's state and walks it as the proof does, buttons only, as many times as asked. Neither run is the proof.
Start: tools/heavy_lock.sh re2-route-tour tools/run/route.sh tour.py 1     (disc 1: the addresses of disc 2 are not checked)"""
import heapq, json, math, os, runpy, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps import W, call, fail, frames, pixels, press, put, ram, report, same, say, shot

DISC = os.environ.get('DISC', '1')
os.environ.setdefault('DIFFICULTY', 'easy')                  # the game's own "facile", chosen with the pad on its menu
start = runpy.run_path(f'{HERE}/first_room.py'); P = start['X'] - 0x38
sys.argv = ['rooms', DISC]; R = runpy.run_path(f'{HERE}/rooms.py'); ROOMS = R['rooms']()
FILES = {name[4:7]: (lba, size) for name, lba, size in R['folder'](f'PL{int(DISC) - 1}', 'RDT') if name.startswith('ROOM')}
writes = 0; placed = []; probes = 0; EXPLORE = os.environ.get('EXPLORE') == '1'; DIRECT = EXPLORE and os.environ.get('DIRECT') == '1'
MAPS = f'{W}/logs/maps'; os.makedirs(MAPS, exist_ok=True); GRID = 250

# Points to run through, room by room (disc 1), read off the drawing of each room's collision shapes: the path finder does not see that an
# alley goes over two flights of stairs, and a zombie that stood on a point made it look closed. A room not named here is mapped and searched.
# ('climb', ways): at the point before it, face one of these ways (0 = +x, 1024 = -z, 2048 = -x).
WAY = {
    '100': [(11500, -1850), (1600, -1200), (-8250, -1200), (-12850, -2700), (-16150, -2950), (-16800, -6100), (-17130, -10100),
            (-17130, -15300), (-18100, -18500)],
    '101': [(-18000, -13700), (-20100, -17200), (-21100, -19650), (-21100, -22800), (-23100, -23500)],
    # The gate stays shut until the south end of the alley has been walked into (the room's script: flag 5/8, then flag 4/0x87).
    '102': [(-18000, 20200), (-12700, 20200), (-12700, 14000), (-12500, 8000), (-12200, 1000), (-12200, -2600), (-12200, 1000),
            (-12500, 8000), (-12800, 14950), (-16500, 14950), (-24000, 15200)],
    '118': [(-9900, -5500), (-9900, -15500), (-9900, -19600), (-20800, -19600), (-20800, -8500), (-20800, -6400), ('climb', 2048),
            (-22700, -6500), ('climb', (2048, 1024)), (-24500, -6600), (-24500, -12000), (-24600, -23500)],
    '119': [(-6800, -20600), (12900, -20600)],
    '11A': [(-5000, -800), (7000, -800)],
    '11B': [(-9400, -21400), (8700, -21700), (11300, -16200)],
    '103': [(-18000, -19600), (-9000, -19100), (3000, -19500), (8000, -19700), (11500, -16500), (11100, -14000), (11700, -11600)],
    '200': [(-13700, -20000), (-13700, -13000), (-9800, -13000), (-7500, -11750), (-5000, -9500), (-5000, -7750), (-6250, -5500),
            (-6500, -4000), (-7750, -2750), (-9000, -1500), (-10000, -1000), (-10750, -2000)],
}
# Where the action button answers in the last room, found by trying the points around (EXPLORE=1).
KNOWN = {'200': {'ribbon': [-10750, -2250], 'typewriter': [-11000, -2000]}}
def me():
    b = ram(P + 0x38, 12); x, y, z = struct.unpack('<iii', b)
    return x, z, struct.unpack('<h', ram(P + 0x76, 2))[0] % 4096
def still():
    """Wait until the player stands: a point tried while they still move would look closed."""
    for _ in range(20):
        a = me()[:2]; frames(4)
        if me()[:2] == a: return
def height(): return struct.unpack('<i', ram(P + 0x3C, 4))[0]      # up is negative, 1800 a floor
def health(): return struct.unpack('<h', ram(P + 0x156, 2))[0]

# The enemies (read only; disc 1): a table of pointers to their records, laid out as the player's (place at 0x38, health at 0x156).
# An unused entry points to EM_NONE. Bit 0 of a record's first byte: in the room. A zombie whose health is under 0 is dead.
EM_TABLE, EM_NONE = 0x800C6C20, 0x800CB050
def enemies(any_floor=False):
    """(distance, x, z, health, record) of the enemies on the player's floor (or any) that are not dead, nearest first."""
    x0, z0, _ = me(); h = height(); out = []
    for q in struct.unpack('<16I', ram(EM_TABLE, 64)):
        if q == EM_NONE or not 0x80100000 <= q < 0x801FF000: continue
        b = ram(q, 0x158)
        if not b[0] & 1: continue
        x, y, z = struct.unpack_from('<iii', b, 0x38); hp = struct.unpack_from('<h', b, 0x156)[0]
        if (any_floor or abs(y - h) < 900) and abs(x) < 33000 and abs(z) < 33000 and not -500 < hp < 0: out.append((math.hypot(x - x0, z - z0), x, z, hp, q))
    return sorted(out)

def threats(room, px, pz):
    """The enemies to shoot before going on to (px,pz): close, or ahead of the player, with no wall between."""
    x, z, _ = me(); ahead = math.atan2(pz - z, px - x); out = []
    for d, ex, ez, hp, q in enemies():
        off = abs((math.atan2(ez - z, ex - x) - ahead + math.pi) % (2 * math.pi) - math.pi)
        if not (0 <= hp <= 300 and (d < 1600 or d < 6000 and off < 1.0)): continue
        steps_ = [(x + (ex - x) * k / 8, z + (ez - z) * k / 8) for k in range(1, 8)]
        if not any(a < u < c and b < v < e for u, v in steps_ for a, b, c, e in room.wall): out.append((d, ex, ez, hp, q))
    return out

RUN_PAST = {'100'}                             # the zombies start too close there to stop and aim
shots = {}                                     # shots spent on each record in the room being walked
def fight(room, px, pz):
    """Shoot what stands in the way, as a player does: raise the gun (it turns to the nearest), press, look; aim low when it is
    down; after two shots without effect, face the enemy and raise the gun again. Stops when bitten."""
    near = [t for t in threats(room, px, pz) if shots.get(t[4], 0) < 24]     # an enemy that takes no harm is run past
    if not near: return
    before, missed = health(), 0; put(1); face(*near[0][1:3]); put(1, 'R1'); frames(24)
    for _ in range(16):
        near = [t for t in threats(room, px, pz) if shots.get(t[4], 0) < 24]
        if not near or health() < before: break
        d, ex, ez, hp, q = near[0]; aim = 'R1+DOWN' if ram(q + 5, 1)[0] == 5 else 'R1'     # 5: knocked down
        put(1, aim); frames(3); put(1, aim + '+CROSS'); frames(8); put(1, aim); frames(24); keep_alive(); shots[q] = shots.get(q, 0) + 1
        missed = missed + 1 if struct.unpack_from('<h', ram(q + 0x156, 2))[0] == hp else 0
        if missed >= 3: put(1); frames(6); face(ex, ez); put(1, 'R1'); frames(24); missed = 0
    put(1); frames(8)
    say(f'room {room.name}: shot at the way; health {health()}, left {[(int(d), hp) for d, _, _, hp, _ in threats(room, px, pz)]}')

def around_enemy(room, tx, tz):
    """A point to run to instead of (tx,tz) when an enemy is close: of the headings about the way there, the one that keeps clear of the
    enemies and of the walls and turns least. None when no enemy is near. No firing: standing still is what gets bitten."""
    foes = [f[:3] for f in enemies() if f[0] < 3500]
    if not foes: return None
    x, z, _ = me(); goal = math.hypot(tx - x, tz - z); base = math.atan2(tz - z, tx - x); reach = min(2200, goal + 400); best = None
    wall = lambda u, v: any(a - 420 < u < c + 420 and b - 420 < v < e + 420 for a, b, c, e in room.wall)
    for off in (0, 20, -20, 40, -40, 60, -60, 80, -80, 105, -105, 135, -135):
        h = base + math.radians(off); ux, uz = math.cos(h), math.sin(h)
        if any(wall(x + ux * r, z + uz * r) and not wall(x, z) for r in (450, 900) if r < goal): continue
        cost = abs(off) / 60
        for d, ex, ez in foes:
            along = min(max((ex - x) * ux + (ez - z) * uz, 0), reach); gap = math.hypot(ex - x - ux * along, ez - z - uz * along)
            cost += max(0, 1500 - gap) / 1500 * 6 * (1 if d < 2500 else 0.4)
        if best is None or cost < best[0]: best = (cost, x + ux * reach, z + uz * reach)
    return best[1:] if best else None
def keep_alive():
    global writes
    if EXPLORE and health() < 200:              # an enemy can kill between two looks
        for i, v in enumerate((200, 0)): call('write_ram', addr=hex(P + 0x156 + i), val=hex(v))
        writes += 1

class Room:
    """What the script knows of a room: its collision entries on the ground floor, and the places where the player was really held.
    Seen in the game (rooms 100 to 102): an entry whose two flag words end in 80 or 00 is a solid rectangle, the player stops 450 units
    from it; one whose first flag word is 0000 does not stop the player. The others (86, 87, 88...) are other shapes, not known."""
    def __init__(self, name):
        d = R['sectors'](*FILES[name]); at = struct.unpack_from('<I', d, 32)[0]
        n = struct.unpack_from('<I', d, at + 4)[0] - 1; self.name, self.wall, self.shape, self.held = name, [], [], []
        self.file = f'{MAPS}/disc{DISC}-{name}.json'; self.probe = EXPLORE      # may points still be tried?
        self.map = json.load(open(self.file)) if os.path.exists(self.file) else {'free': {}}
        self.map.update(KNOWN.get(name, {}))
        self.y = height()                          # the floor the room is entered on: a point is tried at that height
        for i in range(min(n, 500)):
            x, z, w, h, flags, kind, floor = struct.unpack_from('<hhHHHHI', d, at + 16 + i * 16)
            if floor & 1 and flags: (self.wall if flags & 0x7F == 0 else self.shape).append((x, z, x + w, z + h))
    def way(self, sx, sz, tx, tz, near):
        """Points to walk to, from (sx,sz) to within `near` of (tx,tz): A* on a grid. Walls and the places where the player was held are
        closed (but not within 900 of the player: a door often puts them against a wall), another shape costs eight times as much (a
        circle read as a rectangle leaves room beside it). When no point that near can be reached (a desk, a counter), farther will do."""
        G = GRID; start = (round(sx / G), round(sz / G))
        inside = lambda boxes, x, z, r: any(a - r < x < c + r and b - r < z < e + r for a, b, c, e in boxes)
        for reach in (near, near + 300, near + 800, near + 1600):
            seen = {start: None}; heap = [(0, 0, start)]; cost = {start: 0}
            while heap and len(seen) < 80000:
                _, c, n = heapq.heappop(heap)
                if math.hypot(n[0] * G - tx, n[1] * G - tz) < reach:
                    out = []
                    while n: out.append((n[0] * G, n[1] * G)); n = seen[n]
                    self.back(); self.keep(); return out[::-1][1:]
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    m = (n[0] + dx, n[1] + dz); x, z = m[0] * G, m[1] * G
                    if abs(x) > 33000 or abs(z) > 33000: continue
                    if any(math.hypot(x - u, z - v) < 300 for u, v in self.held): continue
                    if self.probe or self.map['free']:
                        if not self.free(m): continue
                        k = c + (1.4 if dx and dz else 1)
                    else:
                        if math.hypot(x - sx, z - sz) > 900 and inside(self.wall, x, z, 420): continue
                        k = c + (1.4 if dx and dz else 1) * (8 if inside(self.shape, x, z, 350) else 1)
                    if k >= cost.get(m, 1e18): continue
                    cost[m] = k; seen[m] = n; heapq.heappush(heap, (k + math.hypot(x - tx, z - tz) / G, k, m))
        self.back(); self.keep(); say('no way found in room', self.name, 'from', sx, sz, 'to', tx, tz); return [(tx, tz)]
    def free(self, cell):
        """Is this point of the grid free? From the map; a point not on it is tried when exploring, else taken as closed."""
        global probes
        key = f'{cell[0]},{cell[1]}'
        if key not in self.map['free']:
            if not self.probe: return False
            if getattr(self, 'home', None) is None: put(1); still(); self.home = (*me()[:2], height())
            x, z = cell[0] * GRID, cell[1] * GRID; keep_alive(); place(x, z, self.y); frames(3); probes += 1
            px, pz, _ = me(); self.map['free'][key] = int(abs(px - x) < 40 and abs(pz - z) < 40)
        return self.map['free'][key]
    def back(self):
        if getattr(self, 'home', None) is not None: place(*self.home); frames(3); self.home = None
    def keep(self):
        if EXPLORE: json.dump(self.map, open(self.file, 'w'))

def turn(to_x, to_z):
    x, z, a = me(); want = int(math.atan2(-(to_z - z), to_x - x) * 4096 / (2 * math.pi)) % 4096
    return (want - a + 2048) % 4096 - 2048
def face(to_x, to_z):
    for _ in range(8):
        d = turn(to_x, to_z)
        if abs(d) < 150: return
        put(1, 'LEFT' if d < 0 else 'RIGHT'); frames(max(2, min(25, abs(d) // 36))); put(1); frames(3)

def walk(room, tx, tz, near, there=lambda: False, steps=160, straight=False):
    """Walk until within `near` of (tx,tz) or there() is true. A player that does not move: an action (stairs, a box to climb, a zombie to
    shake off), a step back, another try; going straight, also a step to one side, then the other."""
    path = []; trail = []; stuck = 0; was = health()
    for i in range(steps):
        x, z, a = me(); keep_alive()
        if not EXPLORE and health() < 0: fail(f'the player died in room {room.name}')
        if health() < was:                          # bitten: shake, then deal with it
            say(f'room {room.name}: bitten at {x},{z}; health {health()}')
            for j in range(30): put(1, 'LEFT+CROSS' if j % 2 else 'RIGHT'); frames(3)
            put(1); frames(4); trail = []
        was = health()
        if there() or math.hypot(tx - x, tz - z) < near: put(1); return True
        if straight: path = [(tx, tz)]
        elif not path or i % 12 == 0: path = room.way(x, z, tx, tz, max(near - 200, 200))
        if i % 8 == 0: say(f'  room {room.name}: at {x},{z} height {height()}, to {int(tx)},{int(tz)}')
        while len(path) > 1 and math.hypot(path[0][0] - x, path[0][1] - z) < 500: path.pop(0)
        px, pz = path[0] if path else (tx, tz)
        if straight:
            if room.name not in RUN_PAST: fight(room, px, pz); x, z, a = me()
            aside = around_enemy(room, px, pz)
            if aside: px, pz = aside
        d = turn(px, pz)
        if abs(d) > 450: put(1, 'LEFT' if d < 0 else 'RIGHT'); frames(min(25, abs(d) // 36)); put(1)
        else:
            keys = 'UP+SQUARE' + ('' if abs(d) < 90 else '+LEFT' if d < 0 else '+RIGHT'); put(1, keys); frames(9)
        trail = (trail + [(x, z)])[-6:]
        if len(trail) == 6 and max(math.hypot(x - u, z - v) for u, v in trail) < 250:
            put(1); h = me()[2] * 2 * math.pi / 4096; room.held.append((x + 600 * math.cos(h), z - 600 * math.sin(h)))
            stuck += 1; say('held at', x, z, 'in room', room.name, f'({stuck})'); shot(f'held-{room.name}')
            if stuck > 8: break
            press('CROSS', after=45); put(1, 'DOWN'); frames(20); put(1); trail = []; path = []
            if straight and stuck > 1: put(1, 'LEFT' if stuck % 2 else 'RIGHT'); frames(22); put(1, 'UP+SQUARE'); frames(20); put(1)
    put(1); return False

def face_way(way):
    for _ in range(12):
        d = (way - me()[2] + 2048) % 4096 - 2048
        if abs(d) < 48: return
        put(1, 'LEFT' if d < 0 else 'RIGHT'); frames(max(1, min(20, abs(d) // 41))); put(1); frames(3)

def clear_below(room):
    """From the top of a box: shoot down the zombies standing about it, each until it falls, before getting down."""
    spent = 0; before = health()
    while spent < 40 and health() >= before:
        near = [t for t in enemies(any_floor=True) if t[0] < 4000 and 0 <= t[3] <= 300 and shots.get(t[4], 0) < 24]
        if not near: break
        d, ex, ez, hp, q = near[0]; face(ex, ez); put(1, 'R1'); frames(24)
        for _ in range(4):
            put(1, 'R1+DOWN'); frames(3); put(1, 'R1+DOWN+CROSS'); frames(8); put(1, 'R1+DOWN'); frames(32); shots[q] = shots.get(q, 0) + 1; spent += 1
        put(1); frames(8)
    put(1); shot(f'shot-{room.name}')
    say(f'room {room.name}: cleared from above with {spent} shots; left {[(int(d), hp) for d, _, _, hp, _ in enemies(any_floor=True) if d < 4000]}')

def climb(room, ways, at):
    """Onto a box or down from it: face the way exactly, a step to the edge, the action button, until the height changes. The game does not
    let the player down onto a zombie: from up there, shoot them first."""
    h = height()
    ways = ways if isinstance(ways, tuple) else (ways,)
    for attempt in range(8):
        way = ways[attempt % len(ways)]
        if h != 0: clear_below(room)                                           # the game does not let the player down onto a zombie
        if attempt and at and math.hypot(me()[0] - at[0], me()[1] - at[1]) > 300: walk(room, *at, 300, steps=10, straight=True)
        face_way(way)
        put(1, 'UP'); frames(24); put(1); frames(4); press('CROSS', after=150); keep_alive()
        if height() != h: say(f'room {room.name}: climbed from height {h} to {height()} at {me()[:2]}'); return True
    say(f'room {room.name}: nothing to climb; player at {me()[:2]} height {h}'); shot(f'climb-{room.name}'); return False

def follow(room, there=lambda: False):
    """Run through the room's points. Starts from the nearest of them that is ahead, so a run can be taken up again."""
    points = WAY[room.name]; x, z, a = me()
    far = lambda k: math.inf if points[k][0] == 'climb' else math.hypot(points[k][0] - x, points[k][1] - z)
    first = min(range(len(points)), key=far)
    if far(first) > 1500: first = 0
    for k in range(first, len(points)):
        if points[k][0] == 'climb':
            if not climb(room, points[k][1], points[k - 1] if k and points[k - 1][0] != 'climb' else None): return False
        elif not walk(room, *points[k], 600, there, straight=True):
            say(f'room {room.name}: point {k} {points[k]} was not reached; player at {me()[:2]}'); shot(f'point-{room.name}-{k}'); return False
        if there(): break
    return True

def place(x, z, y=None):
    """Write the player's position (x, z and the height when given, four bytes each). Only when exploring. A point on stairs changes the
    height, and a door only opens from its own floor: the height is written again with the place."""
    if not EXPLORE: fail(f'the walk did not get there and this run writes nothing (player at {me()[:2]}, wanted {x},{z}); EXPLORE=1 to go on')
    for at, v in ((0x38, x), (0x40, z)) + (((0x3C, y),) if y is not None else ()):
        for i, b in enumerate(struct.pack('<i', v)): call('write_ram', addr=hex(P + at + i), val=hex(b))
def around(x, z, reach):
    """Places about (x,z) and the point to face from each: on the spot and `reach` away on the four sides."""
    yield x, z, (x + 1000, z)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)): yield x + dx * reach, z + dz * reach, (x, z)

def map_way(room, tx, tz, near):
    """Find the way with the game's own collision, then take the game back to how it was: a point tried on stairs changes the floor the
    player is on, and a door only opens from its own. What follows is walked with the pad, by the points found."""
    call('savestate', slot=2, op='save'); frames(60)
    room.probe = True; x, z, a = me(); room.way(x, z, tx, tz, near); room.probe = False
    say('state back', call('savestate', slot=2, op='load')); frames(150)

def find_way(room, tx, tz):
    """Exploring only: try the points of the grid from here to the place (the game is taken back afterwards) and say the way found."""
    call('savestate', slot=2, op='save'); frames(60)
    room.probe = True; room.held = []; room.map['free'] = {}; x, z, a = me(); path = room.way(x, z, tx, tz, 250); room.probe = False
    say('state back', call('savestate', slot=2, op='load')); frames(150)
    say(f'way found in room {room.name} from {x},{z} to {tx},{tz}: {path}')
    for point in path[3::4]: walk(room, *point, 500, straight=True)

def through(room, door):
    """Go to the door and open it. True when the player stands where the door leads."""
    ax, ay, az, adir = door['at']
    arrived = lambda: math.hypot(me()[0] - ax, me()[1] - az) < 900
    def open_it():
        put(1)
        if os.environ.get('STOP_AT_DOOR') == room.name:      # for the film: keep a state in front of this door and stop there
            r = call('savestate', slot=1, op='save'); say(r)          # slot 1: the program has slots 0 to 11
            if not r.get('ok'): sys.exit('FAILED: the state in front of the door was not kept')
            frames(30); shot(f'at-door-{room.name}'); sys.exit(0)
        press('CROSS', after=20)
        for _ in range(16):
            if arrived(): frames(100); return True
            keep_alive(); frames(15)
        press('CROSS', after=60)                   # a message on the way
        return arrived()
    near = min(door['w'], door['h']) // 2 + 500; up = -1800 * door['floor']
    entry = ram(P, 0x200)                          # to say what changed if the door stays shut
    if EXPLORE and not DIRECT and room.name not in WAY: map_way(room, door['x'], door['z'], max(near - 200, 200))
    for attempt in range(0 if DIRECT else 5):
        if room.name in WAY and attempt == 0: follow(room, arrived)
        elif attempt:                              # an enemy at the door: shake it off, step back, come again
            for j in range(20): put(1, 'LEFT+CROSS' if j % 2 else 'RIGHT'); frames(3)
            put(1, 'DOWN'); frames(20); put(1)
        walk(room, door['x'], door['z'], near, arrived, straight=room.name in WAY)
        face(door['x'], door['z']); put(1, 'UP'); frames(10)
        if open_it(): return True
        near = max(350, near - 300)
        say(f'room {room.name}: the door did not open; player at {me()[:2]}, health {health()}'); shot(f'shut-{room.name}')
    for reach in (0, min(door['w'], door['h']) // 2 + 300, max(door['w'], door['h']) // 2 + 300):
        for x, z, look in around(door['x'], door['z'], reach):
            keep_alive(); place(x, z, up); frames(10); face(*look)
            if open_it(): placed.append(f'door {room.name}'); return True
    if EXPLORE:                                    # say what the game does, so the next try is not blind
        def now(): b = struct.unpack('<iii', ram(P + 0x38, 12)); return (*b, me()[2], struct.unpack('<h', ram(P + 0x156, 2))[0])
        place(door['x'], door['z'], up); frames(10); face(door['x'] + 1000, door['z'])
        at_door = ram(P, 0x200)
        say('player bytes that changed since the room was entered:', ' '.join(f'{i:03x}:{a:02x}>{b:02x}' for i, (a, b) in enumerate(zip(entry, at_door)) if a != b and a < 9 and b < 9))
        say('at the door (x, y, z, direction, health):', now()); shot('door-here')
        for keys in ('UP', 'DOWN', 'LEFT', 'CROSS'):
            keep_alive(); put(1, keys); frames(12); put(1); frames(6); say('after', keys, now(), 'arrived', arrived()); shot(f'door-after-{keys}')
        for i in range(3): frames(40); shot(f'door-later-{i}')      # a message is written letter by letter
    return False

def loaded():
    """The rooms whose collision data is somewhere in memory (a file keeps it at the offset written at byte 32 of the file)."""
    memory = ram(0x80000000, 0x200000); found = []
    for name, (lba, size) in FILES.items():
        d = R['sectors'](lba, size); at = struct.unpack_from('<I', d, 32)[0]; sig = d[at + 16:at + 112]
        if 0 < at < size - 112 and len(set(sig)) > 8 and sig in memory: found.append(name)
    return found

found = loaded(); say('rooms in memory:', found)
if len(found) != 1: fail(f'the room being played is not told by the memory: {found}')
if EXPLORE: say('turbo', call('turbo', enabled=1))      # exploring measures nothing
way = R['chain'](ROOMS, found[0], lambda spots: any(s['kind'] == 'typewriter' for s in spots))
x, z, a = me()
CARD = f'{W}/saves-test/card1.mcd'; before = open(CARD, 'rb').read()
say('player at', x, z, 'direction', a, 'chain', way)
def use(room, spot, name):
    """Stand where the action button answers for this spot and press it once. Walking with the pad to the place the map knows; when
    exploring and it knows none, try the free points around, nearest first, facing the spot."""
    known = room.map.get(name)
    if known:
        if room.name in WAY and math.hypot(me()[0] - known[0], me()[1] - known[1]) > 2500: follow(room)
        if not walk(room, known[0], known[1], 130, straight=room.name in WAY) and math.hypot(me()[0] - known[0], me()[1] - known[1]) > 400:
            if EXPLORE: find_way(room, *known)
            fail(f'{name}: the place to use it from was not reached')
        face(spot['x'], spot['z']); before = pixels(shot(f'at-{name}')); press('CROSS', after=80); return
    if not EXPLORE: fail(f'{name}: no place to use it from is known; run once with EXPLORE=1')
    reachx, reachz = spot['w'] // 2 + 900, spot['h'] // 2 + 900
    cells = [(i, j) for i in range((spot['x'] - reachx) // GRID, (spot['x'] + reachx) // GRID + 1)
             for j in range((spot['z'] - reachz) // GRID, (spot['z'] + reachz) // GRID + 1) if (i + j) % 2 == 0]
    cells.sort(key=lambda c: math.hypot(c[0] * GRID - spot['x'], c[1] * GRID - spot['z']))
    for c in cells:
        if not room.free(c): continue
        room.home = None; x, z = c[0] * GRID, c[1] * GRID; keep_alive(); place(x, z, room.y); frames(3); face(spot['x'], spot['z']); frames(6)
        before = pixels(shot('before')); press('CROSS', after=60)
        if not same(before, pixels(shot('after')), 0.04):
            room.map[name] = [x, z]; room.keep(); say(name, 'answers at', x, z); shot(f'found-{name}'); return
    room.keep(); fail(f'{name}: the button answers nowhere around it')

def finish():
    """The last room: the ink ribbon, then the typewriter."""
    room = Room(way[-1]); shot(f'room-{way[-1]}')
    spots = ROOMS[way[-1]][1]
    for kind in ('item 30 x3', 'typewriter'):
        spot = next(s for s in spots if s['kind'] == kind); name = 'ribbon' if kind.startswith('item') else 'typewriter'
        if EXPLORE and not DIRECT and name in room.map and room.name not in WAY: map_way(room, *room.map[name], 200)
        use(room, spot, name)
        for i in range(8 if name == 'typewriter' else 3):
            shot(f'{name}-{i}'); press('CROSS', after=80)
        if name == 'ribbon': press('TRIANGLE', after=60); shot('inventory'); press('TRIANGLE', after=60)

BASE = 3; MAKE = os.environ.get('MAKE') == '1'          # keeping a state writes nothing into the game
if os.environ.get('LAB'):
    name = os.environ['LAB']; k = way.index(name); results = []
    for n in range(int(os.environ.get('TRIES', '3'))):
        shots.clear(); say('lab state', call('savestate', slot=BASE + k, op='load'), 'room', name); frames(150)
        try:
            frames(50)
            if k == len(way) - 1:
                before = open(CARD, 'rb').read(); finish(); ok = open(CARD, 'rb').read() != before
            else:
                room = Room(name); door = next(d for d in ROOMS[name][0] if d['to'] == way[k + 1] and not d['key']); ok = through(room, door)
            results.append(f'{"passed" if ok else "not passed"}, health {health()}')
            if ok and os.environ.get('SAVE_NEXT') == '1' and k + 1 < len(way):        # make the next room's state again
                frames(200); say(f'state of room {way[k + 1]}', call('savestate', slot=BASE + k + 1, op='save')); frames(60); break
        except SystemExit as e: results.append(str(e))
        say(f'LAB {name} try {n + 1}: {results[-1]}')
    print(f'LAB {name}:', ' | '.join(results)); report(); sys.exit(0)

KEPT = f'{MAPS}/disc{DISC}-kept.json'; done = 0
if os.environ.get('RESUME') == '1':
    if not EXPLORE: fail('RESUME is for exploring')
    kept = json.load(open(KEPT)); way, done = kept['way'], kept['done']
    say('state', call('savestate', slot=1, op='load'), 'room', way[done]); frames(150)
# CHAIN=1: the trip from the first street to the save, a room at a time. The engine keeps a state at each room's door; when the player
# dies there (or the door is not passed) that state is loaded and the room is tried again, ROOM_TRIES times before going one room back.
# Loading a state writes nothing by hand into the game. Every load is listed at the end. The save itself and load.py use no state.
CHAIN = os.environ.get('CHAIN') == '1'; ROOM_TRIES = 8; loads = []; failed = {}

def game_room():
    """The room the game says it is in (disc 1): the stage byte, from 0, then two bytes on the room byte; "11A" is stage 1, room 0x1A."""
    b = ram(0x800CB620, 3); return f'{b[0] + 1}{b[2]:02X}'

def back(k, why):
    """Load the state kept at the door of room k (or of the room before, after too many tries) and say which room that is."""
    failed[k] = failed.get(k, 0) + 1; say(f'room {way[k]} try {failed[k]} failed: {why}')
    if failed[k] > ROOM_TRIES and k: failed[k] = 0; k -= 1
    if len(loads) >= 60 or failed.get(k, 0) > ROOM_TRIES: fail(f'gave up after {len(loads)} loads in room {way[k]}: {why}')
    loads.append(way[k]); put(1); shots.clear()
    say(f'load the state of room {way[k]}', call('savestate', slot=BASE + k, op='load')); frames(150)
    return k

k, fresh = done, True
while k < len(way):
    here = way[k]
    if fresh:
        frames(50)
        if MAKE or CHAIN: say(f'state of room {here}', call('savestate', slot=BASE + k, op='save')); frames(60)
    seen = game_room()
    say(f'the game says room {seen}; player at {me()[:2]}, health {health()}'); shot(f'room-{seen}')
    if seen != here: fail(f'the script expected room {here} and the game says {seen}')
    shots.clear()
    try:
        if k == len(way) - 1:
            finish()
        else:
            room = Room(here); door = next(d for d in ROOMS[here][0] if d['to'] == way[k + 1] and not d['key'])
            say(f'room {here}: to {way[k + 1]}, door at {door["x"]},{door["z"]}')
            if not through(room, door): fail(f'the door from {here} to {way[k + 1]} was not passed; player at {me()}')
            say('passed, player at', me()[:2], f'map of {here}: {sum(room.map["free"].values())} points free of {len(room.map["free"])} tried')
    except SystemExit as e:
        if not CHAIN: raise
        k, fresh = back(k, e), False
        continue
    k, fresh = k + 1, True
    if k < len(way):
        frames(200)                                  # the door plays before the next room shows
        if EXPLORE: say('state kept', call('savestate', slot=1, op='save')); frames(60); json.dump(dict(way=way, done=k), open(KEPT, 'w'))
if CHAIN: print(f'engine states loaded: {len(loads)} ({" ".join(loads)})')
card = open(CARD, 'rb').read()
print(f'writes into the game: health {writes}, position {len(placed)} {" ".join(placed)}, map points tried {probes}')
if not EXPLORE and (writes or placed or probes): fail('a run that proves playing wrote into the game')
if b'BESLES-' not in card or card == before: fail('no new save of the game on the memory card')
x, z, angle = me(); say('a save is on the memory card; player at', x, z)
open(f'{W}/logs/saved-{DISC}.txt', 'w').write(f'{way[-1]} {x} {z}\n')     # load.py looks for this place
report()
