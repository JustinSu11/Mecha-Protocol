"""Glacier Tread: the Colossus track. A nuclear icebreaker on belts: a riveted black hull with a red waterline, an
armored casing, its bow over a drum of ice picks, and the reactor glowing blue behind the frames where a hull plate is gone."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.kit import Part, box, frame, inset
from kit.panel import pad
from kit.track import belt, sprocket, wheel
from kit.weapon import left, right, top

GRADE = "Colossus"
GLOW = "#6fe3ff"
#         hull black, deck house cream, red lead, belt steel, ice-scoured steel
COLORS = ("#2e383b", "#c4bba3", "#8f3524", "#1c1f22", "#93a0a3")

# The hull at stations along it: y, half width at the deck, height of the deck, half width at the keel, height of the keel. The
# sides hang down over the upper run of the belts, which end at x = 6.
HULL = [(-23.5, 5.6, 6.2, 5.2, 0.6), (-21, 6.25, 5.8, 6.1, -0.9), (-10, 6.45, 5.5, 6.25, -1.7), (3.5, 6.45, 5.7, 6.25, -1.7), (7.5, 6.35, 6.1, 6.1, -0.9), (10.5, 6.0, 6.6, 5.4, 0.7), (14, 5.2, 7.2, 3.7, 1.75), (17.5, 3.9, 7.9, 2.0, 2.6), (20.6, 2.4, 8.5, 0.8, 3.9), (22.5, 1.1, 8.9, 0.25, 5.6), (23.4, 0.3, 9.1, 0.12, 7.0)]


def station(y):
    for a, b in zip(HULL, HULL[1:]):
        if y <= b[0]:
            t = max((y - a[0]) / (b[0] - a[0]), 0)
            return [u + (v - u) * t for u, v in zip(a, b)]
    return list(HULL[-1])


def skin(y, t, s=1, out=0.0):
    """A point on the side of the hull: t goes from the keel (0) to the deck (1). The side leans out, then stands up."""
    _, b, d, k, z = station(y)
    x = k + (b - k) * min(t / 0.72, 1) + out
    return Vector((s * max(x, 0.02), y, z + (d - z) * t))


def strake(p, channel, y0, y1, t0, t1, s, thick, out, torn=0.0):
    """One plate of the hull, bent along it. `torn` curls its front end outward."""
    n = max(int((y1 - y0) / 1.1), 2)
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    mid = [(skin(y, t0, s, out) + skin(y, t1, s, out)) / 2 for y in ys]
    wide = [skin(y, t1, s, out) - skin(y, t0, s, out) for y in ys]
    widths = [w.length * 0.985 for w in wide]
    if torn:
        mid[-1] += Vector((s * torn, -0.5, 0.2))
        mid[-2] += Vector((s * torn * 0.35, 0, 0))
        widths[-1] *= 0.35
        widths[-2] *= 0.75
    p.bent(channel, mid, widths, thick, wide)


def seam(p, y0, y1, t, s, out, spacing=0.85, r=0.095):
    for i in range(int((y1 - y0) / spacing)):
        y = y0 + spacing * (i + 0.5)
        spot = skin(y, t, s, out)
        p.rivet(frame(spot, (0, s, 0), (0, 0, 1)), 0, 0, 0, r)


def porthole(p, place, x, y, z, r=0.42):
    c = place @ Matrix.Translation((x, y, z))
    p.turned("Detail", c @ Vector((0, 0, -0.05)), c @ Vector((0, 0, 0.22)), [(0, r * 1.35), (0.7, r * 1.35), (1, r * 1.15), (1, r * 0.85), (0.4, r * 0.8)], 16)
    p.turned("Hardware", c @ Vector((0, 0, -0.05)), c @ Vector((0, 0, 0.08)), [(0, r * 0.85), (1, r * 0.85)], 16)


def build():
    p = Part("ColossusTrack", (14, 48, 20), seed=808)
    sy, sz, sr = -17.2, -4.3, 4.2
    iy, iz, ir = 5.0, -5.2, 3.2
    roads = [(-12.0 + i * 4.35, -6.75, 2.15) for i in range(4)]

    with p.group("Two belts of steel links"):
        for s in (1, -1):
            belt(p, s * 3.9, 4.1, [(sy, sz, sr), (iy, iz, ir), *roads], 1.45, cleat=0.55)

    with p.group("Drive sprockets, road wheels and idlers"):
        for s in (1, -1):
            sprocket(p, s * 3.9, 4.1, sy, sz, sr, 18)
            for y, z, r in roads:
                wheel(p, s * 3.9, 3.5, y, z, r)
            wheel(p, s * 3.9, 3.7, iy, iz, ir, bolts=10)

    with p.group("Spine with axles and suspension"):
        keel = [(-20.0, -5.6), (-16, -7.0), (6.0, -7.0), (8.0, -5.0), (8.6, 0.4), (6, 1.8), (-20, 1.8), (-21.4, 0)]
        p.slab("Primary", right(-1.75), keel, 3.5, 0.35, both=True)
        for y, z, r in [(sy, sz, sr), (iy, iz, ir), *roads]:
            p.turned("Hardware", (-5.6, y, z), (5.6, y, z), [(0, 0.55), (0.3, 0.55), (0.32, 0.95), (0.68, 0.95), (0.7, 0.55), (1, 0.55)], 12)
        # The arms sit in the gap between the upper and the lower run of each belt.
        for s, side in ((1, right), (-1, left)):
            for y, z, r in roads:
                p.piston((s * 2.05, y - 2.6, -2.2), (s * 2.05, y - 0.3, z + 0.7), 0.42)
            for y in (-13.4, -8.6, -3.8, 1.0):
                p.turned("Hardware", (s * 1.7, y, -2.7), (s * 5.7, y, -2.7), [(0, 0.6), (0.2, 0.45), (0.22, 0.85), (0.92, 0.85), (1, 0.4)], 14)

    with p.group("Inner hull with its frames"):
        rings = []
        for y, *_ in HULL:
            # Between the belts and the deck it is solid. Lower down there are only frames behind the plates.
            _, b, d, k, z = station(y)
            low, slope = max(z, 1.25), 0.72
            t = (low - z) / (d - z)
            a = [skin(y, max(v, t), 1, -0.12) for v in (t, (t + slope) / 2, slope, 1)]
            rings.append([tuple(v) for v in a] + [(-v.x, v.y, v.z) for v in reversed(a)])
        p.loft("Primary", Matrix.Identity(4), rings)
        for s in (1, -1):
            for i in range(19):
                y = -22.0 + i * 1.75
                ys = [skin(y, t, s, -0.08) for t in (0.03, 0.35, 0.72, 0.98)]
                p.bent("Primary", ys, [0.36] * 4, 0.3, (0, 1, 0))

    with p.group("Riveted hull plates, red below the waterline, one left out on each side"):
        cuts = [-23.3, -19.4, -14.6, -9.4, -4.2, 3.2, 7.6, 11.6, 15.6, 19.4, 22.9]
        for s in (1, -1):
            for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
                p_out = 0.02 if i % 2 else 0.1
                gone = i == 4
                strake(p, "Accent", a + 0.06, b - 0.06, 0.0, 0.33, s, 0.3, p_out, 0.0)
                seam(p, a + 0.2, b - 0.2, 0.29, s, p_out + 0.13)
                if gone:
                    continue
                strake(p, "Primary", a + 0.06, b - 0.06, 0.345, 0.71, s, 0.34, p_out + 0.04, 0.3 if i == 3 else 0.0)
                seam(p, a + 0.2, b - (1.6 if i == 3 else 0.2), 0.39, s, p_out + 0.2)
                seam(p, a + 0.2, b - (1.6 if i == 3 else 0.2), 0.67, s, p_out + 0.2)
            for a, b in ((-23.3, -14.6), (-14.6, -4.2), (-4.2, 3.2), (3.2, 11.6), (11.6, 22.9)):
                strake(p, "Primary", a + 0.05, b - 0.05, 0.725, 1.0, s, 0.3, 0.03)
            # The ice belt: a thick rubbing strip at the waterline.
            strake(p, "Detail", -23.2, 22.6, 0.315, 0.365, s, 0.3, 0.16)
            # What the ice did to the paint: long scars along the bow and the waterline.
            for _ in range(20):
                y, t = p.random.uniform(-21, 20), p.random.choice((0.08, 0.13, 0.19, 0.24, 0.45, 0.53, 0.6)) + p.random.uniform(-0.02, 0.02)
                long, drop = p.random.uniform(0.9, 2.6), p.random.uniform(-0.05, 0.05)
                if -5.6 < y < 3.4 and t > 0.3:
                    continue
                n = 3
                p.bent("Detail", [skin(y + long * i / n, t + drop * i / n, s, 0.2 if t < 0.33 else 0.24) for i in range(n + 1)], [0.03, 0.12, 0.1, 0.02], 0.16, (0, 0, 1), 0.02)
            for y, t in ((-17.4, 0.53), (5.6, 0.15)) if s > 0 else ((-12.0, 0.17), (6.0, 0.55)):
                p.patch("Accent" if t > 0.3 else "Primary", frame(skin(y, t, s, 0.24), (0, s, 0), (0, 0, 1)), 0, 0, 2.0, 1.4, 0.12, welded=True)

    with p.group("Two reactor cylinders"):
        for s in (1, -1):
            x = s * 5.35
            p.caged_glow((x, -3.9, 2.2), (x, 2.9, 2.2), 1.45, 16)
            for y in (-3.8, -1.6, 0.6, 2.8):
                p.turned("Secondary", (x, y - 0.26, 2.2), (x, y + 0.26, 2.2), [(0, 1.3), (0.2, 1.52), (0.8, 1.52), (1, 1.3)], 28)

    with p.group("Ice knife and cream bulwark"):
        stem = [Vector((0, y, station(y)[4] - 0.15)) for y in (10.5, 14, 17.5, 20.6, 22.5)] + [Vector((0, 23.4, 7.0)), Vector((0, 23.6, 9.2))]
        p.bent("Detail", stem, [1.5, 1.4, 1.2, 1.0, 0.85, 0.75, 0.7], 0.7, (1, 0, 0), 0.2)
        for s in (1, -1):
            n = 14
            ys = [8.6 + (23.2 - 8.6) * i / n for i in range(n + 1)]
            rise = lambda y: 0.3 + 0.45 * min((y - 8.6) / 5, 1)
            base = [skin(y, 1, s, 0.0) for y in ys]
            p.bent("Secondary", [v + Vector((0, 0, rise(v.y) / 2)) for v in base], [rise(y) + 0.3 for y in ys], 0.32, (0, 0, 1))
            p.horn("Detail", [v + Vector((0, 0, rise(v.y) + 0.06)) for v in base[::2]], [0.13], 6)
            for y in (10.6, 12.8, 15.0, 17.2, 19.4):
                spot = skin(y, 1, s, 0.0) + Vector((0, 0, 0.55))
                p.bent("Detail", [spot + Vector((-s * 0.1, 0, 0.55)), spot + Vector((-s * 0.9, 0, -0.6))], [0.24, 0.24], 0.2, (0, 1, 0))
            # Draft marks.
            for k in range(7):
                y = 21.9 - k * 0.62
                spot = skin(y, 0.47, s, 0.24)
                ahead = (skin(y + 0.2, 0.47, s, 0.24) - spot).normalized()
                p.slab("Secondary", frame(spot, ahead * s, (0, 0, 1)), box(-0.1, -0.05 - 0.07 * (k % 2), 0.1, 0.2, 0.02), 0.1, 0.02)

    with p.group("Anchors in their pockets"):
        for s in (1, -1):
            y = 15.6
            c = skin(y, 0.66, s, 0.22)
            ahead = (skin(y + 0.6, 0.66, s, 0.22) - skin(y - 0.6, 0.66, s, 0.22)).normalized()
            up = (skin(y, 0.95, s, 0.2) - skin(y, 0.35, s, 0.2)).normalized()
            m = frame(c, ahead * s, up)
            rim = [(-0.85, -1.15), (0.45, -1.15), (0.95, -0.5), (0.95, 0.9), (0.5, 1.25), (-0.45, 1.25), (-0.95, 0.8), (-0.95, -0.6)]
            p.slab("Hardware", m @ Matrix.Translation((0, 0, -0.1)), rim, 0.2, 0.05)
            p.band("Detail", m, rim, -0.1, 0.18, -0.05, 0.32)
            p.turned("Detail", m @ Vector((0, 0.95, 0.2)), m @ Vector((0, -0.75, 0.42)), [(0, 0.2), (0.1, 0.27), (0.2, 0.17), (0.8, 0.2), (1, 0.32)], 10)
            for k in (1, -1):
                p.horn("Detail", [m @ Vector((0, -0.78, 0.42)), m @ Vector((k * 0.65, -0.75, 0.5)), m @ Vector((k * 0.8, 0.1, 0.55))], [0.27, 0.24, 0.05], 8, 0.6)

    with p.group("Drum with 60 ice picks"):
        dy, dz, dr = 15.7, -4.35, 3.5
        p.turned("Primary", (-5.0, dy, dz), (5.0, dy, dz), [(0, dr * 0.9), (0.02, dr), (0.98, dr), (1, dr * 0.9)], 40)
        for s in (1, -1):
            p.turned("Accent", (s * 4.75, dy, dz), (s * 5.25, dy, dz), [(0, 3.95), (0.6, 3.95), (1, 3.7), (1, 2.3), (0.7, 2.2), (0.7, 0.1)], 40)
            face = frame((s * 5.1, dy, dz), (0, s, 0), (0, 0, 1))
            for i in range(12):
                p.rivet(face, math.cos(math.tau * i / 12) * 3.0, math.sin(math.tau * i / 12) * 3.0, 0.1, 0.2, plain=True)
        for row in range(6):
            for i in range(10):
                x = -4.0 + row * 1.6
                a = math.tau * (i / 10 + abs(row - 2.5) * 0.045)
                out, ahead = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
                c = Vector((x, dy, dz)) + out * (dr - 0.1)
                p.slab("Primary", frame(c, (-1, 0, 0), ahead), [(-0.62, -0.95), (0.62, -0.95), (0.5, 0.6), (-0.5, 0.6)], 0.8, 0.16)
                root = c + out * 0.5 - ahead * 0.35
                p.horn("Secondary", [root, root + out * 0.75 + ahead * 0.08, root + out * 1.35 + ahead * 0.42, root + out * 1.68 + ahead * 0.95], [0.66, 0.56, 0.34, 0.04], 6, 0.75, (1, 0, 0))

    with p.group("Drum arms and rams"):
        for s, side in ((1, right), (-1, left)):
            arm = [(8.9, -0.9), (11.0, -1.5), (13.4, -4.0), (14.0, -5.9), (16.6, -6.3), (17.9, -4.6), (17.3, -2.4), (14.6, 0.5), (11.0, 2.0), (8.9, 2.0)]
            shape = arm if s > 0 else [(-a, b) for a, b in reversed(arm)]
            p.slab("Primary", side(s * 5.45), p.chipped(shape, 2, 0.9), 0.95, 0.24)
            p.band("Accent", side(s * 5.45), shape, 0.3, 0.62, 0.95, 0.15)
            p.turned("Hardware", (s * 5.0, dy, dz), (s * 6.95, dy, dz), [(0, 1.3), (0.72, 1.3), (0.76, 1.1), (0.88, 1.1), (0.92, 0.85), (1, 0.7)], 24)
            hub = frame((s * 6.35, dy, dz), (0, s, 0), (0, 0, 1))
            for i in range(6):
                p.bolt(hub, math.cos(math.tau * i / 6) * 0.98, math.sin(math.tau * i / 6) * 0.98, 0.1, 0.12)
            p.piston((s * 6.3, 11.2, 1.4), (s * 6.45, 14.9, -2.0), 0.48)
            p.hose([(s * 5.6, 9.4, 0.4), (s * 6.7, 11.0, -0.8), (s * 6.6, 13.2, -3.0)], 0.18)

    with p.group("Turntable mount"):
        p.turned("Hardware", (0, 0, 5.0), (0, 0, 8.7), [(0, 5.2), (0.1, 5.2), (0.14, 4.6), (0.3, 4.6), (0.34, 4.9), (0.46, 4.9), (0.5, 4.5), (0.62, 4.5), (0.66, 4.9), (0.9, 4.9), (1, 4.6)], 40)
        pad(p, on(TOP, 9.93), 5.0, 1.8)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            place = frame((0, 0, 5.5), (math.cos(a), math.sin(a), 0), (0, 0, 1)) @ Matrix.Translation((0, 0, -0.25))
            p.slab("Secondary", place, [(4.4, 0), (6.1, 0), (6.1, 0.5), (5.2, 3.0), (4.4, 3.0)], 0.5, 0.1, both=True)

    with p.group("Armored reactor casing and stacks"):
        # Sloped like a casemate, with a cap of thick slabs and the radiators in between.
        p.loft("Secondary", Matrix.Identity(4), [[(-5.5, -21.2, 5.3), (5.5, -21.2, 5.3), (5.5, -8.6, 5.3), (4.2, -6.6, 5.3), (-4.2, -6.6, 5.3), (-5.5, -8.6, 5.3)], [(-5.5, -21.2, 6.2), (5.5, -21.2, 6.2), (5.5, -8.6, 6.2), (4.2, -6.6, 6.2), (-4.2, -6.6, 6.2), (-5.5, -8.6, 6.2)], [(-3.7, -20.2, 8.7), (3.7, -20.2, 8.7), (3.7, -9.6, 8.7), (3.0, -8.4, 8.7), (-3.0, -8.4, 8.7), (-3.7, -9.6, 8.7)]])
        for a, b in ((-20.0, -16.4), (-12.4, -8.7)):
            p.armor("Primary", top(8.6, (a + b) / 2), p.chipped(box(-3.5, (a - b) / 2, 3.5, (b - a) / 2, 0.85), 0), 0.75, layer=None)
        p.fins("Hardware", top(8.6, -14.4), 6.4, 1.1, 3.6, 9, 0.2)
        for s in (1, -1):
            # The slope as a plane: u forward on the right side, v up along it.
            up = Vector((-s * 1.8, 0, 2.5)).normalized()
            m = frame((s * 4.6, -14.6, 7.45), (0, s, 0), up)
            for k, y in enumerate((-4.4, -0.1, 4.2)):
                plate = box(y - 1.9, -1.25, y + 1.9, 1.2, 0.5)
                plate = plate if s > 0 else [(-a, b) for a, b in reversed(plate)]
                p.slab("Secondary", m, p.chipped(plate, 1), 0.42, 0.14)
                p.rivets(m, inset(plate, 0.28), 0.42, 1.3)
                if k == 1:
                    p.vent(m @ Matrix.Translation((s * y, 0, 0.42)), 2.6, 1.6, 4)
                    continue
                porthole(p, m, s * y, 0, 0.42, 0.62)
                for i in range(6):
                    p.rivet(m, s * y + math.cos(math.tau * i / 6) * 0.98, math.sin(math.tau * i / 6) * 0.98, 0.42, 0.099)
            # A slit to look through, under a thick brow.
            p.turned("Accent", (s * 2.5, -21.9, 5.6), (s * 2.5, -22.6, 9.78), [(0, 1.15), (0.7, 1.0), (0.72, 1.15), (0.82, 1.15), (0.84, 0.98), (1, 0.98), (1, 0.72), (0.9, 0.68), (0.9, 0.05)], 20)
            for k in range(3):
                a, b = Vector((s * 2.5, -21.9, 5.6)), Vector((s * 2.5, -22.6, 9.78))
                p.turned("Hardware", a.lerp(b, 0.2 + k * 0.15), a.lerp(b, 0.26 + k * 0.15), [(0, 1.1), (0.2, 1.22), (0.8, 1.22), (1, 1.1)], 14)
        slope = frame((0, -7.55, 7.4), (-1, 0, 0), Vector((0, -1.8, 2.5)))
        p.slab("Hardware", slope, box(-2.6, -0.35, 2.6, 0.35, 0.1), 0.2, 0.05)
        p.slab("Primary", slope, box(-3.0, 0.35, 3.0, 0.95, 0.2), 0.75, 0.18)

    with p.group("Windlass, anchor chain and bollards"):
        p.slab("Hardware", top(6.3, 10.6), box(-2.6, -1.5, 2.6, 1.5, 0.4), 0.7, 0.15)
        p.turned("Accent", (-2.6, 10.6, 7.8), (2.6, 10.6, 7.8), [(0, 0.7), (0.1, 0.9), (0.2, 0.9), (0.24, 0.5), (0.4, 0.5), (0.42, 0.95), (0.58, 0.95), (0.6, 0.5), (0.76, 0.5), (0.8, 1.0), (0.9, 1.0), (1, 0.8)], 24)
        for s in (1, -1):
            a, b = Vector((s * 1.7, 11.2, 8.2)), Vector((s * 2.3, 16.0, 8.2))
            n = 9
            for i in range(n):
                c = a.lerp(b, i / (n - 1)) - Vector((0, 0, math.sin(math.pi * i / (n - 1)) * 0.45))
                ahead = (b - a).normalized()
                flat = Vector((1, 0, 0)) if i % 2 else Vector((0, 0, 1))
                p.loop("Detail", [c + ahead * math.cos(t) * 0.42 + flat * math.sin(t) * 0.26 for t in [math.tau * k / 10 for k in range(10)]], 0.09, 5)
            for y in (-5.0, 6.6):
                for d in (-0.5, 0.5):
                    p.turned("Hardware", (s * 5.5, y + d, 5.3), (s * 5.5, y + d, 6.8), [(0, 0.42), (0.1, 0.3), (0.7, 0.3), (0.78, 0.42), (0.95, 0.42), (1, 0.3)], 14)
    return p
