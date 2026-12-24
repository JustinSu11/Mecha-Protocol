"""The mech dock of docs/maps/dock-design.md: its frame, walkways, bridge, stairs, lift, spine, floor, racks and pilot station.

python models/map/dock.py -- <out folder> writes map/large/<piece>.glb for each piece, the jobs that models/kit/plugin.py packs
for the upload, and models/map/dock_meshes.luau with where each mesh goes. models/map/dock.luau puts them into a dock. The numbers of the walkways are the ones in
src/shared/DockPlan.luau, where the code and its test read them.

Everything is written in the dock's own Roblox axes: x along the bay, y up and -z towards the airlock, with 0 at the middle of
the floor under the mech. Channels: Primary is the frame, Secondary the decks, Accent what warns or moves, Hardware the
braces, Detail the bolts and hoses.
"""

import json
import math
import os
import sys

import bpy  # before bmesh, which comes with it
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from kit.build import paint  # noqa: E402
from kit.kit import Part, along, box, frame  # noqa: E402
from kit.studio import meshes_of  # noqa: E402

# A dock comes in three sizes, one for each size of mech, and the bay shows the one its mech needs. All of them have stairs with a
# landing every STEP studs, so a walkway can only be at one of those heights.
STEP = 36
SIZES = {
    # room: what the mech has to each side of the middle. levels: the floors of the walkways. top: the height of the columns.
    # columns: where they stand along the dock. steel: how much thicker they are. board: middle and size of the bay number.
    "": dict(room=60, levels=(44, 80), top=150, columns=(-50, 14, 80), steel=1.0, board=(157, 1.0), rings=((31, 53, 12), (54, 76.5, 24))),
    "Large": dict(room=100, levels=(80, 152), top=240, columns=(-86, -10, 32, 116), steel=1.25, board=(247, 1.3), rings=((31, 53, 12), (54, 76.5, 24), (77.5, 104, 30), (105, 134, 40))),
    "Giant": dict(room=165, levels=(80, 152, 224), top=344, columns=(-150, -58, 14, 98, 181), steel=1.5, board=(352, 1.7), rings=((31, 53, 12), (54, 76.5, 24), (77.5, 104, 30), (105, 134, 40), (135, 168, 48), (169, 202, 60), (203, 236, 72))),
}
WIDE = 18  # of every walkway
MOST = 20000  # triangles in one mesh, which is Roblox's limit


def use(size):
    """Sets the numbers of one size for the functions below."""
    global NAME, LEVELS, LOW, HIGH, IN, OUT, FRONT, BACK, LOW_FRONT, COLUMN, COLUMNS, TOP, BRIDGE, LIFT, HEAVY, SPINE, BOARD, RINGS
    its = SIZES[size]
    NAME, LEVELS, COLUMNS, TOP, HEAVY, BOARD, RINGS = size, its["levels"], its["columns"], its["top"], its["steel"], its["board"], its["rings"]
    LOW, HIGH = LEVELS[0], LEVELS[-1]
    IN = its["room"] + 4  # inner and outer edge of the walkways beside the mech
    OUT = IN + WIDE
    FRONT, BACK = -OUT, OUT  # where the upper walkway ends in front and behind
    LOW_FRONT = 38 - OUT  # the lowest one stops earlier, so the pilot on the floor sees the whole mech
    COLUMN = OUT + 10
    BRIDGE = IN - 2  # length of one half. dock.luau stretches it, so the halves meet: change both together
    LIFT = (OUT + 32, 34)
    SPINE = BACK + 11

SOOT, EDGE, OCHRE, RED = "#3a3c3e", "#6a6865", "#b77b30", "#8c3a22"
DECK, STEEL, WARM, COOL, AMBER = "#565554", "#8f9190", "#fff1dc", "#dfe7ea", "#ff8a24"


def R(x, y, z):
    """Roblox axes to Blender's."""
    return Vector((x, -z, y))


class Piece(Part):
    """A part of the kit without the slow search for hidden faces: these pieces are open steelwork."""

    def trim_hidden(self):
        return 0

    def plate(self, channel, center, size, chamfer=0.3):
        """A chamfered block. Its long sides get no plain cube edges."""
        x, y, z = size
        self.slab(channel, frame(R(center[0], center[1] - y / 2, center[2]), (1, 0, 0), (0, 1, 0)), box(-x / 2, -z / 2, x / 2, z / 2, min(x, z) * 0.12), y, min(chamfer, y * 0.3), both=True)

    def tilted(self, channel, place, size, chamfer=0.3):
        x, y, z = size
        self.slab(channel, place, box(-x / 2, -y / 2, x / 2, y / 2, min(x, y) * 0.12), z, min(chamfer, z * 0.3), both=True)

    def girder(self, channel, a, b, w, d, up=(0, 1, 0), ribs=0.0, ends=True):
        """A rolled I beam, w over the flanges and d deep. `up` is the way its web stands. Ribs stiffen it."""
        a, b = R(*a), R(*b)
        m, long = along(a, b, R(*up)), (b - a).length
        t, web = max(min(w, d) * 0.14, 0.25), max(w * 0.12, 0.25)
        half, deep = w / 2, d / 2
        shape = [(-half, -deep), (half, -deep), (half, -deep + t), (web / 2 + t, -deep + t * 1.4), (web / 2, -deep + t * 2.4), (web / 2, deep - t * 2.4), (web / 2 + t, deep - t * 1.4), (half, deep - t)]
        shape += [(half, deep), (-half, deep), (-half, deep - t), (-web / 2 - t, deep - t * 1.4), (-web / 2, deep - t * 2.4), (-web / 2, -deep + t * 2.4), (-web / 2 - t, -deep + t * 1.4), (-half, -deep + t)]
        self.loft(channel, m, [[(x, y, z) for x, y in shape] for z in (0, long)])
        if ribs:
            count = max(int(long // ribs), 1)
            for i in range(count):
                self.slab(channel, m @ Matrix.Translation((0, 0, long * (i + 0.5) / count - t / 2)), box(-half * 0.9, -deep + t * 0.8, half * 0.9, deep - t * 0.8, w * 0.08), t, 0.06)
        if ends:
            for z in (0.0, long - t):
                self.slab(channel, m @ Matrix.Translation((0, 0, z)), box(-half * 1.25, -deep * 1.2, half * 1.25, deep * 1.2, w * 0.15), t, 0.08)
        return m, long

    def splice(self, m, z, w, d, high=7):
        """Two bolted plates over a seam in a column, on its flanges."""
        for s in (-1, 1):
            at = m @ frame((0, s * d / 2, z), (1, 0, 0), (0, 0, 1)) if s < 0 else m @ frame((0, s * d / 2, z), (-1, 0, 0), (0, 0, 1))
            self.slab("Hardware", at, box(-w * 0.42, -high / 2, w * 0.42, high / 2, 0.8), 0.7, 0.2)
            for x in (-w * 0.26, w * 0.26):
                for y in (-high * 0.3, 0, high * 0.3):
                    self.bolt(at, x, y, 0.7, 0.5)

    def tube(self, channel, a, b, r, sides=12):
        self.turned(channel, R(*a), R(*b), [(0, r * 0.7), (0.004, r), (0.996, r), (1, r * 0.7)], sides)

    def rail(self, a, b, y, y1=None):
        """A railing from a to b, both (x, z): two pipes, posts on flanges and a toe board. It follows stairs up to y1."""
        y1 = y if y1 is None else y1
        count = max(round(math.dist(a, b) / 11), 1)
        for h in (2.5, 4.5):
            self.tube("Accent", (a[0], y + h, a[1]), (b[0], y1 + h, b[1]), 0.3)
        for i in range(count + 1):
            t = i / count
            x, z, low = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, y + (y1 - y) * t
            self.turned("Accent", R(x, low, z), R(x, low + 4.7, z), [(0, 0.6), (0.06, 0.6), (0.07, 0.3), (0.93, 0.3), (0.94, 0.45), (1, 0.34)], 8)
        if y1 == y:
            m = along(R(a[0], y, a[1]), R(b[0], y, b[1]))
            self.slab("Hardware", m, box(-0.12, -0.05, 0.12, 1.05), math.dist(a, b), 0.05)

    def deck(self, x0, z0, x1, z1, y, light=True):
        """A walkway: plates on two deep beams with ribs under it, and a lamp along its middle."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        cx, cz, sx, sz = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
        deep = sz > sx
        long, count = max(sx, sz), max(round(max(sx, sz) / 13), 1)
        for i in range(count):
            at = (i + 0.5) / count * long - long / 2
            size = (sx - 0.3, 0.9, long / count - 0.12) if deep else (long / count - 0.12, 0.9, sz - 0.3)
            self.plate("Secondary", (cx, y - 0.45, cz + at) if deep else (cx + at, y - 0.45, cz), size, 0.12)
            a, b = ((x0 + 1, y - 2.4, cz + at), (x1 - 1, y - 2.4, cz + at)) if deep else ((cx + at, y - 2.4, z0 + 1), (cx + at, y - 2.4, z1 - 1))
            self.girder("Hardware", a, b, 1.6, 2.6, ends=False)
        for s in (-1, 1):
            if deep:
                a, b = (cx + s * (sx / 2 - 1), y - 3.1, z0), (cx + s * (sx / 2 - 1), y - 3.1, z1)
            else:
                a, b = (x0, y - 3.1, cz + s * (sz / 2 - 1)), (x1, y - 3.1, cz + s * (sz / 2 - 1))
            self.girder("Primary", a, b, 2, 4.4, ribs=13, ends=False)
        if light:
            size = (1.4, 0.5, long * 0.8) if deep else (long * 0.8, 0.5, 1.4)
            self.plate("Glow", (cx, y - 4.0, cz), size, 0.12)

    def lamp(self, at, target):
        """A work light: a finned housing on a yoke, and its glass."""
        a, b = R(*at), R(*target)
        d = (b - a).normalized()
        m = along(a, b)
        self.slab("Primary", m, box(-6, -4.2, 6, 4.2, 1.6), 5, 0.8, both=True)
        self.band("Hardware", m, box(-6.3, -4.5, 6.3, 4.5, 1.7), 0, 1.1, 4.4, 1.2)
        self.slab("Glow", m @ Matrix.Translation((0, 0, 4.9)), box(-4.9, -3.1, 4.9, 3.1, 1.0), 0.5, 0.15)
        self.fins("Hardware", frame(a, m.col[0].xyz, -m.col[1].xyz), 9, 1.5, 7, 6, 0.35)
        return a - d * 1.5


def sides():
    return (-1, 1)


def dock_frame():
    p = Piece("DockFrame" + NAME, (240, 160, 160), 3)
    w, d = 11 * HEAVY, 13 * HEAVY
    for s in sides():
        for z in COLUMNS:
            m, _ = p.girder("Primary", (s * COLUMN, 5, z), (s * COLUMN, TOP, z), w, d, up=(1, 0, 0), ribs=18 * HEAVY)
            for i in range(int((TOP - 38) / 52)):
                p.splice(m, 60 + 52 * i, w, d)
            p.plate("Secondary", (s * COLUMN, 2.5, z), (22 * HEAVY, 5, 24 * HEAVY), 1.2)
            p.plate("Hardware", (s * COLUMN, 5.6, z), (17 * HEAVY, 1.2, 19 * HEAVY), 0.3)
            for dx in (-7, 7):
                for dz in (-8, 8):
                    p.bolt(frame(R(s * COLUMN + dx * HEAVY, 6.2, z + dz * HEAVY), (1, 0, 0), (0, 1, 0)), 0, 0, 0, 1.1)
            for y in LEVELS:
                # The bracket that carries each walkway.
                p.girder("Hardware", (s * (OUT + 5), y - 24, z), (s * (IN + 3), y - 5.4, z), 3, 4.5)
                p.girder("Primary", (s * (OUT + 5), y - 7, z), (s * (IN + 1), y - 7, z), 4, 3.2)
        # Crosses between the columns, in every gap that is high enough for people and walkways.
        gaps = [(9, LOW - 8)] + [(a + 14, b - 8) for a, b in zip(LEVELS, LEVELS[1:]) if b - a > STEP] + [(HIGH + 14, TOP - 8)]
        for a, b in zip(COLUMNS, COLUMNS[1:]):
            for low, high in gaps:
                p.girder("Hardware", (s * (OUT + 12.4), low, a + 5), (s * (OUT + 12.4), high, b - 5), 3 * HEAVY, 4 * HEAVY, up=(1, 0, 0))
                p.girder("Hardware", (s * (OUT + 15.4), high, a + 5), (s * (OUT + 15.4), low, b - 5), 3 * HEAVY, 4 * HEAVY, up=(1, 0, 0))
        p.girder("Primary", (s * COLUMN, TOP + 6, COLUMNS[0] - 10), (s * COLUMN, TOP + 6, COLUMNS[-1] + 12), w, d, ribs=16 * HEAVY)
        lamps = (-40, 8, 62) if NAME == "" else [(a + b) / 2 for a, b in zip(COLUMNS, COLUMNS[1:])]
        for z in lamps:
            back = p.lamp((s * (OUT - 2), TOP - 29, z), (0, TOP / 3.75, z * 0.3))
            p.turned("Hardware", R(s * (OUT + 5), TOP - 24, z), back, [(0, 1.4), (0.1, 1.4), (0.12, 0.9), (0.9, 0.9), (1, 1.5)], 14)
        # Ties to the spine behind the mech, under the board with the number.
        for y in (30, TOP - 24):
            p.girder("Primary", (s * (COLUMN - 5), y, SPINE - 7), (s * 49, y, SPINE - 3), 6, 8, ribs=12)
    return p, {"Primary": SOOT, "Secondary": RED, "Hardware": EDGE, "Detail": STEEL, "Glow": WARM}


def dock_strips():
    """The cool lights that show the way out: one up each front column, and the lane on the floor."""
    p = Piece("DockStrips" + NAME, (240, 130, 170), 4)
    z = COLUMNS[0] - 6.5 * HEAVY - 1.1
    for s in sides():
        for y0, y1 in [(47, 109), (13, 41)] + [(y, y + 62) for y in range(115, TOP - 80, 68)]:
            p.plate("Glow", (s * COLUMN, (y0 + y1) / 2, z), (2.6 * HEAVY, y1 - y0 - 2, 1.2), 0.3)
            p.plate("Primary", (s * COLUMN, (y0 + y1) / 2, z + 0.4), (5 * HEAVY, y1 - y0, 1.2), 0.3)
        p.plate("Glow", (s * (IN - 12), 0.25, FRONT - 68), (3 * HEAVY, 0.4, 130), 0.1)
    return p, {"Glow": COOL, "Primary": SOOT}


def dock_decks():
    p = Piece("DockDecks" + NAME, (170, 50, 170), 5)
    for y in LEVELS:
        front = LOW_FRONT if y == LOW else FRONT
        for s in sides():
            p.deck(s * IN, front, s * OUT, BACK, y)
            inner, outer = s * (IN + 0.6), s * (OUT - 0.6)
            # Gaps in the outer railing: the stairs on the left, the lift on the right.
            p.rail((outer, front), (outer, 26), y)
            p.rail((outer, 44), (outer, BACK), y)
            p.rail((inner, front + (18 if y == HIGH else 0)), (inner, IN), y)
            # Also on the upper one: when the bridge is open it stands in front of this, and nobody walks onto it.
            p.rail((inner, front + 0.6), (outer, front + 0.6), y)
        p.deck(-IN, IN, IN, BACK, y)
        p.rail((-IN, IN + 0.6), (IN, IN + 0.6), y)
        p.rail((-IN, BACK - 0.6), (IN, BACK - 0.6), y)
    for s in sides():
        # The post that carries half a bridge, and its bracket down to the front column.
        p.turned("Accent", R(s * (IN + WIDE / 2), HIGH - 15, FRONT + WIDE / 2), R(s * (IN + WIDE / 2), HIGH - 5.4, FRONT + WIDE / 2), [(0, 1.6), (0.1, 2.8), (0.9, 2.8), (1, 2.2)], 24)
        p.girder("Hardware", (s * (OUT + 6), HIGH - 26, COLUMNS[0] - 5), (s * (IN + 8), HIGH - 5.4, FRONT + 6), 4 * HEAVY, 5 * HEAVY)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE, "Glow": WARM}


def dock_bridge():
    """Half of the bridge, closed, on the right side. It turns on the post under the front end of the upper walkway. Turned half around it is the left half."""
    p = Piece("DockBridge" + NAME, (70, 30, 24), 6)
    a, z = IN - BRIDGE, FRONT + WIDE / 2
    p.deck(a + 1.2, FRONT, IN - 0.2, FRONT + WIDE, HIGH, light=False)
    count = round(BRIDGE / 10.4)
    long = BRIDGE - 1.5
    deep = lambda t: 5.6 + 11 * HEAVY * HEAVY * t
    for s in sides():
        zz = z + s * (WIDE / 2 - 1)
        p.rail((a + 1.2, z + s * (WIDE / 2 - 0.6)), (IN - 0.4, z + s * (WIDE / 2 - 0.6)), HIGH)
        for i in range(count):
            t0, t1, tm = i / count, (i + 1) / count, (i + 0.5) / count
            x0, x1, xm = a + 1 + long * t0, a + 1 + long * t1, a + 1 + long * tm
            p.girder("Primary", (x0, HIGH - deep(t0), zz), (x1, HIGH - deep(t1), zz), 1.8, 2, ends=False)
            p.girder("Hardware", (x0, HIGH - deep(t0), zz), (xm, HIGH - 5, zz), 1.1, 1.3, ends=False)
            p.girder("Hardware", (xm, HIGH - 5, zz), (x1, HIGH - deep(t1), zz), 1.1, 1.3, ends=False)
            p.plate("Hardware", (x1, HIGH - deep(t1), zz), (3.4, 3, 0.7), 0.2)
    for i in range(count + 1):
        t = i / count
        p.girder("Hardware", (a + 1 + long * t, HIGH - deep(t), FRONT + 1), (a + 1 + long * t, HIGH - deep(t), FRONT + WIDE - 1), 1.2, 1.4, ends=False)
    # The tip that meets the other half, with two locks.
    p.plate("Accent", (a + 0.8, HIGH - 2.6, z), (1.5, 5, WIDE), 0.4)
    for s in sides():
        p.turned("Hardware", R(a + 2.4, HIGH - 2.6, z + s * 5), R(a + 0.05, HIGH - 2.6, z + s * 5), [(0, 1.0), (0.7, 1.0), (0.75, 1.5), (1, 1.2)], 16)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE}


def dock_stairs():
    p = Piece("DockStairs" + NAME, (50, 100, 70), 7)
    # Its flights stand still here and move out with the walkways below.
    off = 82 - OUT
    x0, x1 = off - 101, off - 125
    stops = list(range(44, HIGH + 1, STEP))
    for x in (x0, x1):
        for z in (-10, 46):
            p.girder("Primary", (x, 1, z), (x, HIGH + 10, z), 4, 4.6, ribs=22)
            p.plate("Hardware", (x, 0.8, z), (7.5, 1.6, 7.5), 0.4)
        for y in stops:
            p.girder("Hardware", (x, y - 2.6, -8), (x, y - 2.6, 44), 1.6, 2.4)
    for low, high in zip([0] + stops, stops):
        middle = (low + high) / 2
        for x, z0, z1, y0, y1 in ((off - 119, 34, 0, low, middle), (off - 107, 0, 34, middle, high)):
            for s in sides():
                p.girder("Primary", (x + s * 5, y0 - 1, z0), (x + s * 5, y1 - 1, z1), 1, 2.6, ends=False)
                p.rail((x + s * 5, z0), (x + s * 5, z1), y0, y1)
            steps = round((y1 - y0) / 1.2)
            for i in range(steps):
                t = (i + 0.5) / steps
                p.plate("Secondary", (x, y0 + (y1 - y0) * (i + 1) / steps - 0.25, z0 + (z1 - z0) * t), (9.4, 0.5, 34 / steps + 0.35), 0.1)
        p.plate("Secondary", (off - 113, middle - 0.5, -5.5), (24, 1, 11), 0.2)
        p.rail((off - 124.5, -10.6), (off - 101.5, -10.6), middle)
        p.rail((off - 124.6, -10.6), (off - 124.6, 0), middle)
        p.rail((off - 101.4, -10.6), (off - 101.4, 0), middle)
        if high not in LEVELS:
            # Nothing to step off to: the landing only turns around.
            p.plate("Secondary", (off - 113, high - 0.5, 39.5), (24, 1, 11), 0.2)
            p.rail((off - 124.6, 44.6), (off - 101.4, 44.6), high)
            p.rail((off - 124.6, 34.6), (off - 124.6, 44.6), high)
            p.rail((off - 101.4, 34.6), (off - 101.4, 44.6), high)
            continue
        # The landing reaches over to the walkway.
        p.plate("Secondary", (off - 103.5, high - 0.5, 39.5), (43, 1, 11), 0.2)
        for z in (35, 44):
            p.girder("Hardware", (off - 125, high - 2.2, z), (-OUT, high - 2.2, z), 1.4, 2.4, ends=False)
        p.rail((off - 124.6, 44.6), (-OUT, 44.6), high)
        p.rail((off - 124.6, 34.6), (off - 124.6, 44.6), high)
        p.rail((off - 101, 34.4), (-OUT, 34.4), high)
        if high == HIGH:
            p.rail((off - 124.6, 34.4), (off - 113, 34.4), high)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE}


def dock_lift():
    p = Piece("DockLift" + NAME, (50, 120, 40), 8)
    cx, cz = LIFT
    stops = (22, *(y + 14 for y in range(44, HIGH + 1, STEP)), HIGH + 22)
    for x in (cx - 11.5, cx + 11.5):
        for z in (cz - 11.5, cz + 11.5):
            p.girder("Primary", (x, 1, z), (x, HIGH + 24, z), 3, 3.4)
            p.plate("Hardware", (x, 0.8, z), (6, 1.6, 6), 0.4)
        for y in stops:
            p.girder("Hardware", (x, y, cz - 10), (x, y, cz + 10), 1.8, 2.2)
    for z in (cz - 11.5, cz + 11.5):
        for i, y in enumerate(stops):
            p.girder("Hardware", (cx - 10, y, z), (cx + 10, y, z), 1.8, 2.2)
            if i:
                p.girder("Hardware", (cx - 10, stops[i - 1] + 1, z), (cx + 10, y - 1, z), 1.2, 1.6)
    # The winch on top, and the floor plate under the car.
    p.plate("Primary", (cx, HIGH + 25, cz), (27, 2, 27), 0.4)
    p.turned("Accent", R(cx - 6, HIGH + 29.5, cz), R(cx + 6, HIGH + 29.5, cz), [(0, 3.6), (0.08, 3.6), (0.1, 2.6), (0.9, 2.6), (0.92, 3.6), (1, 3.6)], 24)
    for s in sides():
        p.plate("Hardware", (cx + s * 7.4, HIGH + 28.4, cz), (2, 5, 6), 0.4)
    p.plate("Hardware", (cx + 10.5, HIGH + 28.6, cz + 1), (4, 5.4, 9), 0.6)
    p.plate("Primary", (cx, 0.35, cz), (26, 0.7, 26), 0.2)
    for y in LEVELS:
        p.plate("Secondary", ((OUT + cx - 10) / 2, y - 0.5, 35), (cx - 10 - OUT + 1, 1, 18), 0.2)
        for z in (26.2, 43.8):
            p.girder("Hardware", (OUT - 1, y - 2.2, z), (cx - 11, y - 2.2, z), 1.4, 2.4, ends=False)
            p.rail((OUT, z), (cx - 11, z), y)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE}


def dock_car():
    """The lift's car, standing on the ground floor. It is open towards the dock."""
    p = Piece("DockLiftCar", (22, 14, 22), 9)
    cx, cz = LIFT
    p.plate("Secondary", (cx, 0.9, cz), (19, 1.0, 19), 0.25)
    p.plate("Primary", (cx, 12.2, cz), (19, 1.2, 19), 0.3)
    p.plate("Glow", (cx, 11.5, cz), (11, 0.4, 11), 0.1)
    for x in (cx - 8.8, cx + 8.8):
        for z in (cz - 8.8, cz + 8.8):
            p.plate("Accent", (x, 6.6, z), (1.1, 10.4, 1.1), 0.2)
    for z in (cz - 8.8, cz + 8.8):
        for y in (3.6, 5.6):
            p.tube("Accent", (cx - 8.8, y, z), (cx + 8.8, y, z), 0.3)
    for y in (3.6, 5.6):
        p.tube("Accent", (cx + 8.8, y, cz - 8.8), (cx + 8.8, y, cz + 8.8), 0.3)
    p.plate("Primary", (cx + 7.6, 4.6, cz - 6), (1.4, 5, 3), 0.3)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Glow": WARM}


def dock_gate():
    """The gate that closes the shaft at a stop while the car is somewhere else. It stands at the hangar floor's stop."""
    p = Piece("DockGate", (3, 7, 22), 17)
    x, z = LIFT[0] - 11, LIFT[1]
    p.rail((x, z - 8.4), (x, z + 8.4), 1.4)
    p.plate("Accent", (x, 4.9, z), (0.6, 2.4, 6), 0.15)
    return p, {"Accent": OCHRE, "Hardware": EDGE}


def dock_spine():
    p = Piece("DockSpine" + NAME, (110, 190, 70), 10)
    board, big = BOARD
    # Where the couplings reach for the mech: the middle of its back.
    grip = 66 if NAME == "" else LEVELS[-2] + 22
    for s in sides():
        m, _ = p.girder("Primary", (s * 40, 4, SPINE), (s * 40, TOP + 40, SPINE), 18, 20, up=(0, 0, 1), ribs=20)
        p.plate("Hardware", (s * 40, 2, SPINE), (26, 4, 27), 1)
        for y in range(62, TOP - 30, 56):
            p.plate("Hardware", (s * 40, y, SPINE), (21, 6, 23), 0.8)
        for k in range(3):
            p.hose([R(s * (22 + k * 4), 4, SPINE - 9), R(s * (22 + k * 4), 60, SPINE - 9 + k), R(s * (22 + k * 3.5), TOP - 38, SPINE - 9), R(s * (24 + k * 3), TOP - 16, SPINE - 7)], 1.2, sides=10)
        # The power couplings that reach for the mech's back, under a walkway.
        p.girder("Accent", (s * 22, grip, SPINE - 3), (s * 17, grip, SPINE - 43), 6, 6, ribs=9)
        p.turned("Primary", R(s * 17, grip, SPINE - 42), R(s * 17, grip, SPINE - 52), [(0, 4), (0.1, 5.6), (0.35, 5.6), (0.4, 4.6), (0.6, 4.6), (0.65, 6), (0.95, 6), (1, 5)], 32)
        p.piston(R(s * 28, grip - 15, SPINE - 5), R(s * 19, grip - 4, SPINE - 31), 1.8)
        p.hose([R(s * 26, grip + 8, SPINE - 5), R(s * 25, grip - 6, SPINE - 15), R(s * 21, grip - 9, SPINE - 29), R(s * 17.5, grip - 4.5, SPINE - 40)], 1.5, sides=10)
    for low in range(10, TOP - 40, 90):
        p.girder("Hardware", (-32, low, SPINE + 2), (32, low + 34, SPINE + 2), 5, 6, up=(0, 0, 1))
        p.girder("Hardware", (32, low, SPINE - 2), (-32, low + 34, SPINE - 2), 5, 6, up=(0, 0, 1))
    for y in (50, 94, 136) if NAME == "" else range(50, TOP - 20, 45):
        p.girder("Primary", (-32, y, SPINE), (32, y, SPINE), 9, 9, ribs=10)
    # The board with the bay number. The number itself is a sign in Studio.
    p.slab("Primary", frame(R(0, board, SPINE - 9), (-1, 0, 0), (0, 0, 1)), box(-46 * big, -22 * big, 46 * big, 22 * big, 4), 6, 1, both=True)
    p.band("Hardware", frame(R(0, board, SPINE - 15), (-1, 0, 0), (0, 0, 1)), box(-46 * big, -22 * big, 46 * big, 22 * big, 4), 1.4, 4, 0, 1)
    p.slab("Secondary", frame(R(0, board, SPINE - 15), (-1, 0, 0), (0, 0, 1)), box(5 - 46 * big, 5 - 22 * big, 46 * big - 5, 22 * big - 5, 2), 0.5, 0.15)
    for s in sides():
        p.plate("Glow", (s * (46 * big + 4), board, SPINE - 14), (2.4, 40 * big, 3), 0.4)
        p.plate("Primary", (s * (46 * big + 4), board, SPINE - 11), (5, 42 * big, 4), 0.6)
        for y in (board - 12, board + 12):
            p.girder("Hardware", (s * 30, y, SPINE - 3), (s * 30, y, SPINE - 5), 6, 6)
    return p, {"Primary": SOOT, "Secondary": "#242628", "Accent": OCHRE, "Hardware": EDGE, "Detail": "#1f2022", "Glow": COOL}


def dock_floor():
    """The turntable: a low round deck of plates, a slotted ring around it and the marks for the clamps."""
    p = Piece("DockFloor" + NAME, (170, 3, 170), 11)
    edge = RINGS[-1][1] + 8.5
    p.turned("Primary", R(0, 0, 0), R(0, 0.9, 0), [(0, edge), (0.5, edge), (1, edge - 0.8)], 96)
    p.turned("Hardware", R(0, 0.5, 0), R(0, 1.15, 0), [(0, edge - 7), (0.6, edge - 7), (1, edge - 7.6)], 96)
    up = lambda x, z, turn=0.0: frame(R(x, 1.1, z), (1, 0, 0), (0, 1, 0)) @ Matrix.Rotation(turn, 4, "Z")
    for r0, r1, count in RINGS:
        for i in range(count):
            a0, a1 = 2 * math.pi * i / count, 2 * math.pi * (i + 1) / count
            gap0, gap1 = 0.35 / r0, 0.35 / r1
            arc = [(math.cos(a0 + gap1 + (a1 - a0 - 2 * gap1) * k / 4) * r1, math.sin(a0 + gap1 + (a1 - a0 - 2 * gap1) * k / 4) * r1) for k in range(5)]
            arc += [(math.cos(a1 - gap0 - (a1 - a0 - 2 * gap0) * k / 4) * r0, math.sin(a1 - gap0 - (a1 - a0 - 2 * gap0) * k / 4) * r0) for k in range(5)]
            p.slab("Secondary", up(0, 0), arc, 0.5, 0.18)
    p.turned("Secondary", R(0, 0.6, 0), R(0, 1.6, 0), [(0, 30), (0.8, 30), (1, 29.6)], 64)
    p.turned("Hardware", R(0, 1, 0), R(0, 1.8, 0), [(0, 12), (0.7, 12), (1, 11.4)], 48)
    for i in range(12):
        a = 2 * math.pi * i / 12
        p.bolt(up(math.cos(a) * 21, math.sin(a) * 21), 0, 0, 0.5, 1)
    marks = 24 if NAME == "" else RINGS[-1][2]
    for i in range(marks):
        a = 2 * math.pi * (i + 0.5) / marks
        at = frame(R(math.cos(a) * (edge - 4), 0.8, math.sin(a) * (edge - 4)), R(math.cos(a), 0, math.sin(a)), R(math.sin(a), 0, -math.cos(a)))
        p.slab("Accent", at, box(-2, -5, 2, 5, 0.6), 0.45, 0.15)
    # Pressed almost flat, because mechs stand on the hangar floor itself and roll over this.
    for bm in p.mesh.values():
        for v in bm.verts:
            v.co.z *= 0.15
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE, "Detail": STEEL}


def dock_clamp():
    """A jaw that holds the foot of a mech, at the middle of its own block. It points to -x. Its lamp is the Glow mesh."""
    p = Piece("DockClamp", (16, 7, 14), 12)
    side = lambda z: frame(R(0, 0, z), (1, 0, 0), (0, 0, 1))
    for z in (-6, 3.6):
        p.slab("Primary", side(z), [(-3, 0), (6.5, 0), (6.5, 3), (3, 6), (-1.5, 6), (-3, 3.6)], 2.4, 0.3, both=True)
    p.plate("Primary", (1.8, 0.6, 0), (11, 1.2, 13), 0.3)
    p.slab("Accent", side(-4), [(-7, 2.2), (-4.6, 1.2), (2, 2.6), (2, 5), (-3.6, 5), (-7, 4.2)], 8, 0.4, both=True)
    p.turned("Hardware", R(0.4, 3.8, -7), R(0.4, 3.8, 7), [(0, 1.0), (0.04, 1.5), (0.1, 1.5), (0.12, 1.1), (0.88, 1.1), (0.9, 1.5), (0.96, 1.5), (1, 1.0)], 20)
    for z in (-2, 2):
        p.piston(R(6, 1.8, z), R(1.6, 4.2, z), 0.8)
    p.plate("Glow", (4.6, 5.2, 0), (1.6, 0.8, 6.6), 0.2)
    p.plate("Hardware", (4.6, 4.2, 0), (2.6, 1.6, 7.6), 0.3)
    return p, {"Primary": SOOT, "Accent": OCHRE, "Hardware": EDGE, "Detail": STEEL, "Glow": WARM}


def dock_rack():
    """Shelves for mech parts, with its middle on the floor."""
    p = Piece("DockRack", (150, 130, 80), 13)
    for x in (-62, 0, 62):
        for z in (-29, 29):
            p.girder("Primary", (x, 1, z), (x, 120, z), 6, 7, ribs=24)
            p.plate("Hardware", (x, 0.8, z), (11, 1.6, 12), 0.4)
    for y in (8, 46, 84):
        for z in (-29, 29):
            p.girder("Accent", (-59, y, z), (59, y, z), 4.6, 6, ribs=20)
        for x in (-46, -15.5, 15.5, 46):
            p.plate("Secondary", (x, y + 3.6, 0), (29.6, 1.2, 60), 0.25)
        for x in (-31, 31):
            p.girder("Hardware", (x, y - 0.4, -27), (x, y - 0.4, 27), 3, 4)
    for x0, x1 in ((-60, -2), (2, 60)):
        p.girder("Hardware", (x0, 12, 32), (x1, 78, 32), 2, 3)
        p.girder("Hardware", (x1, 12, 34), (x0, 78, 34), 2, 3)
    p.plate("Primary", (0, 123, 0), (140, 6, 70), 1)
    p.plate("Glow", (0, 119.6, -14), (108, 1, 6), 0.2)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE, "Glow": WARM}


def dock_rig():
    """The pilot's rig, open at the back: the pilot stands at the middle and looks along -z at the mech."""
    p = Piece("DockRig", (22, 15, 14), 14)
    p.turned("Hardware", R(0, 0, 0), R(0, 0.9, 0), [(0, 5.2), (0.7, 5.2), (1, 4.7)], 40)
    p.turned("Secondary", R(0, 0.6, 0), R(0, 1.05, 0), [(0, 3.6), (0.7, 3.6), (1, 3.4)], 32)
    p.loop("Glow", [R(math.cos(a) * 4.15, 0.95, math.sin(a) * 4.15) for a in [2 * math.pi * i / 40 for i in range(40)]], 0.16)
    for s in sides():
        p.plate("Primary", (s * 7.4, 1.1, -1), (4.6, 2.2, 7.5), 0.4)
        p.slab("Primary", frame(R(s * 7.4 - 1.1, 2, -1), (0, 1, 0), (0, 0, 1)), [(-1.8, 0), (2.2, 0), (1.6, 5), (2.4, 10.6), (-1.0, 10.6), (-1.8, 5)], 2.2, 0.3, both=True)
        p.joint(R(s * 6.2, 6.4, -1.6), R(s * 4.6, 6.4, -1.6), 1.1)
        p.plate("Accent", (s * 4.6, 6.4, -3), (1.1, 1.3, 3.6), 0.25)
        p.tube("Hardware", (s * 4.6, 6.4, -4.6), (s * 3.2, 6.4, -4.6), 0.35)
        p.plate("Glow", (s * 6.05, 8.6, -1.6), (0.3, 3, 0.7), 0.08)
        for z in (-3, 1):
            p.bolt(frame(R(s * 7.4, 2.2, z), (1, 0, 0), (0, 1, 0)), 1.7, 0, 0, 0.3)
    # No beam across the top, so nothing stands between a new player and their mech.
    for a in sides():
        p.plate("Hardware", (a * 7.4, 12.9, -1.2), (3.2, 0.9, 4.6), 0.25)
    return p, {"Primary": SOOT, "Secondary": DECK, "Accent": OCHRE, "Hardware": EDGE, "Detail": STEEL, "Glow": AMBER}


def dock_desk():
    """The builder's desk. Its user stands at +z and looks along -z at the board."""
    p = Piece("DockDesk", (20, 14, 9), 15)
    side = frame(R(-8.2, 0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Primary", side, [(-2.6, 0), (2.2, 0), (2.2, 3), (1.2, 4.9), (-2.8, 4.3), (-3, 3.4), (-1.8, 2.6)], 16.4, 0.3, both=True)
    p.plate("Hardware", (0, 0.4, 0), (18, 0.8, 6.4), 0.2)
    top = frame(R(0, 4.75, 0), (1, 0, 0), (0, 1, 0.15))
    p.slab("Secondary", top, box(-7.6, -1.6, 7.6, 1.9, 0.4), 0.3, 0.1)
    p.slab("Primary", frame(R(0, 9.4, -2.4), (1, 0, 0), (0, 0, 1)) @ Matrix.Rotation(math.pi, 4, "Y"), box(-8.6, -3.8, 8.6, 3.8, 0.8), 1, 0.25, both=True)
    p.band("Accent", frame(R(0, 9.4, -2.4), (1, 0, 0), (0, 0, 1)), box(-8.6, -3.8, 8.6, 3.8, 0.8), 0.3, 0.9, 0, 0.25)
    for s in sides():
        p.tube("Hardware", (s * 5.5, 3.8, -1.9), (s * 5.5, 6.6, -1.9), 0.45)
    return p, {"Primary": SOOT, "Secondary": "#242628", "Accent": OCHRE, "Hardware": EDGE, "Detail": STEEL}


def dock_kit():
    """What lies around: a tool chest, a hose reel and a spare foot on a pallet, as Danny's agent asked in D124."""
    p = Piece("DockProps", (36, 14, 34), 16)
    p.plate("Accent", (10, 3.4, -8), (9, 5.6, 5), 0.4)
    for y in (1.8, 3.2, 4.6):
        p.plate("Hardware", (10, y, -10.6), (8, 0.35, 0.5), 0.1)
    for x in (6.6, 13.4):
        for z in (-9.6, -6.4):
            p.turned("Detail", R(x, 0.6, z - 0.3), R(x, 0.6, z + 0.3), [(0, 0.5), (0.2, 0.62), (0.8, 0.62), (1, 0.5)], 14)
    p.plate("Primary", (-9, 0.8, -8), (13, 1.6, 8), 0.4)
    for z in (-11, -5):
        p.slab("Primary", frame(R(-9, 1.5, z), (1, 0, 0), (0, 0, 1)), [(-3, 0), (3, 0), (1, 5.4), (-1, 5.4)], 0.8, 0.15, both=True)
    p.turned("Secondary", R(-9, 6, -10.8), R(-9, 6, -5.6), [(0, 5), (0.08, 5), (0.1, 3), (0.9, 3), (0.92, 5), (1, 5)], 32)
    for i in range(6):
        z = -10 + i * 0.72
        p.loop("Detail", [R(-9 + math.cos(a) * 3.6, 6 + math.sin(a) * 3.6, z) for a in [2 * math.pi * k / 28 for k in range(28)]], 0.42)
    p.hose([R(-9, 2.5, -6), R(-14, 0.6, -2), R(-10, 0.5, 2), R(-15, 0.5, 5)], 0.42, sides=8)
    for z in (4, 9, 14):
        p.plate("Hardware", (8, 0.6, z), (24, 1.2, 2.2), 0.2)
    for x in range(-3, 20, 4):
        p.plate("Hardware", (x, 1.6, 9), (3.2, 0.7, 13), 0.12)
    p.slab("Primary", frame(R(1, 1.9, 9), (1, 0, 0), (0, 1, 0)), [(-1, -5), (12, -5), (15, -3), (15, 3), (12, 5), (-1, 5)], 3.4, 0.6, both=True)
    p.slab("Secondary", frame(R(4, 5.2, 9), (1, 0, 0), (0, 1, 0)), box(-2, -3.6, 6.5, 3.6, 1), 2, 0.4)
    p.joint(R(5.5, 8.6, 5), R(5.5, 8.6, 13), 2.4)
    return p, {"Primary": "#6d6f70", "Secondary": OCHRE, "Accent": RED, "Hardware": EDGE, "Detail": "#2a2b2d"}


SIZED = (dock_frame, dock_strips, dock_decks, dock_bridge, dock_stairs, dock_lift, dock_spine, dock_floor)
PIECES = [(make, "") for make in (dock_frame, dock_strips, dock_decks, dock_bridge, dock_stairs, dock_lift, dock_car, dock_gate, dock_spine, dock_floor, dock_clamp, dock_rack, dock_rig, dock_desk, dock_kit)]
PIECES += [(make, size) for size in SIZES if size for make in SIZED]


def split(objects):
    """Cuts a mesh that is over the 20,000 triangles Roblox takes into several, from the bottom up: Accent, Accent2, Accent3.

    It only cuts between loose pieces such as posts and bolts, so no edge or shading changes."""
    made = []
    for o in objects:
        made.append(o)
        size = [len(f.vertices) - 2 for f in o.data.polygons]
        if sum(size) <= MOST:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        left, pieces = set(bm.faces), []
        for start in bm.faces:
            if start not in left:
                continue
            left.remove(start)
            piece = [start]
            for f in piece:
                for other in {g for v in f.verts for g in v.link_faces} & left:
                    left.remove(other)
                    piece.append(other)
            low = min(v.co.z for f in piece for v in f.verts)
            side = sum(f.calc_center_median().x for f in piece) > 0
            pieces.append((round(low / STEP), side, len(pieces), [f.index for f in piece]))
        bm.free()
        groups, count = [set()], 0
        for *_, piece in sorted(pieces):
            more = sum(size[i] for i in piece)
            if count + more > MOST:
                groups.append(set())
                count = 0
            groups[-1].update(piece)
            count += more
        whole = o.data
        for number, group in enumerate(groups, 1):
            part = o
            if number > 1:
                part = o.copy()
                part.name = part["channel"] = f"{o.name}{number}"
                bpy.context.scene.collection.objects.link(part)
                made.append(part)
            bm = bmesh.new()
            bm.from_mesh(whole)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in group], context="FACES")
            part.data = bpy.data.meshes.new(part.name)
            bm.to_mesh(part.data)
            bm.free()
            part.data.materials.append(whole.materials[0])
    return made


def main():
    out, *only = sys.argv[sys.argv.index("--") + 1 :]
    out = os.path.abspath(out)
    folder, jobs = os.path.join(out, "map", "large"), out + "-jobs"
    os.makedirs(folder, exist_ok=True)
    os.makedirs(jobs, exist_ok=True)
    names, lines = [], []
    for make, size in PIECES:
        if only and make.__name__ + size not in only:
            continue
        use(size)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        p, colors = make()
        objects, _ = p.finish()
        paint(objects, {channel: (color, "Neon" if channel == "Glow" else "Metal") for channel, color in colors.items()})
        objects = split(objects)
        counts = {o.name: sum(len(f.vertices) - 2 for f in o.data.polygons) for o in objects}
        low = [min(v.co[i] for o in objects for v in o.data.vertices) for i in range(3)]
        high = [max(v.co[i] for o in objects for v in o.data.vertices) for i in range(3)]
        print("DOCK", p.name, sum(counts.values()), counts, "x", round(low[0], 1), round(high[0], 1), "y", round(low[2], 1), round(high[2], 1), "z", round(-high[1], 1), round(-low[1], 1))
        path = os.path.join(folder, f"{p.name}.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_extras=True)
        meshes = meshes_of(path)
        with open(os.path.join(jobs, f"{p.name}.json"), "w") as f:
            json.dump({"part": {"name": p.name, "meshes": meshes}}, f, separators=(",", ":"))
        names.append(p.name)
        lines.append(f"\t{p.name} = {{")
        for mesh in meshes:
            x, y, z = mesh["p"]
            lines.append(f'\t\t{mesh["c"]} = {{ at = Vector3.new({x:g}, {y:g}, {z:g}), color = "{mesh["color"]}" }},')
        lines.append("\t},")
    if only:
        return
    with open(os.path.join(jobs, "index.json"), "w") as f:
        json.dump(names, f)
    with open(os.path.join(HERE, "dock_meshes.luau"), "w") as f:
        f.write("-- Where each mesh of the dock goes, from its middle, and its color. Written by dock.py: change it there.\nreturn {\n" + "\n".join(lines) + "\n}\n")


if __name__ == "__main__":
    main()
