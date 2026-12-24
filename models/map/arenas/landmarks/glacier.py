"""A deep-space dish antenna, standing: a portal mount on a round track, a bowl 580 studs across tipped low toward -Y,
a third of its panels torn off at the upper left.

Real references (outline and build: azimuth track and pedestal, alidade, elevation axle and bull gear,
counterweights, panel rings on a truss backup, four-legged feed support):
https://ntrs.nasa.gov/api/citations/19750008665/downloads/19750008665.pdf
https://www.nasa.gov/image-article/reflector-alidade-quadripod-under-construction/
https://www.jpl.nasa.gov/images/pia26455-deep-space-station-23-goldstone-antenna-gets-its-quadripod/
https://en.wikipedia.org/wiki/Effelsberg_100-metre_Radio_Telescope
"""

import math
from wrecks import *
from mathutils import Vector, Matrix

R, DEEP, TILT = 290.0, 95.0, math.radians(15)
AIM = Vector((0, -math.cos(TILT), math.sin(TILT)))  # where it looks
UP = Vector((0, math.sin(TILT), math.cos(TILT)))  # up across the bowl
FACE = Vector((0, -70, 353))  # the middle of the rim
V = FACE - AIM * DEEP  # the bottom of the bowl
E = Vector((0, 82, 312))  # the elevation axle
SECTORS, BANDS = 24, (58, 106, 154, 201, 247, 290)
SIDE, FRONT, BACK = 120, -69, 169  # the columns of the mount
MID = 50  # the middle of the track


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
        walk(w, paint, at(-long / 2 * way, y, high * i / n), at(long / 2 * way, y, high * (i + 1) / n), 1.4, 9)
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
    w.box(frames, "calm", (0.9, long, 0.35), frame @ move(0.2, 0, -1.2), bare="wbew")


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


def dish(deg, r, back=0.0):
    a = math.radians(deg)
    return V + X * (math.cos(a) * r) + UP * (math.sin(a) * r) + AIM * (DEEP * (r / R) ** 2 - back)


def deep(r):  # how far the trusses stand behind the bowl
    return 46 - 32 * max(0.0, (r - 150) / 140) if r > 110 else 46


def torn(s, b):
    """Panels gone: the upper left, with a ragged edge, and two single holes."""
    first = {5: 4, 6: 3, 7: 2, 8: 1, 9: 1, 10: 2, 11: 1, 12: 3, 13: 4}.get(s)
    return (first is not None and b >= first) or (s, b) in ((20, 3), (2, 4), (14, 4))


def box_on(w, paint, kind, p, q, wide, tall, cut=1.5, solid=True):
    """A heavy member from p to q."""
    w.bar(paint, kind, p, q, tall, wide, cut=cut)
    if solid:
        long = (Vector(q) - Vector(p)).length
        w.block((long, wide, tall), along(p, q) @ move(0, 0, long / 2) @ turn(-90, "Y"))


def plate(w, s, b):
    """One panel of the bowl, with a gap around it."""
    step = 360 / SECTORS
    r0, r1 = BANDS[b] + 1.2, BANDS[b + 1] - 1.2
    gap = math.degrees(1.2 / ((r0 + r1) / 2))
    a0, a1 = s * step + gap, (s + 1) * step - gap
    grid = [[dish(a1 + (a0 - a1) * i / 2, r0 + (r1 - r0) * j / 2) for j in range(3)] for i in range(3)]
    kind = ("calm", "calm", "split", "calm", "patched", "calm", "cross")[(s * 3 + b * 5) % 7]
    paint = "bone"
    if b == 4 and s % 6 in (2, 3):
        paint, kind = "orange", "calm"
    w.surface(paint, kind, grid, (2, 2), None, "calm")


def bowl(w):
    step = 360 / SECTORS
    for s in range(SECTORS):
        for b in range(len(BANDS) - 1):
            if not torn(s, b):
                plate(w, s, b)
    # Radial trusses behind it, and hoops between them.
    for s in range(SECTORS):
        a = s * step
        rs = [BANDS[0]] + list(BANDS[1:])
        for i, (r0, r1) in enumerate(zip(rs, rs[1:])):
            front0, front1 = dish(a, r0, 6), dish(a, r1, 6)
            rear0, rear1 = dish(a, r0, deep(r0)), dish(a, r1, deep(r1))
            w.bar("orange", "calm", front0, front1, 6.5, 6.5)
            w.bar("orange", "calm", rear0, rear1, 7.5, 7.5)
            w.bar("orange", "calm", rear0, front0, 4.5)
            w.bar("orange", "calm", rear0, front1, 4)
        w.bar("orange", "calm", dish(a, R, 6), dish(a, R, deep(R)), 5)
    for k, r in enumerate(BANDS):
        for s in range(SECTORS):
            a0, a1 = s * step, (s + 1) * step
            gone = torn(s, min(k, 4)) and torn(s, max(k - 1, 0))
            w.bar("orange", "calm", dish(a0, r, 7), dish(a1, r, 7), 5)
            if k in (2, 4, 5):
                w.bar("orange", "calm", dish(a0, r, deep(r)), dish(a1, r, deep(r)), 5)
            if gone or k in (3, 5):
                w.bar("orange", "calm", dish(a0, r, deep(r)), dish(a1, r, 7), 3.5)
    # The rim beam. Where the panels tore off it broke too.
    for i in range(SECTORS * 2):
        a0, a1 = i * step / 2, (i + 1) * step / 2
        s = i // 2
        if s in (8, 9, 11):
            continue
        w.bar("ochre" if i % 4 < 2 else "orange", "calm", dish(a0, R + 2, 3), dish(a1, R + 2, 3), 12, 10)
    # Its bent ends and loose girders.
    for p, q in (
        (dish(8 * step, R + 2, 3), dish(8 * step + 9, R + 20, 40)),
        (dish(10 * step, R + 2, 3), dish(10 * step - 8, R - 14, -26)),
        (dish(11 * step, R + 2, 3), dish(11 * step + 4, R - 30, 52)),
        (dish(12 * step, R + 2, 3), dish(12 * step - 10, R + 6, -34)),
    ):
        w.bar("orange", "rust", p, q, 9, 9)
    # A panel that still hangs by one corner, and loose cables.
    top = dish(12 * step, 247, 0)
    hang = Matrix.Translation(top + Vector((-6, -8, -38))) @ turn(-24, "Y") @ turn(12, "X")
    w.box("bone", "patched", (50, 3, 66), hang, (0.7, 1), (8, 0), cut=0.8)
    for s, r, long in ((8, 154, 70), (10, 201, 55), (9, 106, 40)):
        p = dish(s * step, r, 20)
        m = p + Vector((w.random.uniform(-8, 8), -6, -long * 0.6))
        w.bar("slate", "steel", p, m, 2.2)
        w.bar("slate", "steel", m, m + Vector((9, -2, -long * 0.4)), 2.2)
    # What a shot hits: boxes along the bowl, two sectors each.
    for t in range(SECTORS // 2):
        a = (2 * t + 1) * step
        for low, high in ((58, 154), (154, 228), (228, 290)):
            b = 1 if low < 100 else 3 if low < 200 else 4
            if torn(2 * t, b) and torn(2 * t + 1, b):
                continue
            p, q = dish(a, low, 8), dish(a, high, 8)
            mid = (low + high) / 2
            side = (dish(a + 1, mid) - dish(a - 1, mid)).normalized()
            zed = (q - p).normalized()
            out = side.cross(zed).normalized()
            frame = Matrix((side, out, zed)).transposed().to_4x4()
            frame.translation = (p + q) / 2
            w.block((2 * mid * math.sin(math.radians(step)) * 0.96, 16, (q - p).length), frame)
    for s in (8, 10):  # the bare ribs
        p, q = dish(s * step, 120, 25), dish(s * step, R, 8)
        w.block((10, 24, (q - p).length), along(p, q) @ move(0, 0, (q - p).length / 2))
    w.block((10, 10, 100), along(dish(150, R, 4), dish(180, R, 4)) @ move(0, 0, 75))


def hub(w):
    back = along(V + AIM * 6, V - AIM * 80)
    w.tube("slate", "armor", [(72, 0), (76, 12), (64, 46), (50, 86)], back, 8, 5, caps="machine")
    w.tube("orange", "calm", [(74, 8), (86, 11), (86, 20), (72, 24)], back, 8, 5)
    w.block((140, 140, 80), back @ move(0, 0, 40), "Cylinder")
    # The gear ring behind the bowl.
    w.tube("ochre", "calm", [(94, 24), (106, 26), (106, 38), (94, 40), (94, 24)], back, 12, 4)
    for i in range(48):
        w.box("slate", "steel", (9, 7, 11), back @ turn(i * 7.5) @ move(109, 0, 32), (1, 1), cut=0.0)
    for i in range(8):
        w.bar(
            "orange",
            "calm",
            back @ turn(i * 45 + 10) @ Vector((62, 0, 44)),
            back @ turn(i * 45 + 10) @ Vector((98, 0, 32)),
            7,
        )
    # Braces from the hub out to the trusses, and down to the axle.
    for i in range(12):
        a = i * 30 + 15
        w.bar(
            "orange",
            "calm",
            V - AIM * 78 + X * math.cos(math.radians(a)) * 40 + UP * math.sin(math.radians(a)) * 40,
            dish(a, 154, 46),
            8,
            cut=0.8,
        )
    for x in (-62, 62):
        for r, a in ((110, 270), (100, 90), (80, 200 if x < 0 else 340)):
            box_on(w, "orange", "calm", E + X * x, dish(a, r, 40) + X * x * 0.3, 14, 14, solid=False)
    # The receiver horn in the middle of the bowl.
    front = along(V + AIM * 4, V + AIM * 90)
    w.tube(
        "ochre",
        "calm",
        [(34, 0), (30, 10), (16, 22), (16, 40), (26, 66), (28, 70), (22, 70)],
        front,
        5,
        5,
        caps="machine",
    )
    w.tube("slate", "steel", [(44, 0), (46, 8), (34, 12)], front, 6, 5)


def feed(w):
    tip = V + AIM * 252
    for a in (48, 132, 228, 312):
        foot = dish(a, 208, -2)
        end = tip + (foot - tip).normalized() * 30
        w.truss("orange", foot, end, 17, 36, 3.6, "calm")
        long = (end - foot).length
        w.block((13, 13, long), along(foot, end) @ move(0, 0, long / 2))
        w.box("slate", "steel", (22, 22, 9), along(foot, end), (0.7, 0.7), cut=1)
    f = along(tip - AIM * 26, tip + AIM * 30)
    w.tube("bone", "armor", [(10, 0), (30, 6), (40, 20), (42, 30), (34, 34)], f, 8, 4, caps="machine")
    w.tube("ochre", "calm", [(34, 34), (30, 44), (16, 52)], f, 6, 4, caps="steel")
    w.tube("slate", "steel", [(42, 24), (47, 27), (47, 31), (42, 34)], f, 8, 4)
    w.block((86, 86, 50), f @ move(0, 0, 26), "Cylinder")
    for z in (-12, 32):
        round_rail(w, "ochre", 50 / M, z / M, f @ METER, gap=6)
        w.tube("slate", "steel", [(40, z - 1), (50, z - 1), (50, z), (40, z)], f, 12, 2)
    w.bar("slate", "steel", tip + AIM * 26, tip + AIM * 30 + Z * 44, 3.5)
    # Waveguide down one leg.
    w.pipe("slate", "plain", dish(312, 200, -12), tip + (dish(312, 208, -2) - tip) * 0.16 + Z * 10, 3, 2, 5)


def base(w):
    at = move(0, MID)
    w.tube(
        "slate",
        "concrete",
        [(186, -10), (183, 5), (180, 8), (150, 8), (146, 4), (70, 4), (66, 8), (20, 10)],
        at,
        20,
        4,
        caps=None,
    )
    w.tube("slate", "concrete", [(20, 10), (6, 12)], at, 4, 4, caps="machine")
    w.block((368, 368, 16), at @ move(0, 0, 0), "Cylinder")
    radius = math.hypot(SIDE, (BACK - FRONT) / 2)
    for r in (radius - 9, radius + 9):
        w.tube("slate", "steel", [(r - 3.5, 7), (r - 2.5, 13), (r + 2.5, 13), (r + 3.5, 7)], at, 24, 3)
    for i in range(40):
        w.box("slate", "steel", (34, 6, 3), at @ turn(i * 9) @ move(radius, 0, 9), cut=0.0)
    for i in range(20):  # warning paint round the edge
        w.box("ochre", "hazard", (5, 36, 6), at @ turn(i * 18 + 9) @ move(184, 0, 1), cut=0.8)


def bogie(w, x, y):
    heading = math.degrees(math.atan2(y - MID, x))
    f = move(x, y) @ turn(heading + 90)
    for dx in (-16, 16):
        for side in (-9, 9):
            w.tube(
                "slate",
                "steel",
                [(10, -3), (12, -2), (12, 2), (10, 3)],
                f @ move(dx, side, 22) @ turn(90, "X"),
                4,
                4,
                caps="machine",
            )
    w.armor("orange", (76, 38, 22), f @ move(0, 0, 38), (0.86, 0.86), holes=0, cut=1.2)
    w.box("ochre", "hazard", (60, 36, 6), f @ move(0, 0, 27), cut=1)
    for dx in (-30, 30):
        w.box("slate", "steel", (6, 26, 14), f @ move(dx, 0, 26), cut=1)
    w.block((60, 36, 52), f @ move(0, 0, 30))


def mount(w):
    for side in (-1, 1):
        x = side * SIDE
        for y in (FRONT, BACK):
            bogie(w, x, y)
            w.box("orange", "calm", (48, 36, 118), move(x, y, 106), (0.74, 0.82), cut=1.6)
            for z, k in ((72, 1.0), (118, 0.9)):  # splice plates and an access hatch
                w.box("orange", "armor", (52 * k, 40 * k, 12), move(x, y, z), (0.97, 0.97), cut=1.2)
            # floors: windows on the outer face and the two ends of each column
            for k in range(1, 24):
                z = 47 + k * 4.6
                if 66 < z < 78 or 112 < z < 124 or 136 < z < 151 or z > 158:
                    continue
                t = (z - 47) / 118
                hx, hy = 24 * (1 - 0.26 * t), 18 * (1 - 0.18 * t)
                strip(w, move(x + side * hx, y, z) @ turn(0 if side > 0 else 180), hy * 1.5, "orange")
                end = -1 if y == FRONT else 1
                strip(w, move(x, y + end * hy, z) @ turn(90 * end), hx * 1.4, "orange")
            out = x + side * 27
            w.box("slate", "steel", (9, 9, 0.8), move(out + side * 3, y - 10, 40.2), cut=0.0)
            person_door(w, move(out - side * 0.8, y - 10, 40.5) @ turn(0 if side > 0 else 180))
            thin_rail(w, "ochre", [(out + side * 7, y - 14, 40.6), (out + side * 7, y - 6, 40.6)], 4, 1)
            walk(w, "ochre", (out + side * 5, y + 30, 0), (out + side * 5, y - 6, 40.2), 1.6, 9)
            w.box("ochre", "hazard", (40, 34, 6), move(x, y, 143), (0.98, 0.98), cut=0.0)
            w.block((46, 36, 120), move(x, y, 106))
            w.box("slate", "steel", (48, 44, 9), move(x, y, 51), (0.9, 0.9), cut=1)
            w.box("slate", "steel", (44, 40, 8), move(x, y, 162), cut=1)
            for dx in (-16, 16):  # knee braces
                w.bar("orange", "calm", (x, y + dx * 0.9, 130), (x, y + (64 if y == FRONT else -64), 167), 7)
        # The deck beam and the A above it.
        box_on(w, "orange", "armor", (x, FRONT - 24, 177), (x, BACK + 24, 177), 34, 26, cut=1.8)
        top = Vector((x, E.y, E.z - 16))
        for y in (FRONT, BACK):
            box_on(w, "orange", "armor", (x, y, 186), top, 26, 28 if y == FRONT else 26, cut=1.8)
        box_on(w, "orange", "calm", (x, E.y, 186), top, 18, 18, solid=False)
        mid = [Vector((x, FRONT, 186)).lerp(top, 0.52), Vector((x, BACK, 186)).lerp(top, 0.52)]
        box_on(w, "orange", "calm", mid[0], mid[1], 12, 12, solid=False)
        for p, q in ((mid[0], (x, E.y, 188)), (mid[1], (x, E.y, 188))):
            w.bar("orange", "calm", p, q, 9)
        # The bearing on top.
        w.armor("bone", (46, 74, 44), move(x, E.y, E.z - 2), (0.8, 0.72), holes=0)
        w.tube(
            "slate",
            "machine",
            [(25, -4), (31, 0), (31, 46), (22, 52)],
            move(x - side * 22, E.y, E.z + 6) @ turn(90 * side, "Y"),
            8,
            4,
            caps="steel",
        )
        w.box("ochre", "hazard", (50, 78, 8), move(x, E.y, E.z - 25), cut=1)
        w.block((48, 74, 62), move(x, E.y, E.z + 2))
        # A gallery along the outside, with huts on it, railings and lamps.
        w.box("slate", "steel", (16, BACK - FRONT + 48, 1.4), move(x + side * 25, MID, 191), cut=0.0)
        thin_rail(w, "ochre", [(x + side * 33, FRONT - 24, 191.7), (x + side * 33, BACK + 24, 191.7)])
        thin_rail(w, "ochre", [(x + side * 17, FRONT - 24, 191.7), (x + side * 17, FRONT + 30, 191.7)], 8, 1)
        face = turn(0 if side > 0 else 180)
        for y, floors in ((-30, 2), (8, 1), (116, 2), (BACK - 4, 3)):
            cabin_box(w, "bone", move(x + side * 22, y, 191.7) @ face, 16, floors)
        for y in (FRONT - 18, 36, 92, BACK + 18):
            lantern(w, x + side * 31, y, 191.7, 180 if side > 0 else 0)
        # Rows of windows in the deck beam.
        strip(w, move(x + side * 17, MID, 180) @ face, BACK - FRONT + 30, "orange", 13)
        strip(w, move(x + side * 17, MID, 173) @ face, BACK - FRONT + 30, "orange", 13)
    # Cross girders, high enough to drive under.
    for y in (FRONT, BACK):
        box_on(w, "orange", "armor", (-SIDE, y, 176), (SIDE, y, 176), 22, 22, cut=1.5)
    for y in (FRONT, BACK):
        end = -1 if y == FRONT else 1
        strip(w, move(0, y + end * 11, 176) @ turn(90 * end), 2 * SIDE - 40, "orange", 13)
        thin_rail(w, "ochre", [(-SIDE + 16, y + end * 10, 187), (SIDE - 16, y + end * 10, 187)])
    for p, q in (
        ((-SIDE, BACK, 180), (0, BACK, 222)),
        ((SIDE, BACK, 180), (0, BACK, 222)),
        ((-SIDE, BACK, 228), (SIDE, BACK, 228)),
    ):
        w.bar("orange", "calm", p, q, 9, 9, cut=0.8)
    w.pipe("slate", "plain", (-SIDE, FRONT + 24, 160), (SIDE, FRONT + 24, 160), 4.5, 2, 5)


def drive(w):
    """The elevation axle, the toothed wheels below it and the counterweights."""
    w.tube(
        "slate",
        "armor",
        [(19, -108), (19, -36), (24, -30), (24, 30), (19, 36), (19, 108)],
        move(0, E.y, E.z) @ turn(90, "Y"),
        6,
        4,
    )
    for x in (-58, 58):
        w.tube(
            "orange",
            "calm",
            [(30, -10), (34, -6), (34, 6), (30, 10)],
            move(x, E.y, E.z) @ turn(90, "Y"),
            6,
            4,
            caps="machine",
        )
        rad = 128
        at = lambda d, r, x=x: E + Vector((x, math.cos(math.radians(d)) * r, math.sin(math.radians(d)) * r))
        angles = [-128 + i * 9 for i in range(15)]  # from under the bowl to behind the axle
        for i, (a, b) in enumerate(zip(angles, angles[1:])):
            w.bar("ochre", "calm", at(a, rad), at(b, rad), 18, 18, cut=1.2)
            w.bar("orange", "calm", at(a, rad - 22), at(b, rad - 22), 7, 7)
            w.bar("orange", "calm", at(a, rad - 22), at(b, rad - 6), 5)
            for k in (0.25, 0.75):
                m = a + (b - a) * k
                w.box(
                    "slate",
                    "steel",
                    (13, 10, 9),
                    Matrix.Translation(at(m, rad + 11)) @ turn(m - 90, "X"),
                    (0.8, 0.6),
                    cut=0.0,
                )
            if i % 3 == 0:
                p, q = at(a, rad + 4), at(b + 18 if i < 12 else b, rad + 4)
        for d in (-128, -92, -56, -2):
            box_on(w, "orange", "calm", at(d, 16), at(d, rad - 4), 11, 11, solid=False)
        for a, b in ((-128, -88), (-88, -45), (-45, -2)):
            p, q = at(a, rad - 4), at(b, rad - 4)
            w.block((14, 24, (q - p).length), along(p, q) @ move(0, 0, (q - p).length / 2))
        # Pinion and motor on a shelf.
        w.tube("ochre", "steel", [(13, -9), (13, 9)], move(x, E.y + 38, 172) @ turn(90, "Y"), 5, 4, caps="machine")
        w.armor("bone", (28, 38, 24), move(x + (30 if x > 0 else -30), E.y + 38, 176), (0.85, 0.85), holes=0)
        box_on(w, "orange", "calm", (x * 2.28, E.y + 38, 164), (x * 0.7, E.y + 38, 160), 16, 9, solid=False)
        # Counterweights on their arms.
        weight = Vector((x * 1.18, 208, 282))
        w.truss("orange", E + Vector((x, 8, 4)), weight, 24, 36, 4.4, "calm")
        w.bar("orange", "calm", E + Vector((x, 24, -104)), weight + Vector((0, -10, -20)), 11, 11, cut=1)
        f = move(*weight) @ turn(-8, "X")
        w.armor("slate", (58, 62, 84), f, (0.88, 0.86), holes=0)
        for z in (-28, 0, 28):
            w.box("ochre", "hazard", (64, 68, 6), f @ move(0, 0, z), (0.99, 0.99), cut=1)
        w.block((64, 68, 88), f)
    w.pipe("orange", "plain", (-69, 208, 250), (69, 208, 250), 8, 2, 5)


def stairs(w):
    """A sloped brace up the back with a stair on it, a stair tower, and the drive house under them."""
    a, b = Vector((-90, 192, 6)), Vector((84, 192, 182))
    w.bar("orange", "calm", a, b, 8, 14, cut=0.0)
    for y in (-13, 13):
        w.bar("orange", "calm", a + Vector((0, y, 0)), b + Vector((0, y, 0)), 2.5, 2.5)
    walk(w, "ochre", a + Vector((0, 11, 5)), b + Vector((0, 11, 5)), 1.6, 9)
    w.box("slate", "steel", (46, 32, 2), move(101, 190, 185.5))
    thin_rail(w, "ochre", [(79, 205, 186.5), (123, 205, 186.5), (123, 175, 186.5), (79, 175, 186.5)])
    w.bar("orange", "calm", (114, 196, -8), (114, 196, 182), 9, 9)
    w.bar("orange", "calm", (-6, 196, -8), (-6, 196, 88), 8, 8)
    zigzag(w, "ochre", move(114, 208, 0), 186, 16, 18.6)
    # The drive house under the brace, stepped with it. It shuts the back, so no narrow slot is left under it.
    for x, wide, high in ((-66, 58, 26), (-6, 62, 82), (60, 70, 138)):
        w.box("slate", "machine", (wide - 6, 24, high), move(x, 190, high / 2 - 8), cut=0.0)
        w.box("bone", "calm", (wide - 2, 30, high - 12), move(x, 190, (high - 12) / 2 - 4), cut=0.0)
        w.box("orange", "calm", (wide, 34, 3), move(x, 190, high - 8), cut=0.0)
        for k in range(int((high - 14) / 4.1)):
            strip(w, move(x, 205, 3 + k * 4.1) @ turn(90), wide - 8, "slate")
        thin_rail(w, "ochre", [(x - wide / 2, 207, high - 6.5), (x + wide / 2, 207, high - 6.5)])
        w.block((wide, 34, high + 6), move(x, 190, high / 2 - 7))
    person_door(w, move(-40, 205.2, 0) @ turn(90))
    long = (b - a).length
    w.block((8, 30, long), along(a, b) @ move(0, 0, long / 2))
    w.block((46, 32, 8), move(101, 190, 184))
    w.block((10, 10, 188), move(114, 196, 90))


def cabin(w):
    """The control building under the lower rim, which also shuts that low corner: a floor every 4.1 studs."""
    w.box("slate", "concrete", (206, 76, 6), move(0, -112, -1), cut=0.0)
    w.box("bone", "shell", (188, 62, 53), move(0, -110, 28.5), cut=0.0)
    for k in range(12):
        z = 4.6 + k * 4.1
        for x in (-64, 0, 64):
            strip(w, move(x, -141, z) @ turn(-90), 56, "slate")
        for side in (-1, 1):
            strip(w, move(side * 94, -110, z) @ turn(0 if side > 0 else 180), 52, "slate")
    for i in range(25):  # piers between the windows
        x, thick = -96 + i * 8, 3 if i % 8 == 0 else 1.6
        w.box(
            "orange" if i % 8 == 0 else "bone",
            "calm",
            (thick, 1.4, 53),
            move(x, -141.8 - (thick > 2), 28.5),
            bare="btn",
        )
    for side in (-1, 1):
        for i in range(8):
            w.box(
                "bone",
                "calm",
                (1.4, 1.6, 53),
                move(side * 94.8, -136 + i * 7.5, 28.5),
                bare="bt" + ("w" if side > 0 else "e"),
            )
    w.box("orange", "calm", (194, 68, 2.4), move(0, -110, 56), cut=0.0)
    thin_rail(w, "ochre", [(-97, -144, 57.2), (97, -144, 57.2), (97, -76, 57.2), (-97, -76, 57.2), (-97, -144, 57.2)])
    for x, long, floors in ((-52, 18, 2), (30, 24, 1), (70, 14, 2)):
        cabin_box(w, "bone", move(x, -122, 57.2) @ turn(-90), long, floors)
    for x in (-90, -20, 92):
        lantern(w, x, -142, 57.2, 90)
    w.rod("slate", (-80, -100, 57), (-80, -100, 98), 1.0)
    person_door(w, move(-70, -141.6, 0) @ turn(-90))
    person_door(w, move(48, -141.6, 0) @ turn(-90))
    zigzag(w, "ochre", move(108, -126, 0) @ turn(90), 57, 16)
    for side in (-1, 1):
        w.pipe("orange", "plain", (side * 60, -100, 54), (side * 100, -70, 120), 5, 2, 5)
    w.block((192, 66, 62), move(0, -110, 26))


def life(w):
    """What shows its size: trucks, containers, huts and lamps at its foot, beside the ways."""
    for i, (x, y, t, high) in enumerate(
        (
            (212, 30, 90, 3),
            (212, 48, 90, 2),
            (232, 40, 90, 1),
            (-235, 120, 78, 2),
            (-222, 135, 78, 1),
            (170, -140, 40, 1),
        )
    ):
        for k in range(high):
            box_of_goods(w, ("orange", "bone", "ochre", "slate")[(i + k) % 4], move(x, y, k * 3.0) @ turn(t))
    for x, y, t in (
        (120, -168, 8),
        (131, -166, 12),
        (-30, -160, 0),
        (-19, -161, 3),
        (195, 95, 70),
        (-205, 90, 100),
        (40, 230, 20),
    ):
        vehicle(w, ("orange", "bone", "ochre", "slate")[int(x) % 4], move(x, y) @ turn(t))
    cabin_box(w, "orange", move(226, -30, 0) @ turn(180), 20, 2)
    cabin_box(w, "ochre", move(20, 238, 0) @ turn(90), 18, 2)
    for i, (x, y, t, high) in enumerate(
        ((-58, -186, 4, 2), (-42, -186, 4, 3), (-42, -182, 4, 1), (44, -190, -6, 2), (60, -192, -6, 1))
    ):
        for k in range(high):
            box_of_goods(w, ("ochre", "slate", "bone")[(i + k) % 3], move(x, y, k * 3.0) @ turn(t))
    for x in (-8, 10, 88, 102):
        vehicle(w, "ochre" if x % 4 else "slate", move(x, -184) @ turn(84))
    for x, y in (
        (-95, -165),
        (-45, -165),
        (5, -165),
        (55, -165),
        (105, -165),
        (196, -55),
        (198, 10),
        (195, 68),
        (-200, 65),
        (-210, 150),
        (70, 222),
        (-40, 222),
    ):
        lantern(w, x, y, 0, math.degrees(math.atan2(MID - y, -x)))


def fallen(w):
    """Three panels off the bowl, on the ground."""

    def panel(frame, big, solid=True):
        paint = "bone"
        grid = [
            [
                frame
                @ Vector(
                    (
                        (i / 4 - 0.5) * (big * 0.62 + big * 0.38 * j / 4),
                        (j / 4 - 0.5) * big * 1.15,
                        (36 if solid else 8) * (i / 4 - 0.5) ** 2 + (21 if solid and (i, j) == (0, 4) else 0),
                    )
                )
                for j in range(5)
            ]
            for i in range(5)
        ]
        w.surface(paint, "patched", grid, (2, 2), lambda i, j: not (i == 3 and j == 3), "calm")
        for i in (0, 2, 4):
            for j in range(4):
                w.bar("orange", "calm", Vector(grid[i][j]) - Z * 3, Vector(grid[i][j + 1]) - Z * 3, 5 if solid else 4)
        for j in (0, 2, 4):
            for i in range(4):
                w.bar("orange", "calm", Vector(grid[i][j]) - Z * 3, Vector(grid[i + 1][j]) - Z * 3, 5)
        if solid:
            w.block((big * 0.8, big * 1.1, 12), frame @ move(0, 0, 3))

    panel(move(-145, -100, 25) @ turn(-30) @ turn(36, "Y"), 96)
    panel(move(-182, 36, 6) @ turn(14) @ turn(2, "X"), 92, solid=False)  # flat enough to drive over
    panel(move(-84, -172, 9) @ turn(74) @ turn(-5, "Y"), 66, solid=False)
    for p, q in (
        ((-196, -60, 4), (-140, -168, 12)),
        ((-40, -215, 5), (-125, -185, 10)),
        ((175, -95, 3), (120, -175, 6)),
    ):
        m = (Vector(p) + Vector(q)) / 2 + Vector((11, 7, 8))
        w.bar("orange", "rust", p, m, 7, 7)
        w.bar("orange", "rust", m, q, 7, 7)


def landmark():
    w = Wreck("GreatDish", seed=31, base=Matrix(), span=34)
    w.trim = 0.0
    base(w)
    mount(w)
    drive(w)
    hub(w)
    bowl(w)
    feed(w)
    w.span = 14
    stairs(w)
    cabin(w)
    fallen(w)
    life(w)
    for x, y in ((250, -120), (-265, 40), (245, 190), (-60, 285), (60, -265)):
        w.spot(x, y)
    return w
