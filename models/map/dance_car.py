"""The dance car of The Getaway: a stolen prison wagon turned into a party truck, pulled around the hangar by a mech.

python3.13 models/map/dance_car.py <out folder> [check] writes <out>/map/large/DanceCar.glb, checks the sizes, floating pieces
and flickering faces, and renders the views and a contact sheet. With `check` it stops before the pictures.

Everything is written in the car's Roblox axes: x wide, y up and -z forward, with 0 on the hangar floor under its middle. The
code of the game puts glowing tiles into the recess of the deck, 36 people on the deck and a DJ on the stage, so those spaces
stay empty. The channels of the kit are renamed at the end: Primary is Armor, Secondary Steel, Accent Trim and Hardware Dark.
"""

import math
import os
import sys
from collections import Counter
from contextlib import contextmanager

import bpy  # first: bmesh and mathutils only exist once it is loaded
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from dock import Piece, R  # noqa: E402
from kit.build import paint, srgb  # noqa: E402
from kit.kit import _islands, _touch, box, frame  # noqa: E402

DECK, FLOOR, STAGE, TOP = 16.5, 15.0, 19.9, 51.5
WHEEL_Y, WHEEL_X, WHEELS_Z = 6.5, 18.6, (-33.0, -19.5, 19.5, 33.0)
LAMPS = ((-16, -32), (16, -32), (-14, 6), (14, 6))
AIM = (0, DECK, -9)
COLORS = {
    "Armor": ("#a62f25", "Metal"),
    "Trim": ("#b77b30", "Metal"),
    "Steel": ("#565c63", "Metal"),
    "Deck": ("#6f757c", "Metal"),
    "Dark": ("#1d2024", "Metal"),
    "Bone": ("#b9b09c", "Metal"),
    "Glow": ("#ffb35a", "Neon"),
    "DeskGlow": ("#5fd0ff", "Neon"),
}
NAMES = {"Primary": "Armor", "Accent": "Trim", "Secondary": "Steel", "Hardware": "Dark", "Detail": "Steel", "Bone": "Bone", "Deck": "Deck", "Glow": "Glow", "DeskGlow": "DeskGlow"}
# Roblox refuses a mesh over 20,000 triangles.
MOST = 19950


def G(at, u, v):
    """A plane to draw on, in the car's axes. The piece grows along u x v."""
    return frame(R(*at), R(*u), R(*v))


def side(s, x, y=0.0, z=0.0):
    """The plane of a long side, seen from outside: u runs along the car (u = -s * z), v up, and it grows outward."""
    return G((s * x, y, z), (0, 0, -s), (0, 1, 0))


class Car(Piece):
    def __init__(self):
        super().__init__("DanceCar", (46, 52, 92), 21)
        for extra in ("Bone", "Deck", "DeskGlow"):
            self.mesh[extra] = bmesh.new()

    def slab(self, channel, place, outline, depth, *args, **kwargs):
        """The kit's chamfers only go inward on an outline that runs counterclockwise."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
        super().slab(channel, place, outline if area > 0 else outline[::-1], depth, *args, **kwargs)

    def rivet(self, place, x, y, z, r=0.2, plain=False):
        """The car has thousands of small heads, so a plain one is five sided: half the triangles, and the same at this size."""
        if not plain or r < 0.1:
            return super().rivet(place, x, y, z, r, plain)
        rings = [[(math.cos(math.tau * i / 5) * r * k, math.sin(math.tau * i / 5) * r * k, h * r) for i in range(5)] for k, h in ((1.05, -0.4), (0.65, 0.9))]
        self.loft("Detail", place @ Matrix.Translation((x, y, z)), rings)

    @contextmanager
    def brass(self):
        """Rivets and bolts of the armor are brass, as in the approved picture."""
        steel, self.mesh["Detail"] = self.mesh["Detail"], self.mesh["Accent"]
        yield
        self.mesh["Detail"] = steel

    def block(self, channel, x0, y0, z0, x1, y1, z1, cut=0.15, chamfer=0.12):
        """A chamfered block between two corners. Its top is exactly at y1."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        c = min(chamfer, sx * 0.3, sy * 0.3, sz * 0.3)
        outline = box(x0, -z1, x1, -z0, min(cut, sx * 0.3, sz * 0.3))
        self.slab(channel, G((0, y0, 0), (1, 0, 0), (0, 0, -1)), outline, sy, c, both=True)

    def spin(self, channel, a, b, profile, sides=12):
        self.turned(channel, R(*a), R(*b), profile, sides)

    def pin(self, channel, a, b, r, sides=10):
        """A rod with a collar at both ends."""
        long = math.dist(a, b)
        e = min(0.45 / long, 0.2)
        self.spin(channel, a, b, [(0, r), (0, r * 1.35), (e, r * 1.35), (e * 1.3, r), (1 - e * 1.3, r), (1 - e, r * 1.35), (1, r * 1.35), (1, r)], sides)

    def cable(self, channel, points, r, sides=8, clamps=False):
        self.hose([R(*q) for q in points], r, channel, sides, clamps)

    def head(self, place, x, y, z=0.0, r=0.2):
        """A low rivet head, cheap enough for hundreds."""
        self.rivet(place, x, y, z, r, plain=True)

    def plate_on(self, channel, place, outline, depth, rim=0.55, chips=0, rivets=True):
        """A bolted armor panel: a chipped slab with a row of rivets along its edge."""
        self.slab(channel, place, self.chipped(outline, chips, 0.8), depth, min(0.18, depth * 0.45))
        # A rivet in the corner of a cut plate would hang in the air.
        rim = max(rim, (outline[0][0] - min(q[0] for q in outline)) / 2 + 0.35)
        if rivets:
            with self.brass():
                us, vs = [q[0] for q in outline], [q[1] for q in outline]
                u0, u1, v0, v1 = min(us) + rim, max(us) - rim, min(vs) + rim, max(vs) - rim
                for i in range(max(int((u1 - u0) / 2.6), 1) + 1):
                    u = u0 + (u1 - u0) * i / max(int((u1 - u0) / 2.6), 1)
                    self.head(place, u, v0, depth)
                    self.head(place, u, v1, depth)

    # Running gear

    def wheel(self, s, z):
        """A heavy lugged tire on a dished steel wheel. The lowest lug lies flat on the floor."""
        c = (s * WHEEL_X, WHEEL_Y, z)
        at = lambda x: (s * x, WHEEL_Y, z)
        tire = [(0, 3.7), (0, 5.0), (0.07, 5.55), (0.2, 5.9), (0.45, 5.9), (0.47, 5.45), (0.53, 5.45), (0.55, 5.9), (0.8, 5.9), (0.93, 5.55), (1, 5.0), (1, 4.3), (0.9, 3.9), (0.1, 3.7), (0, 3.7)]
        self.spin("Hardware", at(15.8), at(21.4), tire, 30)
        count = 20
        for row, x0, x1 in ((0, 16.2, 18.55), (1, 18.65, 21.0)):
            for i in range(count):
                a = math.tau * (i + 0.5 * row) / count
                out = (0, -math.cos(a), math.sin(a))
                place = G((0, c[1] + out[1] * 5.7, z + out[2] * 5.7), (1, 0, 0), _cross(out, (1, 0, 0)))
                w = (x1 - x0) / 2
                # The two rows lean against each other, like the tread of a tractor.
                lean = 0.22 if (row == 0) == (s > 0) else -0.22
                shape = [(-w, -0.55 - lean), (w, -0.55 + lean), (w, 0.5 + lean), (-w, 0.5 - lean)]
                # The second row is a hair shorter, so no lug but the lowest one reaches the floor.
                self.slab("Hardware", place @ Matrix.Translation((s * (x0 + x1) / 2, 0, 0)), shape, 0.8 if row == 0 else 0.775, 0.14)
        # The rim: a deep dish, six spokes, a brass hub and the nuts.
        self.spin("Secondary", at(17.0), at(20.9), [(0, 4.1), (1, 4.15), (1, 3.7), (0.72, 3.45), (0.66, 1.0)], 32)
        face = side(s, 19.6, WHEEL_Y, z)
        self.band("Secondary", side(s, 21.0, WHEEL_Y, z), [(math.cos(math.tau * i / 24) * 4.35, math.sin(math.tau * i / 24) * 4.35) for i in range(24)], 0, 0.7, 0, 0.55)
        for i in range(6):
            turn = face @ Matrix.Rotation(math.tau * i / 6 + 0.25, 4, "Z")
            self.slab("Secondary", turn, [(1.2, -0.75), (3.8, -0.42), (3.8, 0.42), (1.2, 0.75)], 1.6, 0.18)
            self.slab("Hardware", turn @ Matrix.Translation((0, 0, 1.55)), [(1.8, -0.2), (3.3, -0.13), (3.3, 0.13), (1.8, 0.2)], 0.2, 0.06)
        self.spin("Accent", at(20.4), at(22.0), [(0, 2.55), (0.45, 2.55), (0.55, 2.05), (0.74, 1.95), (0.78, 1.15), (0.95, 1.0), (1, 0.55)], 20)
        for i in range(6):
            a = math.tau * i / 6 + 0.25
            self.bolt(face, math.cos(a) * 3.5, math.sin(a) * 3.5, 1.55, 0.26, "Deck")
        self.spin("Hardware", at(15.4), at(17.2), [(0, 2.4), (0.3, 3.3), (0.8, 3.3), (1, 2.8)], 20)

    def chassis(self):
        """What shows under the deck: two deep beams, axles, leaf springs, dampers, tanks and pipes."""
        for s in (-1, 1):
            self.girder("Hardware", (s * 10, 11.6, -43), (s * 10, 11.6, 44.5), 2.4, 4.6, ribs=7)
            for i in range(30):
                z = -41 + i * 2.85
                self.bolt(side(s, 11.2, 13.3, z), 0, 0, 0, 0.26)
            # The beam along the deck's edge, which the skirts hang on.
            self.girder("Hardware", (s * 21.2, 14.95, -45), (s * 21.2, 14.95, 45), 1.3, 1.6, ends=False)
        for z in (-42, -26.2, -12, 0, 12, 26.2, 43):
            self.girder("Hardware", (-21, 13.45, z), (21, 13.45, z), 1.5, 1.9, ends=False)
            for s in (-1, 1):
                self.block("Hardware", s * 10 - 1.5, 12.6, z - 1.1, s * 10 + 1.5, 14.0, z + 1.1, 0.3, 0.2)
        for z in WHEELS_Z:
            self.pin("Secondary", (-16, WHEEL_Y, z), (16, WHEEL_Y, z), 0.85, 16)
            for s in (-1, 1):
                self.spin("Hardware", (s * 11.6, WHEEL_Y, z), (s * 15.6, WHEEL_Y, z), [(0, 1.9), (0.08, 2.05), (0.18, 2.05), (0.24, 1.55), (0.38, 1.55), (0.42, 1.8), (0.52, 1.8), (0.56, 1.55), (0.72, 1.55), (0.8, 1.95), (0.95, 1.95), (1, 1.6)], 18)
                # The saddle that hangs the axle on the beam.
                self.slab("Hardware", side(s, 9.4, 0, z), [(-2.4, 9.6), (-1.2, 5.2), (1.2, 5.2), (2.4, 9.6)], 1.3, 0.25)
                self.bolt(side(s, 10.7, WHEEL_Y, z), 0, 0, 0, 0.6)
        for s in (-1, 1):
            for zc in (-26.25, 26.25):
                for k, long in enumerate((8.6, 7.0, 5.4, 3.8)):
                    pts = [R(s * 13.6, 8.9 + k * 0.42 - 1.5 * t * t, zc + long * t) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
                    self.bent("Secondary" if k % 2 else "Hardware", pts, [2.1 - 0.16 * k] * 6, 0.45, R(1, 0, 0))
                self.block("Hardware", s * 13.6 - 1.3, 7.9, zc - 1.2, s * 13.6 + 1.3, 11.0, zc + 1.2, 0.3, 0.25)
                self.block("Hardware", s * 10.6 - 0.6, 10.2, zc - 0.8, s * 13.6, 11.2, zc + 0.8, 0.2, 0.2)
                for d in (-1, 1):
                    self.piston(R(s * 12.6, 12.6, zc + d * 2.0), R(s * 13.4, WHEEL_Y + 1, zc + d * 5.6), 0.65)
                    self.pin("Secondary", (s * 10.5, 12.6, zc + d * 2.0), (s * 13.0, 12.6, zc + d * 2.0), 0.35, 8)
        # Air tanks, boxes and pipes between the wheel pairs.
        for s in (-1, 1):
            for y, z0, z1, r in ((7.4, -11.5, -1.0, 2.5), (6.6, 2.5, 11.5, 2.0)):
                long = z1 - z0
                self.spin("Secondary" if r > 2.2 else "Primary", (s * 15.2, y, z0), (s * 15.2, y, z1), [(0, r * 0.35), (0.03, r * 0.8), (0.09, r), (0.91, r), (0.97, r * 0.8), (1, r * 0.35)], 24)
                for t in (0.22, 0.78):
                    zb = z0 + long * t
                    self.spin("Hardware", (s * 15.2, y, zb - 0.4), (s * 15.2, y, zb + 0.4), [(0, r * 0.96), (0.15, r * 1.13), (0.85, r * 1.13), (1, r * 0.96)], 24)
                    self.block("Hardware", s * 15.2 - 0.5, y + r * 0.8, zb - 0.35, s * 15.2 + 0.5, 14.0, zb + 0.35, 0.1, 0.1)
                    self.block("Hardware", min(s * 10.6, s * 15.2), 12.6, zb - 0.4, max(s * 10.6, s * 15.2), 13.4, zb + 0.4, 0.1, 0.1)
            self.cable("Accent", [(s * 17.3, 9, -10), (s * 18.2, 11.6, -13), (s * 16.5, 12, -18), (s * 14, 9, -19.5)], 0.32, clamps=True)
            self.cable("Hardware", [(s * 15.2, 7.4, -1.2), (s * 16.2, 4.6, 0.6), (s * 15.2, 6.6, 2.7)], 0.45, clamps=True)
            self.cable("Hardware", [(s * 15.2, 8.3, 11.2), (s * 16.5, 10.6, 15), (s * 14.5, 8.5, 18.5), (s * 14, 7.5, 19.5)], 0.4, clamps=True)
            self.cable("Secondary", [(s * 11.4, 10, -41), (s * 12.6, 9, -20), (s * 11.6, 9.4, 0), (s * 12.6, 9, 20), (s * 11.4, 10, 41)], 0.3)
            for z in (-30, -7, 7, 30):
                self.block("Hardware", min(s * 10.5, s * 12.9), 8.6, z - 0.4, max(s * 10.5, s * 12.9), 10.0, z + 0.4, 0.1, 0.1)
        # The gear case and drive shaft, and a finned cooler.
        self.spin("Secondary", (0, 8.4, -5), (0, 8.4, 5), [(0, 1.6), (0.06, 3.0), (0.3, 3.0), (0.36, 3.5), (0.64, 3.5), (0.7, 3.0), (0.94, 3.0), (1, 1.6)], 28)
        self.block("Hardware", -10, 10.4, -2.2, 10, 12.2, 2.2, 0.4, 0.3)
        self.pin("Secondary", (0, 8.4, -33), (0, 8.4, 33), 0.9, 14)
        for z in (-33, -19.5, 19.5, 33):
            self.spin("Hardware", (0, 8.4, z - 1.5), (0, 8.4, z + 1.5), [(0, 1.2), (0.1, 2.0), (0.9, 2.0), (1, 1.2)], 20)
            self.block("Hardware", -0.9, 6.5, z - 0.9, 0.9, 8.4, z + 0.9, 0.2, 0.2)

    # Sides

    def vent_in(self, place, width, height):
        """An armored air slot: red frame and slats over a dark opening."""
        outline = box(-width / 2, -height / 2, width / 2, height / 2, 0.45)
        self.slab("Hardware", place, outline, 0.12, 0.04)
        self.band("Primary", place, outline, -0.25, 0.2, 0, 0.32)
        for i in range(3):
            v = -height / 2 + height * (i + 0.5) / 3
            self.slab("Primary", place, box(-width / 2 + 0.25, v - 0.17, width / 2 - 0.25, v + 0.17, 0.08), 0.28, 0.08)

    def window(self, s):
        """The cream panel left over from the prison wagon, with its barred window."""
        a, v = 23.1, 12.35
        u = s * a
        face = side(s, 22.15)
        panel = box(u - 4.9, 8.4, u + 4.9, 16.2, 1.9)
        self.band("Bone", face, panel, 0, 2.25, 0, 0.6)
        hole = box(u - 2.75, v - 1.75, u + 2.75, v + 1.75, 0.35)
        self.slab("Hardware", side(s, 21.9), hole, 0.3, 0.06)
        self.band("Secondary", side(s, 22.3), box(u - 3.05, v - 2.05, u + 3.05, v + 2.05, 0.5), 0, 0.55, 0, 0.62)
        for d in (-1.25, 0, 1.25):
            self.pin("Secondary", (s * 22.5, v - 1.8, -s * (u + d)), (s * 22.5, v + 1.8, -s * (u + d)), 0.17, 8)
        self.pin("Secondary", (s * 22.38, v, -s * (u - 2.75)), (s * 22.38, v, -s * (u + 2.75)), 0.15, 8)
        with self.brass():
            for du in (-2.8, -0.95, 0.95, 2.8):
                for y in (9.35, 15.25):
                    self.head(face, u + du, y, 0.6, 0.2)

    def skirts(self):
        """A heavy belt of red armor from the deck down over the upper half of the wheels, in two overlapping courses."""
        for s in (-1, 1):
            for end in (-1, 1):

                def span(a0, a1, v0, v1, cut):
                    u0, u1 = sorted((-s * end * a0, -s * end * a1))
                    return box(u0, v0, u1, v1, cut)

                front = end < 0
                # A dark backing shows in the seams, so no wheel shows through them.
                self.slab("Hardware", side(s, 21.75), span(17.4, 45.5, 8.7, 16.1, 0.5), 0.35, 0.1)
                upper = ((28.2, 33.9), (34.1, 39.7), (39.9, 45.5)) if front else ((17.9, 24.7), (24.9, 31.7), (31.9, 38.7), (38.9, 45.5))
                lower = ((28.1, 33.0), (33.2, 40.2), (40.4, 45.5)) if front else ((17.9, 22.6), (22.8, 30.0), (30.2, 37.4), (37.6, 45.5))
                for i, (a0, a1) in enumerate(lower):
                    self.plate_on("Primary", side(s, 21.95), span(a0, a1, 8.45, 13.6, 1.1), 0.45, 0.55, 2)
                    face = side(s, 22.4)
                    u = -s * end * (a0 + a1) / 2
                    if i % 2 == (0 if front else 1):
                        self.vent_in(face @ Matrix.Translation((u, 11.0, 0)), min(a1 - a0 - 1.9, 4.6), 2.5)
                    elif i == 0 or front:
                        self.patch("Secondary" if front else "Primary", face, u, 11.1, 3.0, 2.3, 0.09 * s * end, welded=True)
                    else:
                        # A second plate bolted on over a hole.
                        self.plate_on("Primary", face, span(a0 + 1.1, a1 - 1.1, 9.6, 12.5, 0.8), 0.28, 0.5, 0)
                for i, (a0, a1) in enumerate(upper):
                    self.plate_on("Primary", side(s, 22.05), span(a0, a1, 13.15, 16.2, 0.6), 0.6, 0.5, 1)
                    if i == 1:
                        self.patch("Primary", side(s, 22.65), -s * end * (a0 + a1) / 2, 14.7, 3.2, 1.5, -0.07 * end, welded=True)
                # Straps over the seams of the upper course.
                for a0, _ in upper[1:]:
                    z = end * (a0 - 0.1)
                    self.block("Primary", min(s * 22.3, s * 22.85), 12.7, z - 0.45, max(s * 22.3, s * 22.85), 16.3, z + 0.45, 0.2, 0.15)
                    with self.brass():
                        for y in (13.3, 15.7):
                            self.head(side(s, 22.83), -s * z, y, 0.0, 0.17)
                # The corner of the belt, which ties the side to the end wall.
                self.block("Primary", min(s * 21.2, s * 22.8), 8.25, end * 44.9 - 0.85, max(s * 21.2, s * 22.8), 16.3, end * 44.9 + 0.85, 0.55, 0.3)
                with self.brass():
                    for y in (9.3, 11.6, 13.9, 15.5):
                        self.head(side(s, 22.78), -s * end * 44.9, y, 0.0, 0.2)
                for a in (26.25, 42.2):
                    self.block("Hardware", s * 20.9 - 0.5, 10.4, end * a - 0.6, s * 21.8 + 0.1, 14.6, end * a + 0.6, 0.15, 0.15)
                # Tie-down hooks, proud of the plates.
                for a in (29.6, 43.0):
                    self.loop("Secondary", [R(s * 22.66, 14.6 + math.sin(t) * 0.62, end * a + math.cos(t) * 0.62) for t in [math.tau * i / 10 for i in range(10)]], 0.2, 6)
            self.window(s)
            # The brass pipe along the bottom edge of the belt, in clamps.
            self.pin("Accent", (s * 22.42, 8.35, -45), (s * 22.42, 8.35, 45), 0.42, 10)
            for z in (-43, -26.3, -15, 0, 15, 26.3, 43):
                self.block("Hardware", min(s * 21.6, s * 22.69), 7.9, z - 0.45, max(s * 21.6, s * 22.69), 9.15, z + 0.45, 0.1, 0.1)
                self.block("Hardware", min(s * 20.8, s * 21.9), 8.2, z - 0.3, max(s * 20.8, s * 21.9), 14.6, z + 0.3, 0.08, 0.1)
            # The empty name plate, 34 by 6, and its brass frame.
            face = side(s, 22.3, 12.5, 0)
            self.slab("Hardware", face, box(-17.15, -3.15, 17.15, 3.15), 0.6, 0.1)
            self.band("Accent", side(s, 22.0, 12.5, 0), box(-17.65, -3.65, 17.65, 3.65, 0.6), 0, 0.6, 0.05, 0.95)
            with self.brass():
                for u in [-17.35 + 34.7 * i / 12 for i in range(13)]:
                    for v in (-3.35, 3.35):
                        self.head(side(s, 22.0, 12.5, 0), u, v, 0.84, 0.16)
            for z in (-15.5, -5, 5, 15.5):
                self.block("Hardware", min(s * 21.0, s * 22.4), 13.6, z - 0.8, max(s * 21.0, s * 22.4), 15.0, z + 0.8, 0.15, 0.15)
                self.block("Hardware", min(s * 21.0, s * 22.4), 9.6, z - 0.5, max(s * 21.0, s * 22.4), 10.5, z + 0.5, 0.15, 0.15)
            # Warm marker lamps along the edge of the deck, each in a hooded housing.
            for z in (-40, -27, -15, 15, 27, 40):
                self.block("Hardware", min(s * 21.7, s * 22.55), 15.9, z - 2.1, max(s * 21.7, s * 22.55), 17.55, z + 2.1, 0.35, 0.2)
                self.block("Glow", min(s * 22.4, s * 22.85), 16.3, z - 1.55, max(s * 22.4, s * 22.85), 17.1, z + 1.55, 0.25, 0.15)
                for d in (-0.55, 0.55):
                    self.block("Hardware", min(s * 22.45, s * 22.98), 16.15, z + d - 0.1, max(s * 22.45, s * 22.98), 17.25, z + d + 0.1, 0.05, 0.05)

    def ends(self):
        """The end walls, the tow hitch with its two eyes, and the tail."""
        for way in (-1, 1):
            z = way * 43.4
            face = G((0, 0, z), (way, 0, 0), (0, 1, 0))
            self.slab("Hardware", face, box(-21.6, 8.77, 21.6, 16.0, 1.2), 1.0, 0.2)
            # The same two courses as on the sides carry the belt around.
            for i, (u0, u1) in enumerate(((-21.3, -13.0), (-12.8, -4.4), (-4.2, 4.2), (4.4, 12.8), (13.0, 21.3))):
                self.plate_on("Primary", face @ Matrix.Translation((0, 0, 0.7)), box(u0, 8.45, u1, 13.0, 1.0), 0.55, 0.55, 2)
                self.plate_on("Primary", face @ Matrix.Translation((0, 0, 0.95)), box(u0, 12.6, u1, 16.2, 0.6), 0.61, 0.55, 1)
                if i in (1, 3):
                    self.vent_in(face @ Matrix.Translation(((u0 + u1) / 2, 10.6, 1.25)), 4.6, 2.3)
            self.patch("Bone", face @ Matrix.Translation((0, 0, 1.25)), 17.0 * way, 11.0, 3.4, 2.2, 0.1, welded=True)
            for u in (-18, 18):
                self.block("Hardware", u - 2.4, 13.2, z + way * 1.3 - 0.7, u + 2.4, 15.2, z + way * 1.3 + 0.7, 0.4, 0.2)
                self.block("Glow", u - 1.8, 13.65, z + way * 2.05 - 0.2, u + 1.8, 14.75, z + way * 2.05 + 0.2, 0.15, 0.12)
                for d in (-0.6, 0.6):
                    self.block("Hardware", u + d - 0.1, 13.45, z + way * 2.3 - 0.25, u + d + 0.1, 14.95, z + way * 2.3 + 0.25, 0.04, 0.04)
        # Tow eyes, 14 apart, each in a red clevis on a gusseted drawbar. Their front reaches the end of the car.
        for x in (-7, 7):
            # The eye looks forward, so it reads as an eye from the mech that pulls.
            self.loop("Secondary", [R(x + math.cos(t) * 1.75, 12.5 + math.sin(t) * 1.75, -45.334) for t in [math.tau * i / 22 for i in range(22)]], 0.7, 10)
            self.block("Hardware", x - 1.5, 10.6, -43.5, x + 1.5, 14.4, -42.6, 0.4, 0.3)
            # The clevis: a plate over and under the eye, pinned through.
            for y in (-1, 1):
                plate = G((0, 12.5 + y * 1.95 - 0.3, 0), (1, 0, 0), (0, 0, -1))
                self.slab("Primary", plate, [(x - 1.0, 42.8), (x + 1.0, 42.8), (x + 0.75, 45.1), (x - 0.75, 45.1)], 0.6, 0.15, both=True)
            self.spin("Accent", (x, 9.9, -44.4), (x, 15.1, -44.4), [(0, 0.3), (0.06, 0.62), (0.16, 0.62), (0.18, 0.4), (0.82, 0.4), (0.84, 0.62), (0.94, 0.62), (1, 0.3)], 12)
        for x in (-1, 1):
            self.girder("Secondary", (x * 7, 10.2, -43.2), (x * 1.2, 8.6, -42.9), 1.0, 1.0)
        self.pin("Secondary", (-7, 12.5, -44.0), (7, 12.5, -44.0), 0.6, 12)
        self.block("Hardware", -2.2, 11.2, -44.9, 2.2, 13.8, -43.0, 0.5, 0.35)
        for x in (-1.3, 1.3):
            self.bolt(G((0, 12.5, -44.9), (-1, 0, 0), (0, 1, 0)), x, 0, 0, 0.4, "Accent")
        for x in (-11.5, -9.8, 9.8, 11.5):
            self.cable("Hardware", [(x, 13.8, -44.2), (x * 0.9, 9.8, -45.3), (x * 0.72, 9.4, -44.2), (x * 0.6, 10.4, -43.4)], 0.32, clamps=True)
        # Rear bumper on two buffers.
        self.pin("Secondary", (-20.5, 10.6, 44.9), (20.5, 10.6, 44.9), 0.75, 14)
        for x in (-14, 14):
            self.spin("Hardware", (x, 10.6, 44.0), (x, 10.6, 46.0), [(0, 1.2), (0.5, 1.2), (0.6, 1.9), (0.92, 1.9), (1, 1.6), (1, 1.05), (0.82, 0.9)], 20)
            face = G((x, 10.6, 45.52), (1, 0, 0), (0, 1, 0))
            with self.brass():
                for i in range(6):
                    self.head(face, math.cos(math.tau * i / 6) * 1.32, math.sin(math.tau * i / 6) * 1.32, 0.3, 0.18)
            self.bolt(face, 0, 0, -0.1, 0.4, "Secondary")
        for x in (-3, 3):
            self.cable("Hardware", [(x, 13, 44.6), (x * 1.3, 10.4, 45.6), (x * 1.6, 9, 44.2), (x * 2, 10, 43.6)], 0.35, clamps=True)

    # Deck

    def deck(self):
        """Steel plates around the recess of the dance floor, on a dark sub-deck."""

        def plates(x0, x1, z0, z1, nx, nz, bolts):
            for i in range(nx):
                for j in range(nz):
                    a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                    c, d = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
                    self.block("Deck", a + 0.07, 15.6, c + 0.07, b - 0.07, DECK, d - 0.07, 0.25, 0.1)
                    if bolts:
                        # Outside of where people dance, so bolt heads may stand on the plate.
                        for x in (a + 0.6, b - 0.6):
                            for z in (c + 0.6, d - 0.6):
                                if abs(x) > 18.3 or not -30.3 < z < 12.3:
                                    self.bolt(G((0, DECK, 0), (1, 0, 0), (0, 0, -1)), x, -z, 0, 0.17, "Deck")

        plates(-22, 22, -46, -28.2, 3, 3, True)
        plates(-22, -17.2, -28.2, 10.2, 1, 6, True)
        plates(17.2, 22, -28.2, 10.2, 1, 6, True)
        plates(-22, 22, 10.2, 46, 3, 6, True)
        for x0, x1, z0, z1 in ((-21.6, 21.6, -45.5, -27.9), (-21.6, -16.9, -28.0, 9.9), (16.9, 21.6, -28.0, 9.9), (-21.6, 21.6, 9.9, 45.5)):
            self.block("Hardware", x0, 15.1, z0, x1, 15.75, z1, 0.2, 0.1)
        # Outside of where people dance: hatches, welded repairs and a hazard stripe along the front.
        flat = G((0, DECK, 0), (1, 0, 0), (0, 0, -1))
        for x, z, w, h in ((-9, -38, 8, 7), (11, -40, 6, 5)):
            self.slab("Hardware", flat, box(x - w / 2, -z - h / 2, x + w / 2, -z + h / 2, 0.8), 0.2, 0.07)
            self.slab("Deck", flat, box(x - w / 2 + 0.6, -z - h / 2 + 0.6, x + w / 2 - 0.6, -z + h / 2 - 0.6, 0.5), 0.34, 0.08)
            for d in (-1, 1):
                self.block("Accent", x + d * (w / 2 - 1.2) - 0.25, DECK + 0.25, z - 1.2, x + d * (w / 2 - 1.2) + 0.25, DECK + 0.62, z + 1.2, 0.1, 0.1)
        for x, z, turn in ((2, -35.5, 0.2), (17, -33, -0.15), (-19.9, -20, 0.05), (19.8, -2, -0.08), (-15, -43, 0.3)):
            self.patch("Deck", flat, x, -z, 3.0, 2.2, turn, welded=True)
        for i in range(13):
            x = -18 + i * 3
            self.slab("Accent", flat, [(x - 0.9, 44.3), (x + 0.3, 44.3), (x + 1.2, 45.6), (x, 45.6)], 0.14, 0.05)
        self.treads(flat)
        # The recess: a floor at 15, walls with a brass curb that ends flush with the deck.
        self.block("Hardware", -16.6, 14.4, -27.6, 16.6, FLOOR, 9.6, 0.2, 0.15)
        for s in (-1, 1):
            self.block("Accent", min(s * 16.0, s * 17.2), 14.6, -27.0, max(s * 16.0, s * 17.2), DECK, 9.0, 0.1, 0.12)
        self.block("Accent", -17.2, 14.6, -28.2, 17.2, DECK, -27.0, 0.25, 0.12)
        self.block("Accent", -17.2, 14.6, 9.0, 17.2, DECK, 10.2, 0.25, 0.12)

    def treads(self, flat):
        """Raised bars in a basket weave, so the deck reads as tread plate. None where people dance or a hatch lies."""
        areas = ((-21, 21, -44.5, -30.5), (-21.2, -18.4, -29, -6.5), (18.4, 21.2, -29, -6.5), (-21.2, -18.4, 6.5, 18.5), (18.4, 21.2, 6.5, 18.5), (-16, 16, 12.6, 18), (-21.2, -18.6, 19, 43), (18.6, 21.2, 19, 43), (-17, 17, 42, 45))
        for x0, x1, z0, z1 in areas:
            nx, nz = int((x1 - x0) / 2.3) + 1, int((z1 - z0) / 2.3) + 1
            for i in range(nx):
                for j in range(nz):
                    x, z = x0 + (x1 - x0) * (i + 0.5) / nx, z0 + (z1 - z0) * (j + 0.5) / nz
                    if (-13.8 < x < -4.2 and -42.2 < z < -33.8) or (7.2 < x < 14.8 and -43.2 < z < -36.8):
                        continue
                    turn = Matrix.Translation((x, -z, 0)) @ Matrix.Rotation(math.pi / 4 * (1 if (i + j) % 2 else -1), 4, "Z")
                    self.slab("Deck", flat @ turn, [(-0.75, -0.17), (0.75, -0.17), (0.75, 0.17), (-0.75, 0.17)], 0.13, 0.06)

    # Stage

    def stage_block(self):
        """The raised stage: a plated wall around it, a steel floor at 19.9 and lamps under its front edge."""
        self.block("Hardware", -17.6, 16.4, 19.4, 17.6, 19.45, 40.6, 0.4, 0.2)
        for i in range(3):
            for j in range(3):
                x0, z0 = -17.1 + i * 11.4, 19.9 + j * 6.9
                self.block("Deck", x0 + 0.07, 19.3, z0 + 0.07, x0 + 11.4 - 0.07, STAGE, z0 + 6.9 - 0.07, 0.35, 0.12)
        for x0, z0, x1, z1 in ((-18, 19, 18, 19.9), (-18, 40.6, 18, 41), (-18, 19.9, -17.1, 40.6), (17.1, 19.9, 18, 40.6)):
            self.block("Accent", x0, 19.25, z0, x1, STAGE, z1, 0.15, 0.12)
        front = G((0, 0, 19.45), (-1, 0, 0), (0, 1, 0))
        for i in range(5):
            u0 = -17.7 + i * 7.1
            self.plate_on("Primary", front, box(u0, 16.5, u0 + 6.8, 19.25, 0.5), 0.4, 0.45, 1)
            if i % 2:
                self.vent(front @ Matrix.Translation((u0 + 3.4, 17.85, 0.4)), 4.2, 1.5, 4)
            else:
                self.slab("Hardware", front @ Matrix.Translation((0, 0, 0.3)), box(u0 + 1.0, 17.3, u0 + 5.8, 18.5, 0.5), 0.2, 0.06)
                self.slab("Glow", front @ Matrix.Translation((0, 0, 0.45)), box(u0 + 1.4, 17.6, u0 + 5.4, 18.2, 0.25), 0.15, 0.05)
        for s in (-1, 1):
            wall = side(s, 17.55)
            for i in range(3):
                z = 23 + i * 7
                u = -s * z
                self.plate_on("Primary", wall, box(u - 3.3, 16.5, u + 3.3, 19.25, 0.5), 0.45, 0.45, 1)
            self.patch("Secondary", side(s, 18.0), -s * 30, 17.8, 3.0, 1.6, 0.08, welded=True)
        back = G((0, 0, 40.55), (1, 0, 0), (0, 1, 0))
        for i in range(4):
            self.plate_on("Primary", back, box(-17.6 + i * 8.85, 16.5, -17.6 + i * 8.85 + 8.55, 19.25, 0.5), 0.45, 0.45, 1)

    def desk(self):
        """The DJ's desk: two shaped cheeks, a plated front with light bars, two decks and a mixer. Its top is at 24."""
        profile = [(20.2, 19.85), (23.6, 19.85), (23.3, 21.2), (24.0, 22.4), (24.0, 24.0), (21.2, 24.0), (20.0, 22.9), (20.9, 21.2)]
        for x in (-7.7, -0.4, 6.9):
            wide = 0.8
            self.slab("Hardware" if x != -0.4 else "Secondary", G((x, 0, 0), (0, 0, -1), (0, 1, 0)), [(-z, y if x != -0.4 else min(y, 23.0)) for z, y in profile], wide, 0.18, both=True)
        for s in (-1, 1):
            outer = G((s * 7.65, 0, 0), (0, 0, -s), (0, 1, 0))
            plate = [(-s * z, y) for z, y in ((20.9, 22.7), (21.6, 23.5), (23.5, 23.5), (23.5, 22.5), (22.6, 21.4), (21.6, 21.4))]
            self.slab("Primary", outer, plate, 0.22, 0.07)
            self.slab("DeskGlow", outer, box(min(-s * 21.7, -s * 23.0), 22.3, max(-s * 21.7, -s * 23.0), 22.65), 0.33, 0.05)
            for z, y in ((21.6, 23.05), (23.0, 23.05), (22.6, 21.8)):
                self.bolt(outer, -s * z, y, 0.2, 0.18, "Accent")
        back = G((0, 0, 23.3), (1, 0, 0), (0, 1, 0))
        for u in (-4.0, 4.0):
            self.vent(back @ Matrix.Translation((u, 21.6, 0)), 5.6, 1.7, 4)
            self.cable("Hardware", [(u - 2, 22.6, 23.5), (u - 0.5, 20.6, 24.3), (u + 1, 20.15, 23.9), (u + 3.6, 21.0, 23.5)], 0.18, clamps=True)
        self.block("Secondary", -7.4, 20.45, 23.1, 7.4, 20.75, 24.0, 0.15, 0.08)
        front = G((0, 0, 21.15), (-1, 0, 0), (0, 1, 0))
        self.slab("Primary", front, box(-7.4, 20.3, 7.4, 22.9, 0.5), 0.55, 0.15)
        for u in (-4.0, 4.0):
            self.slab("DeskGlow", front @ Matrix.Translation((0, 0, 0.45)), box(u - 2.7, 21.95, u + 2.7, 22.4, 0.2), 0.3, 0.08)
            self.vent(front @ Matrix.Translation((u, 21.1, 0.55)), 4.6, 1.3, 3)
        with self.brass():
            for i in range(10):
                self.head(front, -6.9 + i * 1.533, 22.65, 0.55, 0.16)
        self.block("Hardware", -7.5, 22.75, 20.9, 7.5, 23.35, 23.95, 0.3, 0.15)
        # The light bar along the front of the top.
        self.block("Hardware", -7.4, 22.9, 20.35, 7.4, 23.65, 21.3, 0.2, 0.15)
        self.block("DeskGlow", -7.0, 23.45, 20.45, 7.0, 23.95, 21.05, 0.2, 0.15)
        for x in (-5.0, 5.0):
            self.spin("Secondary", (x, 23.25, 22.6), (x, 23.75, 22.6), [(0, 1.35), (0.7, 1.35), (1, 1.2)], 28)
            self.spin("Hardware", (x, 23.6, 22.6), (x, 23.86, 22.6), [(0, 1.05), (1, 1.0)], 28)
            self.loop("DeskGlow", [R(x + math.cos(t) * 1.18, 23.77, 22.6 + math.sin(t) * 1.18) for t in [math.tau * i / 28 for i in range(28)]], 0.07, 6)
            self.spin("Accent", (x, 23.8, 22.6), (x, 24.0, 22.6), [(0, 0.3), (0.6, 0.3), (1, 0.18)], 14)
            self.cable("Secondary", [(x + 1.5, 23.45, 23.4), (x + 1.2, 23.84, 22.9), (x + 0.4, 23.86, 22.4)], 0.09, 6)
        self.block("Secondary", -2.6, 23.2, 21.5, 2.6, 23.6, 23.8, 0.3, 0.12)
        for i in range(5):
            x = -2.0 + i
            self.block("Hardware", x - 0.08, 23.5, 22.6, x + 0.08, 23.66, 23.6, 0.02, 0.02)
            z = (22.8, 23.3, 23.0, 23.45, 22.9)[i]
            self.block("Accent", x - 0.28, 23.55, z - 0.16, x + 0.28, 23.9, z + 0.16, 0.08, 0.08)
            self.spin("Hardware", (x, 23.5, 21.95), (x, 23.95, 21.95), [(0, 0.34), (0.2, 0.34), (0.3, 0.25), (0.9, 0.22), (1, 0.12)], 12)
        for s in (-1, 1):
            self.cable("Hardware", [(s * 7.6, 20.6, 23.4), (s * 8.8, 20.15, 24.6), (s * 10, 20.2, 28), (s * 11, 20.6, 33.5)], 0.25, clamps=True)

    # Speakers

    def cone(self, face, u, v, r):
        """A speaker in its recess: a rolled surround, a deep cone, a dust cap and a ring of screws."""
        at = face @ Matrix.Translation((u, v, -0.1))
        a, b = at @ Vector((0, 0, 0)), at @ Vector((0, 0, 1.0))
        self.turned("Secondary", a, b, [(0, r * 1.12), (0.55, r * 1.12), (0.72, r), (0.95, r * 0.93), (0.72, r * 0.84), (0, r * 0.84), (0, r * 1.12)], 28)
        self.turned("Hardware", a, b, [(0, r * 0.86), (0.66, r * 0.86), (0.6, r * 0.74), (0.2, r * 0.4), (0.3, r * 0.34)], 28)
        self.turned("Secondary", a, b, [(0.1, r * 0.36), (0.45, r * 0.33), (0.72, r * 0.22), (0.84, r * 0.02)], 20)
        for i in range(8 if r > 1.2 else 4):
            t = math.tau * (i + 0.5) / (8 if r > 1.2 else 4)
            self.bolt(at, math.cos(t) * r * 1.02, math.sin(t) * r * 1.02, 0.66, 0.11 if r > 1.2 else 0.09)

    def tower(self, s):
        """Three cabinets on a skid, toed in toward the dance floor."""
        turn = 0.14 * s
        n = (-math.sin(turn), 0, -math.cos(turn))
        u = _cross((0, 1, 0), n)
        middle = (s * 14, 0, 34)
        flat = G(middle, u, (0, 1, 0))
        self.slab("Hardware", G((middle[0], 19.85, middle[2]), u, _cross((0, 1, 0), u)), box(-4.0, -3.3, 4.0, 3.3, 0.8), 0.7, 0.2)
        for k in range(3):
            y = 20.5 + k * 6.55 + 3.15
            channel = "Primary" if k == 1 else "Hardware"
            back = flat @ Matrix.Translation((0, y, -3.1))
            self.slab(channel, back, box(-3.8, -3.15, 3.8, 3.15, 0.55), 5.3, 0.35, both=True)
            face = flat @ Matrix.Translation((0, y, 2.15))
            self.band("Secondary" if k != 1 else "Accent", face, box(-3.65, -3.0, 3.65, 3.0, 0.7), 0, 0.5, 0, 0.95)
            self.cone(face, -0.9, -0.35, 2.12)
            self.cone(face, 2.15, 1.45, 0.82)
            self.vent(face @ Matrix.Translation((2.2, -1.2, 0)), 1.7, 2.0, 4, "Secondary")
            with self.brass():
                for a in (-3.38, 3.38):
                    for b in (-2.73, 2.73):
                        self.bolt(face, a, b, 0.95, 0.22)
            # The amplifier plate on the back: cooling fins, two sockets and a louvre.
            rear = G(tuple(_game(flat @ Vector((0, y, -3.1)))), tuple(-c for c in u), (0, 1, 0))
            self.slab("Secondary", rear, box(-2.9, -2.3, 2.9, 2.3, 0.6), 0.2, 0.07)
            self.fins("Hardware", rear @ Matrix.Translation((-1.0, 0.2, 0.18)), 3.0, 0.45, 3.2, 7)
            self.vent(rear @ Matrix.Translation((1.75, 0.75, 0.2)), 1.6, 1.9, 4)
            for v in (-0.6, -1.6):
                self.bolt(rear, 1.75, v, 0.2, 0.36, "Accent")
            with self.brass():
                for a in (-2.55, 2.55):
                    for b in (-1.95, 1.95):
                        self.head(rear, a, b, 0.2)
            # Stepped cheeks with a handle sunk into a frame, and armor over the outer corners.
            for a in (-1, 1):
                flank = flat @ Matrix.Translation((a * 3.75, y, -0.5)) @ Matrix.Rotation(a * math.pi / 2, 4, "Y")
                self.slab("Primary" if k != 1 else "Secondary", flank, box(-2.3, -2.75, 2.3, 2.75, 0.9), 0.24, 0.09)
                grip = flank @ Matrix.Translation((0, 0.35, 0.18))
                self.band("Deck", grip, box(-1.55, -0.85, 1.55, 0.85, 0.4), 0, 0.35, 0, 0.45)
                self.slab("Hardware", grip, box(-1.3, -0.6, 1.3, 0.6, 0.3), 0.14, 0.04)
                self.pin("Deck", _game(grip @ Vector((-1.4, 0, 0.27))), _game(grip @ Vector((1.4, 0, 0.27))), 0.14, 8)
                self.vent(flank @ Matrix.Translation((0, -1.6, 0.2)), 2.9, 1.2, 3, "Secondary")
                for c in (-1, 1):
                    for d in (-1, 1):
                        corner = [(c * 2.75, d * 3.2), (c * 1.35, d * 3.2), (c * 1.35, d * 2.55), (c * 2.1, d * 1.8), (c * 2.75, d * 1.8)]
                        self.slab("Deck", flank @ Matrix.Translation((0, 0, -0.03)), corner, 0.48, 0.1)
                        with self.brass():
                            self.head(flank, c * 2.25, d * 2.65, 0.45, 0.2)
            # The latches that clamp one cabinet on the next.
            if k < 2:
                for a in (-2.4, 2.4):
                    self.slab("Secondary", flat @ Matrix.Translation((a, y + 3.28, 1.7)), box(-0.45, -0.7, 0.45, 0.7, 0.2), 0.75, 0.15)
            self.slab("Hardware", G((middle[0], y + 3.05, middle[2]), u, _cross((0, 1, 0), u)), box(-3.2, -2.4, 3.2, 2.4, 0.5), 0.35, 0.08)
        # The carry frame behind the stack: two posts tied to every cabinet, and a bar to lift it by at the top.
        for a in (-3.1, 3.1):
            self.pin("Deck", _game(flat @ Vector((a, 20.1, -3.75))), _game(flat @ Vector((a, 39.9, -3.75))), 0.25, 8)
        for y in (20.9, 26.75, 33.3, 39.55):
            self.pin("Deck", _game(flat @ Vector((-3.35, y, -3.75))), _game(flat @ Vector((3.35, y, -3.75))), 0.2, 8)
            for a in (-3.1, 3.1):
                self.slab("Deck", flat @ Matrix.Translation((a, y, -3.85)), box(-0.36, -0.33, 0.36, 0.33, 0.1), 0.9, 0.08)
        self.cable("Hardware", [tuple(_game(flat @ Vector(q))) for q in ((1.5, 36, -3.0), (2.2, 33, -3.8), (1.0, 29, -3.6), (1.8, 26, -3.0))], 0.28, 8, True)
        self.cable("Hardware", [tuple(_game(flat @ Vector(q))) for q in ((-1.5, 29, -3.0), (-2.2, 25, -3.9), (-1.0, 21, -3.5), (-2, 20.2, -4.2))], 0.28, 8, True)

    # Lattice

    def truss(self, a, b, w=1.6, step=2.6):
        """A square lattice beam: four tubes and a zigzag on each face, with a plate at both ends."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.orthogonal().normalized() if abs(d.y) < 0.9 else Vector((1, 0, 0))
        if abs(d.y) < 0.9:
            u = Vector((0, 1, 0))
        v = d.cross(u).normalized()
        corners = [u * w / 2 + v * w / 2, -u * w / 2 + v * w / 2, -u * w / 2 - v * w / 2, u * w / 2 - v * w / 2]
        long = (b - a).length
        for c in corners:
            self.spin("Secondary", a + c, b + c, [(0, 0.24), (1, 0.24)], 8)
        n = max(int(long / step), 1)
        for f in range(4):
            p, q = corners[f], corners[(f + 1) % 4]
            for i in range(n):
                first, second = (p, q) if (i + f) % 2 else (q, p)
                self.spin("Secondary", a + d * (long * i / n) + first, a + d * (long * (i + 1) / n) + second, [(0, 0.13), (1, 0.13)], 6)
        # Couplers where two lengths of truss are pinned together.
        for i in range(1, int(long // 12) + 1):
            at = a + d * (long * i / (int(long // 12) + 1))
            for c in corners:
                self.spin("Hardware", at + c - d * 0.45, at + c + d * 0.45, [(0, 0.25), (0.15, 0.38), (0.85, 0.38), (1, 0.25)], 8)

    def lattice(self):
        h = TOP - 1.25
        for x in (-20, 20):
            for z in (-38, 40):
                self.truss((x, DECK, z), (x, h - 0.9, z))
                self.block("Hardware", x - 1.45, DECK - 0.1, z - 1.45, x + 1.45, DECK + 0.6, z + 1.45, 0.4, 0.2)
                for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                    self.bolt(G((0, DECK + 0.6, 0), (1, 0, 0), (0, 0, -1)), x + i * 1.05, -(z + j * 1.05), 0, 0.2)
                # Gussets brace the foot along the car, clear of the dancers.
                for way in (-1, 1):
                    self.slab("Accent", G((x - 0.15, DECK + 0.5, z), (0, 0, -way), (0, 1, 0)), [(0.7, 0), (3.2, 0), (0.7, 3.6)], 0.3, 0.08, both=True)
                self.block("Hardware", x - 1.2, TOP - 2.4, z - 1.2, x + 1.2, TOP, z + 1.2, 0.45, 0.3)
                for way in (-1, 1):
                    for y in (TOP - 1.7, TOP - 0.7):
                        self.bolt(side(way, way * x + 1.2 if way * x > 0 else 1.2 + way * x, y, z), 0, 0, 0, 0.24)
        for x in (-20, 20):
            self.truss((x, h, -37), (x, h, 39))
        for z, ends in ((-38, 19), (40, 19), (6, 19.4)):
            self.truss((-ends, h, z), (ends, h, z))
        for x in (-20, 20):
            self.block("Hardware", x - 1.15, h - 1.15, 4.8, x + 1.15, h + 1.25, 7.2, 0.3, 0.25)

    def lamp_at(self, x, z):
        """A stage lamp: a ribbed can in a yoke, with barn doors, hung under the lattice."""
        low = TOP - 1.25 - 0.8
        at = Vector((x, 46.3, z))
        d = (Vector(AIM) - at).normalized()
        a, b = at - d * 2.0, at + d * 1.9
        self.spin("Hardware", a, b, [(0, 0.6), (0.04, 1.2), (0.14, 1.5), (0.2, 1.3), (0.26, 1.65), (0.34, 1.3), (0.4, 1.65), (0.48, 1.4), (0.55, 1.6), (0.82, 1.85), (0.86, 2.2), (1, 2.2), (1, 1.8), (0.9, 1.7)], 24)
        rim = (b - a).orthogonal().normalized()
        other = d.cross(rim)
        self.loop("Accent", [R(*(a + d * 3.6 + (rim * math.cos(t) + other * math.sin(t)) * 2.22)) for t in [math.tau * i / 24 for i in range(24)]], 0.17, 6)
        self.spin("Glow", a + d * 3.3, a + d * 3.83, [(0, 1.73), (0.6, 1.55), (1, 0.6)], 24)
        side_way = d.cross(Vector((0, 1, 0))).normalized()
        up = side_way.cross(d).normalized()
        for way, across in ((up, side_way), (-up, side_way), (side_way, up), (-side_way, up)):
            pts = [R(*(b + way * 1.95 - d * 0.1)), R(*(b + way * 2.9 + d * 1.3))]
            self.bent("Secondary", pts, [2.9, 1.9], 0.16, R(*across))
        flat = Vector((side_way.x, 0, side_way.z)).normalized()
        for way in (-1, 1):
            self.pin("Secondary", at + flat * way * 1.1, at + flat * way * 2.35, 0.35, 8)
            arm = [at + flat * way * 2.2, at + flat * way * 2.2 + Vector((0, 2.1, 0)), at + Vector((0, 2.75, 0))]
            self.bent("Secondary", [R(*q) for q in arm], [0.8] * 3, 0.28, R(-flat.z, 0, flat.x))
        self.pin("Hardware", (x, 48.7, z), (x, low + 0.1, z), 0.35, 8)
        if abs(z - 6) < 1:
            self.block("Hardware", x - 0.9, low - 0.35, 4.9, x + 0.9, low + 0.15, 7.1, 0.2, 0.12)
        else:
            s = 1 if x > 0 else -1
            self.girder("Hardware", (s * 20.6, low - 0.15, z), (x - s * 0.6, low - 0.15, z), 1.0, 0.8)
        self.cable("Hardware", [tuple(a + d * 0.2), tuple(at + Vector((0, 2.9, 0)) - d * 2.2), (x, low, z + 0.5)], 0.13, 6)

    def wire(self, channel, points, r, sides=5):
        """A thin wire with one ring at each point. The curved hoses of the kit would cost six times the triangles."""
        pts = [R(*q) for q in points]
        rings = []
        for i, q in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0, 0, 1))).normalized()
            v = d.cross(u)
            rings.append([tuple(q + (u * math.cos(t) + v * math.sin(t)) * r) for t in [math.tau * k / sides for k in range(sides)]])
        self.loft(channel, Matrix.Identity(4), rings)

    def bulbs(self, a, b, sag, n):
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t))
        self.wire("Hardware", pts, 0.13)
        for i, q in enumerate(pts[1:-1]):
            x, y, z = q
            self.spin("Hardware", (x, y + 0.08, z), (x, y - 0.45, z), [(0, 0.14), (0.3, 0.26), (1, 0.28)], 8)
            self.spin("DeskGlow" if i % 3 == 1 else "Glow", (x, y - 0.4, z), (x, y - 1.3, z), [(0, 0.22), (0.3, 0.48), (0.65, 0.46), (1, 0.1)], 10)

    def rails(self):
        """Low railings on both sides, open in the middle for boarding."""
        for s in (-1, 1):
            x = s * 21.55
            for z0, z1 in ((-45.2, -6.0), (6.0, 45.2)):
                inner = z0 if abs(z0) < abs(z1) else z1
                outer = z1 if inner == z0 else z0
                way = 1 if outer > inner else -1
                # The top pipe bends down to the deck at the opening.
                self.cable("Accent", [(x, DECK - 0.1, inner), (x, 19.3, inner), (x, 20.2, inner + way * 1.0), (x, 20.2, inner + way * 3), (x, 20.2, (inner + outer) / 2), (x, 20.2, outer - way * 1.0), (x, 19.3, outer), (x, DECK - 0.1, outer)], 0.3, 8)
                self.pin("Secondary", (x, 18.3, z0), (x, 18.3, z1), 0.2, 8)
                for i in range(5):
                    z = z0 + (z1 - z0) * i / 4
                    z += 0 if 0 < i < 4 else (0.02 if i == 0 else -0.02)
                    if 0 < i < 4:
                        self.spin("Secondary", (x, DECK - 0.05, z), (x, 20.15, z), [(0, 0.55), (0.1, 0.55), (0.12, 0.27), (0.9, 0.25), (0.93, 0.42), (1, 0.42)], 10)
                    else:
                        self.spin("Secondary", (x, DECK - 0.05, z), (x, DECK + 0.5, z), [(0, 0.55), (0.6, 0.55), (1, 0.38)], 10)
            # A checker plate to step over at the opening.
            self.block("Accent", min(s * 20.4, s * 22.6), 15.9, -5.4, max(s * 20.4, s * 22.6), 16.75, 5.4, 0.3, 0.2)
            for i in range(9):
                self.block("Hardware", min(s * 20.8, s * 22.3), 16.65, -4.6 + i * 1.15 - 0.2, max(s * 20.8, s * 22.3), 16.9, -4.6 + i * 1.15 + 0.2, 0.1, 0.08)

    def build(self):
        for z in WHEELS_Z:
            for s in (-1, 1):
                self.wheel(s, z)
        self.chassis()
        self.skirts()
        self.ends()
        self.deck()
        self.stage_block()
        self.desk()
        for s in (-1, 1):
            self.tower(s)
        self.lattice()
        for x, z in LAMPS:
            self.lamp_at(x, z)
        self.bulbs((-19.2, 49.0, -37.2), (19.2, 49.0, -37.2), 4.5, 18)
        self.bulbs((-19.2, 49.0, 39.2), (19.2, 49.0, 39.2), 4.0, 18)
        self.bulbs((-19.2, 49.66, -24), (19.2, 49.66, -13), 5.0, 17)
        self.bulbs((-19.2, 49.66, 16), (19.2, 49.66, 28), 5.0, 17)
        self.rails()

    # Finishing

    def trim_hidden(self):
        """Removes the small faces that no line of sight reaches. The same directions every time, so the file never changes."""
        verts, faces = [], []
        for bm in self.mesh.values():
            bm.verts.index_update()
            start = len(verts)
            verts += [v.co.copy() for v in bm.verts]
            faces += [[start + v.index for v in f.verts] for f in bm.faces]
        tree = BVHTree.FromPolygons(verts, faces)
        golden = math.pi * (3 - math.sqrt(5))
        ways = []
        for i in range(160):
            z = 1 - (i + 0.5) / 80
            ways.append(Vector((math.cos(golden * i) * math.sqrt(1 - z * z), math.sin(golden * i) * math.sqrt(1 - z * z), z)))
        removed = 0
        for bm in self.mesh.values():
            gone = []
            for f in bm.faces:
                n, mid = f.normal, f.calc_center_median()
                corners = [v.co for v in f.verts]
                if f.calc_area() <= 4.0:
                    spots = [mid] + [mid.lerp(v, 0.9) for v in corners]
                else:
                    # A big face often shows only along a strip, so it is looked at from a grid of spots.
                    spots = [mid]
                    for a, b in zip(corners, corners[1:] + corners[:1]):
                        many = max(int((b - a).length / 0.8), 2)
                        spots += [mid.lerp(a.lerp(b, i / many), t) for i in range(many) for t in (0.35, 0.65, 0.85, 0.97)]
                open_to = [d for d in ways if d.dot(n) > 0.05]
                if not any(tree.ray_cast(spot + n * 0.004, d)[0] is None for spot in spots for d in open_to):
                    gone.append(f)
            removed += sum(len(f.verts) - 2 for f in gone)
            bmesh.ops.delete(bm, geom=gone, context="FACES")
        return removed

    def floating(self):
        """Pieces that touch nothing on the way to the biggest one, as (channel, center in the car's axes)."""
        pieces = [(c, *piece) for c, bm in self.mesh.items() for piece in _islands(bm)]
        boxes = np.array([[min(v[i] for v in vs) for i in range(3)] + [max(v[i] for v in vs) for i in range(3)] for _, vs, _ in pieces])
        group = list(range(len(pieces)))

        def root(i):
            while group[i] != i:
                group[i] = group[group[i]]
                i = group[i]
            return i

        order = np.argsort(boxes[:, 0])
        for k, i in enumerate(order):
            for j in order[k + 1 :]:
                if boxes[j, 0] > boxes[i, 3] + 0.03:
                    break
                if np.any(boxes[i, 1:3] > boxes[j, 4:6] + 0.03) or np.any(boxes[j, 1:3] > boxes[i, 4:6] + 0.03):
                    continue
                if root(i) != root(j) and _touch(pieces[i], pieces[j]):
                    group[root(i)] = root(j)
        weight = {}
        for i, (_, vs, _) in enumerate(pieces):
            weight[root(i)] = weight.get(root(i), 0) + len(vs)
        main = max(weight, key=weight.get)
        return len(pieces), [(c, tuple(round(x, 1) for x in _game(sum(vs, Vector()) / len(vs)))) for i, (c, vs, _) in enumerate(pieces) if root(i) != main]


def _cross(a, b):
    return tuple(Vector(a).cross(Vector(b)))


def _game(v):
    """From Blender's axes back to the car's."""
    return Vector((v.x, v.z, -v.y))


def meshes(car):
    """The kit's channels as the named meshes of the car, each split below Roblox's limit from front to back."""
    made, removed = car.finish()
    groups = {}
    for o in made:
        groups.setdefault(NAMES[o.name], []).append(o)
    out = []
    for name in COLORS:
        bm = bmesh.new()
        for o in groups[name]:
            bm.from_mesh(o.data)
        for o in groups[name]:
            bpy.data.objects.remove(o)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        # Whole pieces stay together, ordered along the car, so each mesh is one stretch of it.
        seen, islands = set(), []
        bm.faces.ensure_lookup_table()
        bm.faces.index_update()
        for start in bm.faces:
            if start in seen:
                continue
            seen.add(start)
            piece = [start]
            for f in piece:
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen:
                            seen.add(g)
                            piece.append(g)
            islands.append(piece)
        islands.sort(key=lambda piece: sum(f.calc_center_median().y for f in piece) / len(piece))
        parts, count = [[]], 0
        for piece in islands:
            if count + len(piece) > MOST and count:
                parts.append([])
                count = 0
            parts[-1] += [f.index for f in piece]
            count += len(piece)
        for k, keep in enumerate(parts):
            label = name if k == 0 else f"{name}{k + 1}"
            copy = bm.copy()
            copy.faces.ensure_lookup_table()
            keep = set(keep)
            bmesh.ops.delete(copy, geom=[f for i, f in enumerate(copy.faces) if i not in keep], context="FACES")
            mesh = bpy.data.meshes.new(label)
            copy.to_mesh(mesh)
            copy.free()
            o = bpy.data.objects.new(label, mesh)
            bpy.context.scene.collection.objects.link(o)
            out.append(o)
        bm.free()
    look = {o.name: COLORS[o.name.rstrip("0123456789")] for o in out}
    paint(out, look)
    for o in out:
        if look[o.name][1] == "Neon":
            # The kit's strength washes amber out to pale yellow in these pictures.
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.1
    return out, removed


# Checks


def triangles_of(objects):
    tris, owner = [], []
    for o in objects:
        o.data.calc_loop_triangles()
        co = [_game(v.co) for v in o.data.vertices]
        for t in o.data.loop_triangles:
            tris.append([co[i] for i in t.vertices])
            owner.append(o.name)
    return np.array(tris), owner


def check(objects):
    tris, owner = triangles_of(objects)
    points = tris.reshape(-1, 3)
    tree = BVHTree.FromPolygons([Vector(p) for p in points], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))])
    low, high = points.min(0), points.max(0)
    print("SIZE x %.3f %.3f  y %.3f %.3f  z %.3f %.3f" % (low[0], high[0], low[1], high[1], low[2], high[2]))

    def down(x, z, y=60):
        hit = tree.ray_cast(Vector((x, y, z)), Vector((0, -1, 0)))
        return None if hit[0] is None else round(hit[0].y, 3)

    print("SIZE deck top at", {p: down(*p, 30) for p in ((8, -36), (-8, -36), (19.5, -12), (-19.5, -24), (8, 14.5), (20, 15))})
    print("SIZE recess floor at", {p: down(*p, 30) for p in ((0, -9), (-15.5, -26.5), (15.5, 8.5), (8, -20))})
    print("SIZE stage top at", {p: down(*p, 30) for p in ((0, 36), (-7, 28), (7, 22.8 + 4), (0, 25.5))})

    def inside(x0, x1, y0, y1, z0, z1):
        hit = (points[:, 0] > x0) & (points[:, 0] < x1) & (points[:, 1] > y0) & (points[:, 1] < y1) & (points[:, 2] > z0) & (points[:, 2] < z1)
        cube = bmesh.new()
        bmesh.ops.create_cube(cube, size=1)
        for v in cube.verts:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        cube.verts.index_update()
        pairs = BVHTree.FromPolygons([v.co.copy() for v in cube.verts], [[v.index for v in f.verts] for f in cube.faces]).overlap(tree)
        names = sorted({owner[j] for _, j in pairs} | {owner[i // 3] for i in np.nonzero(hit)[0]})
        where = [tuple(np.round(tris[j].mean(0), 1).tolist()) for _, j in pairs[:4]]
        return f"{len(pairs)} crossing, {int(hit.sum())} points inside {names} {where}" if pairs or hit.any() else "empty"

    print("CLEAR recess above 15:", inside(-15.99, 15.99, 15.01, 40, -26.99, 8.99))
    print("CLEAR dancers above deck:", inside(-17.99, 17.99, 16.51, 40, -29.99, 11.99))
    print("CLEAR DJ:", inside(-3.99, 3.99, 19.91, 32, 25.01, 30.99))

    def span(select):
        q = points[select]
        return "none" if not len(q) else "x %.2f %.2f y %.2f %.2f z %.2f %.2f" % tuple(np.ravel(np.column_stack((q.min(0), q.max(0)))))

    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    for s in (-1, 1):
        for zc in WHEELS_Z:
            tyre = (np.hypot(y - WHEEL_Y, z - zc) <= 6.55) & (x * s > 16.3) & (x * s < 20.9) & (y < WHEEL_Y)
            print("WHEEL", s, zc, "lowest %.3f, radius %.3f" % (y[tyre].min(), np.hypot(y[tyre] - WHEEL_Y, z[tyre] - zc).max()))
    print("SIZE desk:", span((np.abs(x) <= 8.01) & (z >= 19.99) & (z <= 24.01) & (y > 20.05) & (y < 30)))
    for s in (-1, 1):
        print("SIZE tower", s, "top %.2f, %.2f above the deck" % (y[(x * s > 9) & (x * s < 18.6) & (z > 29) & (z < 39) & (y < 44)].max(), y[(x * s > 9) & (x * s < 18.6) & (z > 29) & (z < 39) & (y < 44)].max() - DECK))
    print("SIZE truss top %.3f" % y.max())
    print("SIZE rail top %.3f" % y[(np.abs(x) > 21.2) & (np.abs(x) < 21.9) & (np.abs(z) > 8) & (np.abs(z) < 34)].max())
    for s in (-1, 1):
        faces = set()
        for u in (-16.9, -12, -6, 0, 6, 12, 16.9):
            for v in (9.55, 12.5, 15.45):
                hit = tree.ray_cast(Vector((s * 30, v, u)), Vector((-s, 0, 0)))
                faces.add(round(hit[0].x, 3))
        print("SIZE name plate", s, "face at x", faces)
    eyes = (z < -44.6) & (np.abs(y - 12.5) < 2.5) & (np.abs(np.abs(x) - 7) < 2.5)
    print("SIZE tow eyes: front %.3f, left %s, right %s" % (z[eyes].min(), span(eyes & (x < 0)), span(eyes & (x > 0))))
    far = np.nonzero(np.abs(x) > 23.001)[0]
    print("BEYOND 23:", [(owner[i // 3], tuple(np.round(points[i], 2).tolist())) for i in far[:8]])
    print("FLICKER", flicker(tris, owner, tree))


def flicker(tris, owner, tree):
    """Pairs of triangles that lie in one plane, face the same way and share a patch that can be seen: those flicker in the game.
    Pairs of one color look the same whichever wins, so they are only counted."""
    e1, e2 = tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    n = np.cross(e1, e2)
    size = np.linalg.norm(n, axis=1)
    n = n / np.maximum(size, 1e-9)[:, None]
    d = (n * tris[:, 0]).sum(1)
    groups = {}
    for i in np.nonzero(size > 0.04)[0]:
        key = tuple(np.round(n[i], 2))
        groups.setdefault(key, []).append(i)
    found, same = [], 0
    golden = math.pi * (3 - math.sqrt(5))
    ways = [(math.cos(golden * i) * math.sqrt(1 - (1 - (i + 0.5) / 80) ** 2), math.sin(golden * i) * math.sqrt(1 - (1 - (i + 0.5) / 80) ** 2), 1 - (i + 0.5) / 80) for i in range(160)]
    ways = [Vector(w) for w in ways]
    for members in groups.values():
        members.sort(key=lambda i: d[i])
        start = 0
        for end in range(1, len(members) + 1):
            if end < len(members) and d[members[end]] - d[members[end - 1]] < 0.008:
                continue
            run = members[start:end]
            start = end
            if len(run) < 2:
                continue
            normal = n[run[0]]
            u = np.cross(normal, (0.3, 0.5, 0.81))
            u /= np.linalg.norm(u)
            v = np.cross(normal, u)
            flat = {i: np.column_stack((tris[i] @ u, tris[i] @ v)) for i in run}
            run.sort(key=lambda i: flat[i][:, 0].min())
            for k, i in enumerate(run):
                right = flat[i][:, 0].max()
                for j in run[k + 1 :]:
                    if flat[j][:, 0].min() > right - 0.02:
                        break
                    if abs(d[i] - d[j]) < 0.008 and n[i] @ n[j] > 0.9999:
                        shared = _shared(flat[i], flat[j])
                        if shared is None:
                            continue
                        at = Vector(u * shared[0] + v * shared[1] + normal * d[i])
                        out = Vector(normal)
                        if not any(tree.ray_cast(at + out * 0.01, w)[0] is None for w in ways if w.dot(out) > 0.05):
                            continue
                        if owner[i].rstrip("0123456789") == owner[j].rstrip("0123456789"):
                            same += 1
                        else:
                            found.append((owner[i], owner[j], tuple(int(round(c)) for c in tris[i].mean(0))))
                            if os.environ.get("DEBUG") and len(found) % 20 == 0:
                                print("PAIR", owner[i], tris[i].round(3).tolist(), owner[j], tris[j].round(3).tolist(), normal.round(3).tolist())
    spots = Counter(found)
    return f"{len(found)} visible pairs of two colors {spots.most_common(30)}, {same} of one color"


def _shared(a, b):
    """The middle of the patch that two triangles in a plane share, if it is more than a sliver."""
    turn = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    shape = [tuple(p) for p in a]
    clip = [tuple(p) for p in b]
    if turn(*clip) < 0:
        clip = clip[::-1]
    for k in range(3):
        p, q = clip[k], clip[(k + 1) % 3]
        kept = []
        for m, x in enumerate(shape):
            y = shape[(m + 1) % len(shape)]
            sx, sy = turn(p, q, x), turn(p, q, y)
            if sx >= 0:
                kept.append(x)
            if sx * sy < 0:
                t = sx / (sx - sy)
                kept.append((x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t))
        shape = kept
        if len(shape) < 3:
            return None
    area = sum(shape[0][0] * 0 + turn(shape[0], shape[i], shape[i + 1]) for i in range(1, len(shape) - 1)) / 2
    if abs(area) < 0.02:
        return None
    return sum(p[0] for p in shape) / len(shape), sum(p[1] for p in shape) / len(shape)


# Pictures


def plain(name, color, emit=0.0, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = srgb(color)
    node.inputs["Roughness"].default_value = rough
    node.inputs["Emission Color"].default_value = srgb(color)
    node.inputs["Emission Strength"].default_value = emit
    return m


def figure(x, y, z):
    """A person 5 studs high, only for the pictures."""
    who = Piece("Figure", (3, 5, 2), 1)
    for s in (-1, 1):
        who.plate("Primary", (s * 0.45, 0.95, 0), (0.75, 1.9, 0.8), 0.2)
        who.plate("Primary", (s * 1.25, 2.85, 0), (0.55, 1.9, 0.6), 0.2)
    who.plate("Primary", (0, 2.85, 0), (1.8, 1.95, 0.95), 0.25)
    who.plate("Secondary", (0, 4.4, 0), (1.2, 1.2, 1.2), 0.35)
    made, _ = who.finish()
    for o in made:
        o.data.materials.append(plain(o.name, "#d8691e" if o.name == "Primary" else "#e0b48f"))
        o.location = R(x, y, z)
    return made


def render(out, objects):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 20, True
    scene.cycles.max_bounces = 4
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    back = world.node_tree.nodes["Background"]
    back.inputs[0].default_value = (0.22, 0.27, 0.33, 1)
    back.inputs[1].default_value = 1.0
    scene.world = world
    for way, strength, color in (((-0.5, 0.6, 0.75), 2.6, (1, 0.9, 0.76)), ((0.8, -0.3, 0.45), 1.3, (0.75, 0.85, 1)), ((0.1, -0.8, 0.6), 0.9, (1, 1, 1))):
        data = bpy.data.lights.new("sun", "SUN")
        data.energy, data.angle, data.color = strength, 0.15, color
        o = bpy.data.objects.new("sun", data)
        o.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(o)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=900)
    mesh = bpy.data.meshes.new("floor")
    bm.to_mesh(mesh)
    floor = bpy.data.objects.new("floor", mesh)
    floor.location.z = -0.02
    floor.data.materials.append(plain("floor", "#6a7078"))
    scene.collection.objects.link(floor)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_end = 3000
    scene.collection.objects.link(cam)
    scene.camera = cam
    beside = figure(-27, 0, -52)
    aboard = figure(-11, FLOOR, -12) + figure(0, STAGE, 27.5)

    def shot(name, at, to, wide=1600, high=900, lens=50, ortho=None, who=()):
        for o in beside + aboard:
            o.hide_render = o not in who
        cam.data.type = "ORTHO" if ortho else "PERSP"
        cam.data.lens = lens
        if ortho:
            cam.data.ortho_scale = ortho
        cam.location = R(*at)
        # Straight down, the car lies along the picture with its front to the left.
        down = Matrix(((0, 1, 0), (-1, 0, 0), (0, 0, 1))) if name == "top" else None
        cam.rotation_euler = down.to_euler() if down else (R(*at) - R(*to)).to_track_quat("Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = wide, high
        scene.render.filepath = os.path.join(out, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    views = {
        # From where the approved picture looks, so the two can be laid side by side.
        "stage": dict(at=(-92, 62, -102), to=(-10, 22, 2), wide=1280, high=720, lens=38, who=aboard),
        "quarter": dict(at=(-122, 82, -142), to=(0, 22, -2), lens=54, who=beside),
        "side": dict(at=(-300, 26, -5), to=(0, 26, -5), ortho=112, who=beside),
        "front": dict(at=(0, 26, -300), to=(0, 26, 0), ortho=100),
        "back": dict(at=(0, 26, 300), to=(0, 26, 0), ortho=100),
        "top": dict(at=(0, 400, 0), to=(0, 0, 0), ortho=100),
        "closeup": dict(at=(-10, 21.5, -37), to=(2, 24.5, 18), lens=28, who=aboard),
    }
    only = os.environ.get("VIEWS")
    for name, view in views.items():
        if only and name not in only.split(","):
            continue
        shot(name, **view)
    if only:
        return
    wire = bpy.data.materials.new("wire")
    wire.use_nodes = True
    nodes, links = wire.node_tree.nodes, wire.node_tree.links
    lines = nodes.new("ShaderNodeWireframe")
    lines.use_pixel_size = True
    lines.inputs[0].default_value = 0.8
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.8, 0.8, 0.8, 1)
    mix.inputs["B"].default_value = (0.02, 0.02, 0.02, 1)
    links.new(lines.outputs[0], mix.inputs["Factor"])
    glow = nodes.new("ShaderNodeEmission")
    links.new(mix.outputs["Result"], glow.inputs["Color"])
    links.new(glow.outputs[0], nodes["Material Output"].inputs["Surface"])
    kept = [o.data.materials[0] for o in objects]
    for o in objects:
        o.data.materials[0] = wire
    floor.hide_render = True
    shot("wire", **{**views["quarter"], "who": ()})
    for o, m in zip(objects, kept):
        o.data.materials[0] = m
    sheet(out, ("quarter", "side", "front", "back", "top", "closeup", "wire"))


def sheet(out, names):
    """All the views on one picture, two to a row."""
    w, h = 800, 450
    rows = math.ceil(len(names) / 2)
    page = np.ones((rows * h, 2 * w, 4), np.float32)
    for i, name in enumerate(names):
        image = bpy.data.images.load(os.path.join(out, f"{name}.png"))
        data = np.empty(1600 * 900 * 4, np.float32)
        image.pixels.foreach_get(data)
        data = data.reshape(900, 1600, 4)
        small = (data[::2, ::2] + data[1::2, ::2] + data[::2, 1::2] + data[1::2, 1::2]) / 4
        y, x = (rows - 1 - i // 2) * h, (i % 2) * w
        page[y : y + h, x : x + w] = small
    image = bpy.data.images.new("sheet", 2 * w, rows * h)
    image.pixels.foreach_set(page.ravel())
    image.filepath_raw, image.file_format = os.path.join(out, "sheet.jpg"), "JPEG"
    image.save()


def main():
    out = os.path.abspath(sys.argv[1])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    car = Car()
    car.build()
    # Before the hidden faces go, because afterwards a buried end no longer closes the piece it holds on with.
    total, loose = car.floating()
    print("FLOATING", len(loose), "of", total, "pieces:", loose[:30])
    objects, removed = meshes(car)
    counts = {o.name: len(o.data.polygons) for o in objects}
    print("CAR meshes", len(objects), "triangles", sum(counts.values()), counts, "hidden removed", removed)
    folder = os.path.join(out, "map", "large")
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "DanceCar.glb"), export_format="GLB", export_yup=True, export_extras=True)
    check(objects)
    if "check" not in sys.argv:
        render(out, objects)


if __name__ == "__main__":
    main()
