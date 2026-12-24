"""The SkyGun: a twin anti-ship gun on a turntable, its turret armor long gone, one barrel burst like a peeled tube.

Real references: battleship turret insides (cradle, trunnions, elevating arc, breech, shell hoist)
https://www.eugeneleeslover.com/ENGINEERING/OP769/OP-769_Part1.pdf , https://eugeneleeslover.com/USNAVY/CHAPTER-7-A.html
and the big coastal guns https://en.wikipedia.org/wiki/40.6_cm_SK_C/34_gun , https://en.wikipedia.org/wiki/Todt_Battery ,
https://bunkermuseumhanstholm.dk/en/learn-more/articles-on-hanstholm-1940-1945/the-38-cm-guns
"""

import math
from wrecks import *
from mathutils import Vector, Matrix

UP = 50  # how high the barrels point, in degrees
X0, Z0 = -40.0, 166.0  # the back end of the barrels
APART = 54.0  # each barrel from the middle
D = Vector((math.cos(math.radians(UP)), 0, math.sin(math.radians(UP))))
TRUN = Vector((X0, 0, Z0)) + D * 110


def gun(y):
    """A frame on a barrel: Z runs to the muzzle, X points down and forward, Y is the world's."""
    return move(X0, y, Z0) @ turn(90 - UP, "Y")


# --- what people use: 1 m = 8/7 studs -----------------------------------------------------------------------------------
M = METER.to_scale()[0]


def thin_rail(w, paint, points, gap=6.0, bars=2):
    """A railing 1.24 studs high along points given in studs."""
    rail(w, paint, [Vector(p) / M for p in points], METER, gap / M, 1.1, bars)


def walk(w, paint, p, q, wide=1.6, posts=12.0):
    """A stair: one closed sloped beam with two thin rails and a few posts."""
    p, q = Vector(p), Vector(q)
    side = (q - p).cross(Z)
    side = (side.normalized() if side.length > 0.01 else X) * wide / 2
    w.bar(paint, "steel", p, q, 0.5, wide)
    for s in (-1, 1):
        a, b = p + side * s, q + side * s
        w.rod(paint, a + Z * 1.3, b + Z * 1.3, 0.22)
        n = max(1, round((b - a).length / posts))
        for i in range(n + 1):
            at = a.lerp(b, i / n)
            w.rod(paint, at, at + Z * 1.3, 0.18)


def zigzag(w, paint, frame, high, long=14.0, level=12.3):
    """A stair tower on one side of the frame's +X: flights to and fro between four posts, with landings."""
    at = lambda x, y, z: frame @ Vector((x, y, z))
    n = max(1, round(high / level))
    for x in (-long / 2 - 1.6, long / 2 + 1.6):
        for y in (-1.9, 1.9):
            w.bar(paint, "steel", at(x, y, -1), at(x, y, high + 1.3), 0.45)
    for i in range(n):
        way, y = 1 if i % 2 else -1, 0.9 if i % 2 else -0.9
        walk(w, paint, at(-long / 2 * way, y, high * i / n), at(long / 2 * way, y, high * (i + 1) / n), 1.4, 7)
        w.box(paint, "steel", (3.2, 3.8, 0.3), frame @ move(way * (long / 2 + 1.5), 0, high * (i + 1) / n))


def strip(w, frame, long, frames="bone", panes=1):
    """One floor's windows on a wall that faces +X: a dark band 2 studs high with a sill, cut by mullions."""
    for i in range(panes):
        y = ((i + 0.5) / panes - 0.5) * long
        lit = int(abs(frame.translation.z * 7 + frame.translation.x + i * 23)) % 6 == 0  # someone's light is on
        w.box(
            "ochre" if lit else "slate",
            "calm" if lit else "machine",
            (0.5, long / panes - 1.2, 2.0),
            frame @ move(0.1, y, 0),
            bare="bw",
        )
    w.box(frames, "calm", (0.9, long, 0.35), frame @ move(0.2, 0, -1.2), bare="w")


def person_door(w, frame, paint="ochre"):
    """2.5 high and 1.25 wide, in a wall that faces +X."""
    door(w, frame @ METER, paint)


def lantern(w, x, y, z=0.0, turned=0.0):
    """A street lamp, 10.4 studs high."""
    here = move(x, y, z) @ turn(turned)
    w.rod("slate", here @ Vector((0, 0, -0.5)), here @ Vector((0, 0, 10.4)), 0.5)
    w.rod("slate", here @ Vector((0, 0, 10.4)), here @ Vector((2.4, 0, 10.8)), 0.35)
    w.box("ochre", "calm", (1.5, 0.8, 0.45), here @ move(2.6, 0, 10.6))


def cabin_box(w, paint, frame, long=14.0, floors=1):
    """Site huts, stacked: 6 studs deep, a window band and a door on each floor. They face +X."""
    for k in range(floors):
        z = k * 4.1
        w.box(paint, "calm", (6, long, 3.9), frame @ move(0, 0, z + 2), bare="b")
        strip(w, frame @ move(3, -1.6, z + 2.4), long - 5, "slate", 3)
        person_door(w, frame @ move(3.0, long / 2 - 1.6, z + 0.1), "slate")


def box_of_goods(w, paint, frame):
    container(w, paint, frame @ METER)


def vehicle(w, paint, frame):
    car(w, paint, frame @ METER)


def prism(w, paint, kind, outline, y0, y1, cut=1.6):
    """A shape drawn from the side as (x, z), counterclockwise seen from -Y, and as thick as y0 to y1."""
    verts, faces, uvs, round_ = w._mesh(paint, cut)
    n, m = len(verts), len(outline)
    for y in (y0, y1):
        verts.extend(w.base @ Vector((x, y, z)) for x, z in outline)
    lo = [min(p[i] for p in outline) for i in (0, 1)]
    span = [max(p[i] for p in outline) - lo[i] for i in (0, 1)]
    a, b, c, d = w._rect(kind, span[0], span[1])
    flat_uv = [(a + (c - a) * (x - lo[0]) / span[0], b + (d - b) * (z - lo[1]) / span[1]) for x, z in outline]
    faces.append(tuple(n + i for i in range(m)))
    uvs.append(tuple(flat_uv))
    faces.append(tuple(n + m + i for i in reversed(range(m))))
    uvs.append(tuple(reversed(flat_uv)))
    round_.extend((False, False))
    for i in range(m):
        j = (i + 1) % m
        a, b, c, d = w._rect("plain", abs(y1 - y0), math.dist(outline[i], outline[j]) + 0.1)
        faces.append((n + i, n + m + i, n + m + j, n + j))
        uvs.append(((a, b), (c, b), (c, d), (a, d)))
        round_.append(False)


def bolt(w, paint, at, way, r=3.2, tall=3.5):
    """Left out: at this size no rivet shows."""


def ring(w, paint, kind, r0, r1, z0, z1, frame=Matrix(), panels=12, faces=4, chamfer=3):
    """A closed band from radius r0 inside to r1 outside, with cut edges."""
    w.tube(
        paint,
        kind,
        [(r0, z0), (r1 - chamfer, z0), (r1, z0 + chamfer), (r1, z1 - chamfer), (r1 - chamfer, z1), (r0, z1)],
        frame,
        panels,
        faces,
    )


def round_xy(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def beam(w, paint, p, q, thick, deep=None, kind="steel"):
    w.bar(paint, kind, p, q, thick, deep, cut=1.2)


def base(w):
    # The barbette: a drum on a footing, with buttress ribs, bolts and the roller path.
    ring(w, "slate", "slab", 90, 130, -10, 14, panels=16, faces=3, chamfer=5)
    w.tube("sage", "armor", [(116, 12), (108, 58)], panels=12, faces=4)
    ring(w, "slate", "steel", 100, 119, 54, 66, panels=16, faces=3)
    # Floors inside the drum: windows between the ribs, and a door at its foot.
    for i in range(12):
        for k in range(8):
            z = 18.5 + k * 4.4
            if i % 3 == 1 and 22 < z < 46:
                continue
            r = (116 - 8 * (z - 12) / 46) * math.cos(math.radians(7.5))
            for a in (-7.5, 7.5):
                strip(w, turn(i * 30 + a) @ move(r + 0.5, 0, z), 17, "sage", 3)
        if i % 3 == 0:
            person_door(w, turn(i * 30) @ move(130.5, 0, 14))
    thin_rail(w, "ochre", [round_xy(2 * math.pi * i / 32, 128, 14.2) for i in range(33)], 9, 1)
    for i in range(24):
        a = 2 * math.pi * (i + 0.5) / 24
        bolt(w, "slate", round_xy(a, 123, 13), (0, 0, 1), 3.8, 5)
    for i in range(12):
        t = turn(i * 30 + 15)
        prism_frame = w.base
        w.base = t
        prism(w, "sage", "plain", [(108, 12), (129, 12), (129, 20), (113, 55), (105, 55)], -7, 7, 1.4)
        w.base = prism_frame
        for z in (22, 44):
            bolt(w, "slate", t @ Vector((129 - (z - 20) * 0.46, 0, z)), t @ Vector((1, 0, 0.45)), 2.8)
        if i % 3 == 1:
            w.box("ochre", "hazard", (3, 24, 6), t @ turn(15) @ move(111.5, 0, 34) @ turn(-10, "Y"), cut=0.8)
    # Rollers under the turntable.
    for i in range(28):
        a = 2 * math.pi * i / 28
        w.tube(
            "slate",
            "machine",
            [(5.5, -9), (7.5, -6), (7.5, 6), (5.5, 9)],
            along(round_xy(a, 117, 72), round_xy(a, 140, 72)),
            2,
            4,
            caps="steel",
        )
    ring(w, "slate", "machine", 40, 108, 66, 80, panels=10, faces=3)
    w.block((244, 244, 76), move(0, 0, 28), "Cylinder")


def turntable(w):
    ring(w, "slate", "steel", 100, 140, 79, 85, panels=16, faces=3, chamfer=2)
    ring(w, "sage", "armor", 20, 147, 84, 100, panels=16, faces=3, chamfer=4)
    w.tube("slate", "old", [(143, 100), (10, 101)], panels=12, faces=4)
    w.block((294, 294, 22), move(0, 0, 90), "Cylinder")
    w.tube(
        "ochre",
        "hazard",
        [(146, 87), (148.4, 88), (148.4, 95), (146, 96)],
        Matrix(),
        24,
        2,
        keep=lambda a, j: int(a / (math.pi / 12)) % 4 < 2,
    )
    for i in range(32):
        a = 2 * math.pi * (i + 0.5) / 32
        bolt(w, "slate", round_xy(a, 147, 92), (math.cos(a), math.sin(a), 0), 3)
    # The catwalk around it, with a rail that is bent and broken on one side.
    ring(w, "slate", "steel", 145, 162, 94, 99, panels=16, faces=3, chamfer=1.5)
    for i in range(20):
        a = 2 * math.pi * i / 20
        prism_frame, w.base = w.base, turn(math.degrees(a))
        prism(w, "slate", "plain", [(145, 76), (149, 76), (161, 94), (145, 94)], -2.5, 2.5, 0.6)
        w.base = prism_frame
    for i in range(32):
        a, b = 2 * math.pi * i / 32, 2 * math.pi * (i + 1) / 32
        if i in (19, 20, 21):
            continue
        thin_rail(w, "ochre", [round_xy(a, 160.5, 99), round_xy(b, 160.5, 99)], 6)
        if i % 4 == 2:
            lantern(w, math.cos(a) * 154, math.sin(a) * 154, 99, math.degrees(a) + 180)
    # The torn piece of catwalk hangs down.
    a = 2 * math.pi * 27.2 / 44
    beam(w, "slate", round_xy(a, 153, 96), round_xy(a + 0.2, 144, 36), 4, 15)
    beam(w, "ochre", round_xy(a, 160, 96), round_xy(a + 0.26, 145, 48), 2.4)
    # Rails on the deck for the shell cart.
    for y in (-24, 24):
        w.bar("slate", "steel", (-135, y, 102), (-20, y, 102), 1.2, 1.2, cut=0.0)
    for x in range(-128, -20, 14):
        w.box("slate", "rust", (3, 56, 0.8), move(x, 0, 101), cut=0.0)
    # Two stair towers up from the ground.
    for deg in (-148, 118):
        zigzag(w, "ochre", turn(deg) @ move(167, 0, 0) @ turn(90), 99, 18)


def cheek(w, side):
    """One side frame of the mount: legs, beams and braces up to the trunnion bearing."""
    y0, y1 = sorted((side * 94, side * 116))
    tx, tz = TRUN.x, TRUN.z
    prism(w, "sage", "calm", [(-100, 99), (104, 99), (100, 126), (-96, 126)], y0, y1, 2.4)
    prism(
        w, "sage", "armor", [(58, 124), (100, 124), (tx + 40, tz + 4), (tx + 8, tz + 4)], y0 + 1, y1 - 1, 2.4
    )  # front leg
    prism(
        w, "sage", "armor", [(-96, 124), (-62, 124), (tx - 14, tz - 4), (tx - 40, tz + 2)], y0 + 1, y1 - 1, 2.4
    )  # back leg
    prism(w, "sage", "split", [(-72, 176), (66, 176), (60, 196), (-60, 196)], y0 + 4, y1 - 4, 2)
    head = [
        (tx - 48, tz - 16),
        (tx - 30, tz - 34),
        (tx + 30, tz - 34),
        (tx + 48, tz - 16),
        (tx + 40, tz + 14),
        (tx - 40, tz + 14),
    ]
    prism(w, "sage", "calm", head, y0 - 1, y1 + 1, 2.6)
    cap = [(tx - 40, tz + 14), (tx + 40, tz + 14), (tx + 24, tz + 42), (tx - 24, tz + 42)]
    prism(w, "slate", "plain", cap, y0 + 2, y1 - 2, 2)
    out = side * 118
    beam(w, "slate", (-70, side * 105, 128), (6, side * 105, 176), 10, 12)
    beam(w, "slate", (72, side * 105, 128), (-4, side * 105, 176), 10, 12)
    beam(w, "slate", (tx - 2, side * 105, 194), (tx - 2, side * 105, tz - 32), 14, 12)
    # Armor plates still bolted on, one torn loose.
    prism(w, "sage", "patched", [(4, 129), (62, 129), (50, 172), (14, 172)], *sorted((side * 108, side * 115)), 1.6)
    if side > 0:
        prism(w, "sage", "patched", [(-66, 129), (-8, 129), (-12, 172), (-50, 172)], 108, 115, 1.6)
    else:
        w.box("sage", "split", (50, 5, 42), move(-48, -124, 140) @ turn(-20, "X") @ turn(24, "Y"), (0.8, 1), cut=1)
        beam(w, "red", (-38, -105, 126), (-22, -112, 160), 4)
    for p in (
        (-86, 112),
        (-52, 112),
        (-18, 112),
        (18, 112),
        (54, 112),
        (90, 112),
        (-44, 186),
        (44, 186),
        (tx - 36, tz),
        (tx + 36, tz),
        (tx - 28, tz - 24),
        (tx + 28, tz - 24),
    ):
        bolt(w, "slate", (p[0], out - side * 2, p[1]), (0, side, 0), 4, 5)
    for t in (0.2, 0.4, 0.6, 0.8):
        for a, b in (((79, 126), (tx + 24, tz)), ((-79, 126), (tx - 27, tz - 2))):
            bolt(w, "slate", (a[0] + (b[0] - a[0]) * t, side * 115, a[1] + (b[1] - a[1]) * t), (0, side, 0), 3.4, 4)
    # The trunnion: the bearing, its cap with a ring of bolts, and a warning band.
    axle = move(tx, side * 112, tz) @ turn(-90 * side, "X")
    w.tube("slate", "steel", [(34, 0), (34, 10), (30, 14)], axle, 8, 4)
    w.tube("ochre", "hazard", [(30, 13), (24, 17)], axle, 6, 4)
    w.tube("slate", "machine", [(24, 15), (22, 24), (12, 28)], axle, 6, 4, caps="steel")
    for i in range(10):
        a = 2 * math.pi * i / 10
        bolt(w, "slate", axle @ Vector((28 * math.cos(a), 28 * math.sin(a), 15)), (0, side, 0), 2.8)
    # Solid shapes.
    for p, q, deep in (((79, 100), (tx + 24, tz), 40), ((-79, 100), (tx - 27, tz), 32)):
        a, b = Vector((p[0], side * 105, p[1])), Vector((q[0], side * 105, q[1]))
        w.block((22, deep, (b - a).length), along(a, b) @ move(0, 0, (b - a).length / 2))
    w.block((200, 22, 28), move(2, side * 105, 113))
    w.block((132, 20, 20), move(0, side * 105, 186))
    w.block((92, 36, 76), move(tx, side * 114, tz + 4))
    w.block((60, 6, 44), move(33, side * 111, 150))
    # A red mark on the bearing head.
    for i in range(3):
        prism(
            w,
            "red",
            "plain",
            [
                (tx - 26 + i * 18, tz + 20),
                (tx - 18 + i * 18, tz + 20),
                (tx - 10 + i * 18, tz + 36),
                (tx - 18 + i * 18, tz + 36),
            ],
            *sorted((side * 114, side * 116)),
            0.3,
        )


def barrel(w, side, burst):
    y = side * APART
    g = gun(y)
    at = lambda x, yy, s: g @ Vector((x, yy, s))
    band = lambda paint, kind, r, s0, s1, extra=4.5: w.tube(
        paint, kind, [(r - 1, s0), (r + extra, s0 + 2.5), (r + extra, s1 - 2.5), (r - 1, s1)], g, 6, 4
    )
    # Breech: a squared block with a screw door and its hand wheel.
    w.box("slate", "machine", (70, 62, 44), g @ move(0, 0, 24), (0.94, 0.94), cut=4)
    w.box("sage", "armor", (78, 68, 18), g @ move(0, 0, 50), cut=3, sides="plain")
    w.tube("slate", "steel", [(12, -14), (25, -9), (27, 3)], g, 6, 4, caps="steel")
    ring(w, "ochre", "hazard", 12, 22, -14, -9, g, 6, 3, 1)
    w.tube("red", "plain", [(1.0, -15), (1.5, -15), (1.5, -14.6), (1.0, -14.6)], g @ move(0, 27, 0), 2, 4)
    # The tube, thinner in steps to the muzzle.
    w.tube("slate", "steel", [(30, 56), (30, 100), (30, 150), (30, 192)], g, 6, 4)
    w.tube("sage", "calm", [(32, 182), (32, 222), (29.5, 258), (29.5, 262)], g, 6, 4)  # sleeve
    w.tube("slate", "steel", [(28, 260), (26, 300), (25, 336)], g, 6, 4)
    w.tube("sage", "calm", [(27.5, 334), (25, 384), (24, 388)], g, 6, 4)
    end = 440 if burst else 492
    split = (lambda a, j: not (j == 1 and (a < 0.3 or 3.3 < a < 3.6))) if burst else None
    w.tube("sage", "plain", [(22, 386), (21, 420), (19.5, end)], g, 6, 4, keep=split)
    for s, r in ((182, 30), (258, 29), (334, 25), (386, 23)):
        band("slate", "steel", r + 1, s, s + 11)
    band("red", "plain", 30, 226, 238, 3.4)
    if not burst:
        band("red", "plain", 21, 444, 454, 2)
        # Muzzle brake: three baffles with open slots between them.
        band("slate", "steel", 19, 484, 496, 8)
        for s in (502, 518):
            w.tube("sage", "plain", [(14, s), (30, s), (33, s + 3), (33, s + 8), (30, s + 11), (14, s + 11)], g, 6, 4)
        w.tube("slate", "machine", [(17, 494), (17, 532), (12, 532), (12, 500)], g, 6, 4)
        for a in (0.6, 2.54, 3.74, 5.68):
            w.bar(
                "slate",
                "steel",
                at(math.cos(a) * 27, math.sin(a) * 27, 494),
                at(math.cos(a) * 27, math.sin(a) * 27, 529),
                8,
                cut=1,
            )
        w.block((64, 64, 50), g @ move(0, 0, 508), "Cylinder")
        w.block((44, 44, 100), g @ move(0, 0, 434), "Cylinder")
    else:
        w.tube("slate", "rust", [(13, end), (13, end - 40)], g, 6, 4)
        band("slate", "rust", 19, end - 12, end, 3)
        for k in range(7):
            a = k * 2 * math.pi / 7 + 0.35
            long = (84, 60, 96, 52, 80, 68, 90)[k]
            curl = math.radians((108, 150, 80, 165, 125, 96, 140)[k])
            r, s, path = 18.5, end - 1.0, []
            for j in range(10):
                path.append((r, s))
                bend = curl * ((j + 0.5) / 9) ** 1.3
                r += math.sin(bend) * long / 9
                s += math.cos(bend) * long / 9
            grid = []
            for i in range(4):
                row = []
                for j, (r, s) in enumerate(path):
                    half = 0.56 * 19 * (1 - 0.72 * (j / 9) ** 2.2)
                    off = (i / 3 - 0.5) * 2 * half
                    tooth = 5 if i % 2 and j > 4 else 0
                    row.append(
                        g
                        @ Vector((math.cos(a) * r - math.sin(a) * off, math.sin(a) * r + math.cos(a) * off, s + tooth))
                    )
                grid.append(row)
            w.surface("slate", "rust" if k % 3 == 0 else "steel", grid, (3, 3), None, "rust")
            for j in (0, 3, 6):  # the thick edge of the torn steel
                for i in (0, 3):
                    w.bar("slate", "rust", grid[i][j], grid[i][j + 3], 3.2)
        w.block((88, 88, 70), g @ move(0, 0, end + 24), "Cylinder")
        w.block((44, 44, 50), g @ move(0, 0, end - 25), "Cylinder")
    # Cradle around the barrel, with the recoil cylinders above and below.
    w.tube("sage", "armor", [(37, 64), (42, 72), (42, 118), (42, 168), (37, 176)], g, 8, 1)
    for s in (70, 164):
        ring(w, "slate", "steel", 34, 47, s, s + 10, g, 8, 2, 2)
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            bolt(
                w,
                "slate",
                at(math.cos(a) * 46, math.sin(a) * 46, s + 5),
                g.to_3x3() @ Vector((math.cos(a), math.sin(a), 0)),
                3,
            )
    for x, yy, r, s0, s1 in ((-45, -14, 10, 66, 186), (-45, 14, 10, 66, 186), (46, 0, 13, 72, 196)):
        w.pipe("slate", "steel", at(x, yy, s0), at(x, yy, s1), r, 2, 4)
        w.pipe("slate", "plain", at(x, yy, s1), at(x, yy, s1 + 36), r * 0.55, 2, 4)
        for s in (s0 + 8, s1 - 8, s1 + 34):
            w.tube(
                "ochre",
                "steel",
                [(r * 0.7, -3.5), (r * 1.3, -2.5), (r * 1.3, 2.5), (r * 0.7, 3.5)],
                g @ move(x, yy, s),
                2,
                4,
            )
        w.box("slate", "machine", (abs(x) - 12, 13, 12), g @ move(x * 0.74, yy, s1 + 34), cut=1.5)
    w.block((92, 92, 204), g @ move(0, 0, 86), "Cylinder")
    w.block((64, 64, 96), g @ move(0, 0, 236), "Cylinder")
    w.block((52, 52, 108), g @ move(0, 0, 336), "Cylinder")


def cradle_and_gear(w):
    g = gun(0)
    # The yoke that joins both cradles to the trunnions.
    w.box("slate", "machine", (52, 40, 70), g @ move(6, 0, 116), cut=3)
    for s in (80, 154):
        w.box("sage", "calm", (34, 56, 13), g @ move(-18, 0, s), (0.9, 1), cut=2)
    w.pipe("slate", "steel", (TRUN.x, -114, TRUN.z), (TRUN.x, 114, TRUN.z), 16, 2, 4)
    for side in (-1, 1):
        w.box("sage", "plain", (56, 16, 52), move(TRUN.x, side * 92, TRUN.z), (0.86, 1), cut=3)
    # The elevating arc with its teeth, and the pinion that drives it.
    c = Vector((TRUN.x, 0, TRUN.z))
    on = lambda deg, r, y=0: c + Vector((math.cos(math.radians(deg)) * r, y, math.sin(math.radians(deg)) * r))
    steps = [196 + i * 9.5 for i in range(12)]
    for a, b in zip(steps, steps[1:]):
        for y in (-9, 9):
            w.bar("ochre", "steel", on(a, 112, y), on(b, 112, y), 6, 15, cut=1)
        for k in range(3):
            d = a + (b - a) * (k + 0.5) / 3
            w.box("slate", "steel", (9, 24, 5.5), along(on(d, 114), on(d, 124)) @ move(0, 0, 4), (0.6, 1), cut=0.0)
    for d in (206, 233, 262, 292):
        w.bar("slate", "steel", on(d, 20), on(d, 108), 9, 12, cut=1)
    pin = on(262, 135)
    w.tube(
        "slate", "machine", [(14, -16), (17, -12), (17, 12), (14, 16)], move(*pin) @ turn(90, "X"), 4, 4, caps="steel"
    )
    for i in range(12):
        w.box("slate", "steel", (6, 24, 6), move(*pin) @ turn(i * 30, "Y") @ move(0, 0, 18), (0.6, 1), cut=0.0)
    for y in (-22, 22):
        prism(
            w,
            "sage",
            "plain",
            [(pin.x - 30, 99), (pin.x + 30, 99), (pin.x + 10, pin.z + 6), (pin.x - 10, pin.z + 6)],
            y - 5,
            y + 5,
            1.4,
        )
    w.pipe("slate", "steel", (pin.x, -30, pin.z), (pin.x, 30, pin.z), 6, 2, 3)
    w.block((60, 54, 50), move(pin.x, 0, 122))


def shell(w, frame):
    """A giant shell, 64 studs, standing on its base at the frame."""
    w.tube("slate", "steel", [(9, 0), (12, 2), (12, 6), (11, 7), (11, 38)], frame, 2, 6, caps="steel")
    w.tube("ochre", "steel", [(11, 7.5), (12.4, 8.5), (12.4, 13), (11, 14)], frame, 2, 6)
    w.tube("red", "plain", [(11, 38), (9.6, 48), (6, 58), (1.2, 66)], frame, 2, 6)


def ammunition(w):
    # The rack at the back, with one place empty.
    for y in (-78, -52, 52, 78):
        shell(w, move(-116, y, 104))
    shell(w, move(-88, -74, 104))
    shell(w, move(-88, 74, 104))
    for side in (-1, 1):
        w.box("slate", "steel", (60, 62, 7), move(-102, side * 68, 103), cut=1.5)
        for x in (-130, -74):
            for y in (38, 94):
                w.bar("ochre", "steel", (x, side * y, 100), (x, side * y, 140), 4, cut=0.8)
            w.bar("ochre", "steel", (x, side * 38, 138), (x, side * 94, 138), 4, cut=0.8)
        w.block((60, 62, 68), move(-102, side * 68, 134))
    # The hoist: a lattice mast from the magazine, a jib over the breeches and a shell on its way up.
    w.truss("ochre", (-126, 0, 100), (-126, 0, 236), 26, 27, 3.6, "calm")
    w.box("sage", "vents", (40, 40, 30), move(-126, 0, 115), (0.9, 0.9), cut=2.5)
    w.box("sage", "calm", (38, 36, 18), move(-126, 0, 244), (0.8, 0.8), cut=2.5)
    beam(w, "ochre", (-126, 0, 236), (-66, 0, 218), 7, 14)
    beam(w, "slate", (-126, 0, 196), (-84, 0, 222), 5)
    w.tube(
        "slate", "machine", [(5, -10), (9, -7), (9, 7), (5, 10)], move(-66, 0, 216) @ turn(90, "X"), 3, 4, caps="steel"
    )
    w.bar("slate", "steel", (-66, 0, 212), (-84, 0, 190), 1.6)
    w.bar("slate", "steel", (-66, 0, 212), (-54, 0, 190), 1.6)
    hung = along((-98, 0, 180), (-40, 0, 186)) @ move(0, 0, -4)
    shell(w, hung)
    for s in (14, 40):
        ring(w, "ochre", "steel", 10, 15, s, s + 6, hung, 2, 6, 1)
    # The loading tray that leads to the breeches.
    for side in (-1, 1):
        beam(w, "slate", (-108, side * 13, 158), (-44, side * 13, 160), 5, 7)
        beam(w, "slate", (-100, side * 13, 100), (-96, side * 13, 157), 6)
    w.block((34, 34, 156), move(-126, 0, 176))
    # One shell fell out and lies beside the gun, with another's cap.
    fallen = along((-134, -34, 12), (-112, -88, 12))
    shell(w, fallen @ move(0, 0, -4))
    w.block((25, 25, 68), fallen @ move(0, 0, 29), "Cylinder")


def cab(w):
    """The layer's cab, armored, hung outside the left cheek."""
    prism(w, "sage", "armor", [(-60, 140), (24, 140), (38, 162), (30, 200), (-48, 204), (-60, 190)], -150, -119, 3)
    prism(w, "slate", "plain", [(-64, 204), (32, 200), (26, 210), (-54, 213)], -154, -118, 1.5)
    # Four floors of windows with piers between them.
    for z, long, x in ((147, 76, -18), (159, 80, -16), (176, 80, -13), (192, 72, -14)):
        for k in range(9):
            y = x + (k - 4) * long / 9
            w.box(
                "ochre" if (k * 5 + int(z)) % 7 == 0 else "slate",
                "calm" if (k * 5 + int(z)) % 7 == 0 else "machine",
                (4.6, 0.5, 2.0),
                move(y, -150.2, z),
                bare="bn",
            )
        w.box("ochre", "calm", (long, 0.9, 0.5), move(x, -150.3, z - 1.4), bare="n")
    person_door(w, move(-60.4, -134, 141) @ turn(180), "red")
    w.box("slate", "steel", (100, 8, 1.2), move(-13, -154, 140), cut=0.0)
    thin_rail(w, "ochre", [(-63, -158, 140.6), (37, -158, 140.6)])
    thin_rail(w, "ochre", [(-64, -156, 213), (30, -156, 213), (30, -120, 213)])
    cabin_box(w, "sage", move(-30, -137, 213) @ turn(-90), 16, 1)
    for x in (-50, 20):
        beam(w, "slate", (x, -112, 108), (x, -138, 142), 6)
        beam(w, "slate", (x, -112, 145), (x, -138, 143), 5)
    w.tube("slate", "machine", [(7, 206), (7, 222), (10, 224), (10, 230)], move(-30, -134), 2, 5, caps="steel")
    w.tube("ochre", "steel", [(1.5, 208), (1, 262)], move(10, -138), 1, 5)
    w.block((94, 34, 72), move(-13, -135, 176))


def small_things(w):
    tx, tz = TRUN.x, TRUN.z
    # Ladders up both cheeks to a platform by the bearings, pipes, cable drums, lamps and boxes on the deck.
    for side in (-1, 1):
        y = side * 124
        walk(w, "ochre", (100, y, 100), (60, y, 168), 1.6, 8)
        w.box("slate", "steel", (14, 6, 0.6), move(55, y, 168), cut=0.0)
        walk(w, "ochre", (50, y + side * 3, 168), (74, y + side * 3, 224), 1.6, 8)
        w.box("slate", "steel", (52, 30, 2), move(52, side * 130, 224), cut=0.0)
        beam(w, "slate", (60, side * 112, 198), (60, side * 142, 222), 4)
        thin_rail(
            w, "ochre", [(26, side * 116, 225), (26, side * 145, 225), (78, side * 145, 225), (78, side * 116, 225)]
        )
        cabin_box(w, "sage", move(40, side * 131, 225) @ turn(90 * side), 12, 1)
        w.block((52, 30, 5), move(52, side * 130, 224))
        for x, z, r, col in ((-84, 108, 4, "red"), (-84, 118, 3, "slate")):
            w.pipe(col, "plain", (-92, side * 119, z), (88, side * 119, z), r, 2, 3)
        w.pipe("red", "plain", (30, side * 119, 118), (tx + 4, side * 119, tz - 40), 3.2, 2, 3)
        w.pipe("red", "plain", (tx + 4, side * 119, tz - 40), (tx - 30, side * 119, tz - 26), 3.2, 2, 3)
        lantern(w, tx - 14, side * 105, tz + 42, 90 * side)
        thin_rail(
            w,
            "ochre",
            [
                (tx - 24, side * 96, tz + 42),
                (tx + 24, side * 96, tz + 42),
                (tx + 24, side * 114, tz + 42),
                (tx - 24, side * 114, tz + 42),
                (tx - 24, side * 96, tz + 42),
            ],
        )
    for x, y, s, turned in ((112, 40, 26, 20), (108, -52, 20, -14), (100, 72, 18, 52)):
        f = move(x, y, 100 + s * 0.36) @ turn(turned)
        w.box("sage", "calm", (s, s * 1.3, s * 0.72), f, (0.96, 0.97), cut=0.0)
        w.box("slate", "steel", (s + 1, s * 1.3 + 1, 0.8), f @ move(0, 0, s * 0.36), cut=0.0)
        for k in range(int(s * 0.72 / 4.1)):
            strip(w, f @ move(s * 0.49, 0, -s * 0.36 + 2.6 + k * 4.1), s, "slate", 4)
        person_door(w, f @ move(0, -s * 0.65, -s * 0.36) @ turn(-90))
        w.block((s, s * 1.3, s * 0.8), f)
    for y in (-20, 20):
        w.tube(
            "red",
            "plain",
            [(9, -7), (15, -6), (15, -3), (10, -2), (10, 2), (15, 3), (15, 6), (9, 7)],
            move(118, y - 4, 115) @ turn(90, "X"),
            3,
            4,
            caps="steel",
        )
    # What is left of the front shield: two thick sloped plates, one with its upper half torn away.
    whole = [(114, 99), (132, 99), (126, 150), (108, 186), (96, 186), (112, 146)]
    prism(w, "sage", "armor", whole, -88, -12, 2.4)
    torn = [(114, 99), (132, 99), (127, 140), (123, 134), (119, 156), (116, 138), (112, 146)]
    prism(w, "sage", "patched", torn, 14, 84, 1.8)
    for y in (-88, -51, -14, 16, 82):
        tall = y < 0
        beam(w, "slate", (133, y, 100), (127, y, 150 if tall else 136), 6, 7)
        if tall:
            beam(w, "slate", (127, y, 150), (107, y, 188), 6, 7)
        beam(w, "slate", (115, y, 134), (84, y, 101), 6)
    for y in range(-78, -14, 16):
        bolt(w, "slate", (127.5, y, 144), (1, 0, 0.12), 3.6, 4)
        bolt(w, "slate", (131, y, 108), (1, 0, 0.12), 3.6, 4)
    for y in (-66, -51, -36):
        w.box("red", "plain", (3, 8, 24), move(120, y, 163) @ turn(-28, "Y") @ turn(24, "X"), cut=0.5)
    w.box("slate", "machine", (4, 26, 9), move(130.5, -51, 128) @ turn(-7, "Y"), cut=0.8)
    w.box("ochre", "hazard", (4, 66, 6), move(132.4, -50, 116) @ turn(-7, "Y"), cut=0.8)
    for y, wide, high in ((-50, 76, 87), (49, 70, 52)):
        w.block((20, wide, high), move(118, y, 99 + high / 2))
    # A slab of armor that came off lies against the base, and the barrel's torn band.
    f = move(44, -119, 24) @ turn(-70) @ turn(-24, "Y")
    w.box("sage", "patched", (10, 58, 60), f, (0.9, 0.7), cut=2)
    w.block((10, 58, 60), f)
    lying = move(118, 52, 26) @ turn(24) @ turn(58, "Y")
    w.tube(
        "sage",
        "old",
        [(17, -8), (27, -7), (30, -3), (30, 4), (27, 8), (17, 9), (17, -8)],
        lying,
        6,
        4,
        keep=lambda a, j: a < 4.9,
    )
    w.block((60, 60, 18), lying, "Cylinder")


def life(w):
    """Huts, containers, trucks and lamps at its foot."""
    for i, (x, y, t, high) in enumerate(
        (
            (168, 100, 30, 4),
            (158, 116, 30, 3),
            (148, 132, 30, 2),
            (-182, 18, 95, 3),
            (-170, 24, 95, 2),
            (50, -186, 0, 3),
            (66, -188, 0, 2),
            (-60, -190, 8, 2),
        )
    ):
        for k in range(high):
            box_of_goods(w, ("red", "ochre", "slate", "sage")[(i + k) % 4], move(x, y, k * 3.0) @ turn(t))
    for i, (x, y, t) in enumerate(
        (
            (188, -60, 80),
            (192, -40, 95),
            (-60, 200, 10),
            (-44, 204, 12),
            (-130, -140, 45),
            (120, 168, -35),
            (-185, 60, 100),
        )
    ):
        vehicle(w, ("red", "ochre", "slate", "sage")[i % 4], move(x, y) @ turn(t))
    cabin_box(w, "sage", move(196, -110, 0) @ turn(150), 18, 2)
    cabin_box(w, "ochre", move(-95, 195, 0) @ turn(-62), 20, 2)
    for i in range(12):
        a = math.radians(i * 30 + 8)
        lantern(w, math.cos(a) * 180, math.sin(a) * 180, 0, math.degrees(a) + 180)


def landmark():
    w = Wreck("SkyGun", seed=31, base=Matrix(), span=30)
    w.trim = 0.45
    base(w)
    turntable(w)
    for side in (-1, 1):
        cheek(w, side)
    cradle_and_gear(w)
    barrel(w, -1, True)
    barrel(w, 1, False)
    ammunition(w)
    cab(w)
    small_things(w)
    life(w)
    for x, y in ((225, 60), (150, -200), (-200, -140), (-215, 110), (40, 235)):
        w.spot(x, y)
    return w
