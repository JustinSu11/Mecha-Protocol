"""The mech dock of docs/maps/giant-bay.md: its spine, floor, gate, clamps, racks and pilot station.

python models/map/dock.py -- <out folder> writes map/large/<piece>.glb for each piece, the jobs that models/kit/plugin.py packs
for the upload, and models/map/dock_meshes.luau with where each mesh goes. models/map/dock.luau puts them into a dock.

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
import bay  # noqa: E402
from kit.build import paint  # noqa: E402
from kit.kit import Part, along, box, frame  # noqa: E402
from kit.studio import meshes_of  # noqa: E402

# Every bay has the same dock, for mechs of up to 330 studs. Justin chose that on 2026-12-24, and a lift like MechWarrior 5's
# in place of walkways. Where things stand is in models/map/dock.luau and src/shared/DockPlan.luau.
TOP = 344  # the height of the hoses on the spine
SPINE = 198  # how far behind the middle it stands: the biggest mech reaches 165
GRIP = 174  # where the couplings reach for the mech: the middle of its back
BOARD = 352, 1.7  # middle and size of the board with the bay number
# The rings of plates in the floor: inner and outer edge, and how many plates.
RINGS = ((31, 53, 12), (54, 76.5, 24), (77.5, 104, 30), (105, 134, 40), (135, 168, 48), (169, 202, 60), (203, 236, 72))
MOST = 20000  # triangles in one mesh, which is Roblox's limit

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

    def bolt(self, place, x, y, z, r=0.34, channel="Detail"):
        """The kit's bolt as one low cap. There are hundreds, and a pilot sees most of them from more than 50 studs away."""
        m = place @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(self.random.random(), 4, "Z")
        corners = [2 * math.pi * i / 6 for i in range(6)]
        self.loft(channel, m, [[(math.cos(a) * r * k, math.sin(a) * r * k, h * r) for a in corners] for k, h in ((1.3, -0.1), (1.2, 0.4), (0.8, 1.05))])

    def tube(self, channel, a, b, r, sides=12):
        self.turned(channel, R(*a), R(*b), [(0, r), (1, r)], sides)

    def rail(self, a, b, y):
        """A railing from a to b, both (x, z): two pipes, posts on flanges and a toe board."""
        count = max(round(math.dist(a, b) / 11), 1)
        for h in (2.5, 4.5):
            self.tube("Accent", (a[0], y + h, a[1]), (b[0], y + h, b[1]), 0.3)
        for i in range(count + 1):
            t = i / count
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            self.turned("Accent", R(x, y, z), R(x, y + 4.7, z), [(0, 0.6), (0.06, 0.6), (0.07, 0.3), (1, 0.3)], 6)
        m = along(R(a[0], y, a[1]), R(b[0], y, b[1]))
        self.slab("Hardware", m, box(-0.12, -0.05, 0.12, 1.05), math.dist(a, b), 0.05)


def sides():
    return (-1, 1)


def dock_gate():
    """The gate of the lift: one on its platform, and one where a pilot walks in. It stands along z."""
    p = Piece("DockGate", (3, 7, 22), 17)
    # Hip high for a pilot of 5 studs, like the railing of the platform in bay.py, and thin enough to see the pilot behind it.
    for z in (-8.4, -4.2, 0, 4.2, 8.4):
        p.plate("Hardware", (0, 1.6, z), (0.35, 3.2, 0.35), 0.06)
    p.plate("Accent", (0, 3.2, 0), (0.42, 0.35, 17.2), 0.08)
    p.plate("Hardware", (0, 2.2, 0), (0.22, 0.22, 17), 0.05)
    p.plate("Accent", (0, 1.1, 0), (0.44, 1.3, 7), 0.1)
    return p, {"Accent": OCHRE, "Hardware": EDGE}


def dock_spine():
    p = Piece("DockSpine", (110, 190, 70), 10)
    board, big = BOARD
    for s in sides():
        m, _ = p.girder("Primary", (s * 40, 4, SPINE), (s * 40, TOP + 40, SPINE), 18, 20, up=(0, 0, 1), ribs=20)
        p.plate("Hardware", (s * 40, 2, SPINE), (26, 4, 27), 1)
        for y in range(62, TOP - 30, 56):
            p.plate("Hardware", (s * 40, y, SPINE), (21, 6, 23), 0.8)
        for k in range(3):
            p.hose([R(s * (22 + k * 4), 4, SPINE - 9), R(s * (22 + k * 4), 60, SPINE - 9 + k), R(s * (22 + k * 3.5), TOP - 38, SPINE - 9), R(s * (24 + k * 3), TOP - 16, SPINE - 7)], 1.2, sides=10)
        # The power couplings that reach for the mech's back.
        p.plate("Hardware", (s * 24, GRIP - 6, SPINE - 6.5), (15, 32, 4), 0.8)
        p.girder("Accent", (s * 22, GRIP, SPINE - 3), (s * 17, GRIP, SPINE - 43), 6, 6, ribs=9)
        p.turned("Primary", R(s * 17, GRIP, SPINE - 42), R(s * 17, GRIP, SPINE - 52), [(0, 4), (0.1, 5.6), (0.35, 5.6), (0.4, 4.6), (0.6, 4.6), (0.65, 6), (0.95, 6), (1, 5)], 32)
        p.piston(R(s * 28, GRIP - 15, SPINE - 5), R(s * 19, GRIP - 4, SPINE - 31), 1.8)
        p.hose([R(s * 26, GRIP + 8, SPINE - 5), R(s * 25, GRIP - 6, SPINE - 15), R(s * 21, GRIP - 9, SPINE - 29), R(s * 17.5, GRIP - 4.5, SPINE - 40)], 1.5, sides=10)
    for low in range(10, TOP - 40, 90):
        p.girder("Hardware", (-32, low, SPINE + 2), (32, low + 34, SPINE + 2), 5, 6, up=(0, 0, 1))
        p.girder("Hardware", (32, low, SPINE - 2), (-32, low + 34, SPINE - 2), 5, 6, up=(0, 0, 1))
    # One of the beams between them carries the couplings.
    for y in [GRIP - 6] + [y for y in range(50, TOP - 20, 45) if abs(y - GRIP) > 25]:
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
    p = Piece("DockFloor", (170, 3, 170), 11)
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
            p.loft("Secondary", up(0, 0), [[(x, y, h) for x, y in arc] for h in (0, 0.5)])
    p.turned("Secondary", R(0, 0.6, 0), R(0, 1.6, 0), [(0, 30), (0.8, 30), (1, 29.6)], 64)
    p.turned("Hardware", R(0, 1, 0), R(0, 1.8, 0), [(0, 12), (0.7, 12), (1, 11.4)], 48)
    for i in range(12):
        a = 2 * math.pi * i / 12
        p.bolt(up(math.cos(a) * 21, math.sin(a) * 21), 0, 0, 0.5, 1)
    marks = RINGS[-1][2]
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


PIECES = (dock_gate, dock_spine, dock_floor, dock_clamp, dock_rack, dock_rig, dock_desk, dock_kit)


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
            pieces.append((round(low / 36), side, len(pieces), [f.index for f in piece]))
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
    for make in PIECES:
        if only and make.__name__ not in only:
            continue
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
        for mesh in sorted(meshes, key=lambda mesh: mesh["c"]):
            x, y, z = mesh["p"]
            lines.append(f'\t\t{mesh["c"]} = {{ at = Vector3.new({x:g}, {y:g}, {z:g}), color = "{mesh["color"]}" }},')
        lines.append("\t},")
    if only:
        return
    # The lift is modeled in bay.py, with one mesh for each piece that takes the bay's own pictures.
    for m in bay.lift():
        x, y, z = ((min(p[i] for p in m.points) + max(p[i] for p in m.points)) / 2 for i in range(3))
        lines.append(f'\t{m.name} = {{\n\t\tTrim = {{ at = Vector3.new({round(x, 3) + 0:g}, {round(y, 3) + 0:g}, {round(z, 3) + 0:g}), color = "bfbdb6" }},\n\t}},')
    with open(os.path.join(jobs, "index.json"), "w") as f:
        json.dump(names, f)
    with open(os.path.join(HERE, "dock_meshes.luau"), "w") as f:
        f.write("-- Where each mesh of the dock goes, from its middle, and its color. Written by dock.py: change it there.\nreturn {\n" + "\n".join(lines) + "\n}\n")


if __name__ == "__main__":
    main()
