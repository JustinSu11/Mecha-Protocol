"""Salvage blade, "Table Saw": three circular saws in a row on a salvaged roof beam, driven by an open electric motor. y forward, z up. Mount at y = -22

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Salvage"
PAINTS = {
    "Primary": "#1f8f55",
    "Secondary": "#c98d4a",
    "Accent": "#f0660f",
    "Hardware": "#17191b",
    "Detail": "#c6ccd1",
    "Copper": "#b4561c",
    "Red": "#cc2a1e",
    "Gold": "#f4bc24",
    "Ivory": "#efe7cf",
    "Foam": "#59636d",
}
MESHES = {
    "Detail.HaloA": [("saw0", ("Accent", "Detail", "Foam", "Gold", "Hardware", "Ivory"))],
    "Detail.HaloB": [("saw1", ("Accent", "Detail", "Foam", "Gold", "Hardware", "Ivory"))],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Hardware", "Copper", "Foam"))],
    "Accent": [("*", ("Gold", "Accent", "Red"))],
    "Primary": [("*", ("Detail", "Primary", "Ivory", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.176, 22.004, 6.004)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    hue_ = np.array([(0.2, 0.105, 0.1), (0.42, 0.13, 0.105), (0.72, 0.22, 0.11), (1, 0.45, 0.15), (1, 0.75, 0.5)])
    pick_ = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(hue_)), hue_[:, i]) for i in range(3)], 1)
    x, y, z = points.T
    # The hot middle of the motor: a bright ring around the hub with dark gaps that point out.
    out, turn = np.hypot(y + 14.6, z), np.arctan2(z, y + 14.6)
    heat = np.interp(out, [0, 1.3, 2.1, 3.0, 3.7], [0.7, 1.0, 0.8, 0.45, 0.15]) + 0.24 * np.sin(turn * 10 + out * 1.7)
    base = pick_(np.clip(heat, 0, 1))
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    b = Remake("SalvageBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def ccw(pts):
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        return pts if a > 0 else pts[::-1]

    def plate(q, ch, pts, x0, x1, c=0.12):
        q.slab(ch, frame((x0, 0, 0), Y, Z), ccw(pts), x1 - x0, min(c, (x1 - x0) * 0.4), both=True)

    def pair(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def bolt(q, y, z, x, r=0.2, ch="Detail"):
        for s in (1, -1):
            q.bolt(face((s * x, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, r, ch)

    def rivet(q, y, z, x, r=0.13):
        for s in (1, -1):
            q.rivet(face((s * x, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, r)

    def disc(q, ch, y, z, x0, x1, prof, n=32):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def mdisc(q, ch, y, z, x0, x1, prof, n=32):
        disc(q, ch, y, z, x0, x1, prof, n)
        disc(q, ch, y, z, -x0, -x1, prof, n)

    def ring(q, ch, y, z, x0, x1, r0, r1, n=40):
        mdisc(q, ch, y, z, x0, x1, [(0, r1), (0.8, r1), (1, r1 - 0.12), (1, r0 + 0.12), (0.8, r0), (0, r0), (0, r1)], n)

    def circ(y, z, r, n=20, a0=0.0):
        return [(y + math.cos(TAU * i / n + a0) * r, z + math.sin(TAU * i / n + a0) * r) for i in range(n)]

    rr = random.Random(5)

    # ---- the bearing on the mech and the bulkhead
    spun(p, "Hardware", (0, -22, 0), (0, -20.9, 0), [(0, 1.6), (0.15, 2.05), (0.8, 2.05), (1, 1.7)], 32)
    spun(p, "Detail", (0, -21.0, 0), (0, -20.6, 0), [(0, 1.75), (0.6, 1.75), (1, 1.5)], 32)
    boltring(p, (0, -20.6, 0), (1, 0, 0), (0, 0, 1), 1.25, 8, 0.2)
    plate(p, "Hardware", [(-20.9, -3.6), (-19.8, -4.6), (-19.8, 4.6), (-20.9, 3.6)], -1.5, 1.5, 0.2)

    # ---- the motor: a green finned frame, open on both sides so the hot windings show
    MY, MZ = -14.6, 0.0
    fr = [(-19.9, -3.2), (-18.2, -4.9), (-11.4, -4.9), (-9.6, -3.2), (-9.6, 3.2), (-11.4, 4.9), (-18.2, 4.9), (-19.9, 3.2)]
    # a frame of eight thick pieces round a round opening
    N = 40

    def rim(a):
        c, s = math.cos(a), math.sin(a)
        best = 99
        for i in range(len(fr)):
            (x0, y0), (x1, y1) = fr[i], fr[(i + 1) % len(fr)]
            ex, ey = x1 - x0, y1 - y0
            den = c * ey - s * ex
            if abs(den) < 1e-6:
                continue
            t = ((x0 - MY) * ey - (y0 - MZ) * ex) / den
            u = ((x0 - MY) * s - (y0 - MZ) * c) / den
            if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                best = min(best, t)
        return (MY + c * best, MZ + s * best)

    def inner(a, r=3.75):
        return (MY + math.cos(a) * r, MZ + math.sin(a) * r)

    for i in range(8):
        a0, a1 = TAU * i / 8, TAU * (i + 1) / 8
        aa = [a0 + (a1 - a0) * k / 6 for k in range(7)]
        plate(p, "Primary", [rim(a) for a in aa] + [inner(a) for a in aa[::-1]], -1.35, 1.35, 0.16)
    ring(p, "Hardware", MY, MZ, 1.25, 1.72, 3.55, 4.05)
    ring(p, "Detail", MY, MZ, 1.65, 1.84, 3.62, 3.88)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        y, z = inner(a, 4.22)
        bolt(p, y, z, 1.4, 0.24, "Gold")
    # cooling fins above and below
    for i in range(9):
        y = -18.0 + i * 0.82
        for s in (1, -1):
            plate(p, "Detail", [(y, s * 4.75), (y + 0.4, s * 4.75), (y + 0.32, s * 5.75), (y + 0.08, s * 5.75)], -1.5, 1.5, 0.06)
    for s in (1, -1):
        plate(p, "Hardware", [(-18.4, s * 5.6), (-18.0, s * 5.6), (-18.0, s * 6.0), (-18.4, s * 6.0)], -1.2, 1.2, 0.08)
        plate(p, "Hardware", [(-11.0, s * 5.6), (-10.6, s * 5.6), (-10.6, s * 6.0), (-11.0, s * 6.0)], -1.2, 1.2, 0.08)
        for x in (-1.0, 1.0):
            pipe(p, "Hardware", [(x, -18.3, s * 5.85), (x, -10.7, s * 5.85)], 0.13, 8, 1)
    # corner plates of the motor: louvres and a rating plate, and ribs on the bulkhead
    for s in (1, -1):
        for cy, cz in ((-18.3, 3.45), (-18.3, -3.45), (-10.9, 3.45), (-10.9, -3.45)):
            for k in range(3):
                zz = cz + (k - 1) * 0.42
                plate(
                    p,
                    "Hardware",
                    [(cy - 0.55 + 0.1 * k, zz), (cy + 0.55 - 0.1 * k, zz), (cy + 0.5 - 0.1 * k, zz + 0.2), (cy - 0.5 + 0.1 * k, zz + 0.2)],
                    min(s * 1.32, s * 1.45),
                    max(s * 1.32, s * 1.45),
                    0.03,
                )
    for z_ in (-3.0, -1.6, -0.2, 1.2, 2.6):
        plate(p, "Detail", [(-20.7, z_), (-20.0, z_), (-20.0, z_ + 0.45), (-20.7, z_ + 0.45)], -1.66, 1.66, 0.08)
    # the glow behind the windings
    g = b.node("core", (0, 0, 0), None, 0)
    spun(g, "Glow", (-0.45, MY, MZ), (0.45, MY, MZ), [(0, 3.7), (1, 3.7)], 40)
    # rotor: ten fat windings of copper on a hub, on both faces
    q = b.node("rotor", (0, MY, MZ), None, 0.02)
    for s in (1, -1):
        for i in range(10):
            a = TAU * i / 10
            e, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            q.bent("Hardware", [Vector((s * 0.72, 0, 0)) + e * 1.0, Vector((s * 0.72, 0, 0)) + e * 3.35], [0.5, 0.9], 0.4, t, 0.06)
            for k in range(6):
                r = 1.55 + k * 0.3
                w = 0.7 + 0.12 * k
                q.bent(
                    "Copper",
                    [Vector((s * 0.98, 0, 0)) + e * r - t * w * 0.5, Vector((s * 1.12, 0, 0)) + e * r, Vector((s * 0.98, 0, 0)) + e * r + t * w * 0.5],
                    [0.2, 0.22, 0.2],
                    0.24,
                    e,
                    0.06,
                )
            q.bent("Gold", [Vector((s * 1.05, 0, 0)) + e * 3.3, Vector((s * 1.05, 0, 0)) + e * 3.55], [1.35, 1.45], 0.3, t, 0.06)
        spun(q, "Hardware", (s * 0.5, 0, 0), (s * 1.35, 0, 0), [(0, 1.45), (1, 1.4)], 24)
        for i in range(16):
            a = TAU * i / 16
            e, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            q.bent("Gold", [Vector((s * 1.45, 0, 0)) + e * 0.6, Vector((s * 1.45, 0, 0)) + e * 1.22], [0.2, 0.38], 0.22, t, 0.03)
        spun(q, "Detail", (s * 1.3, 0, 0), (s * 1.8, 0, 0), [(0, 0.7), (0.6, 0.66), (1, 0.4)], 20)
        spun(q, "Hardware", (s * 1.7, 0, 0), (s * 2.0, 0, 0), [(0, 0.32), (1, 0.26)], 6)
    # two brush holders that reach over the commutator
    for s in (1, -1):
        for u in (1, -1):
            plate(
                p,
                "Accent",
                [(MY - 0.45, u * 1.35), (MY + 0.45, u * 1.35), (MY + 0.45, u * 2.1), (MY - 0.45, u * 2.1)],
                min(s * 1.6, s * 2.02),
                max(s * 1.6, s * 2.02),
                0.1,
            )
            pipe(p, "Red", [(s * 1.95, MY, u * 2.0), (s * 2.0, MY + 0.9, u * 2.9), (s * 1.7, MY + 2.0, u * 3.6), (s * 1.4, MY + 3.3, u * 3.8)], 0.16, 8, 6)
            plate(
                p,
                "Hardware",
                [(MY - 0.6, u * 2.05), (MY + 0.6, u * 2.05), (MY + 0.4, u * 2.5), (MY - 0.4, u * 2.5)],
                min(s * 1.6, s * 1.98),
                max(s * 1.6, s * 1.98),
                0.08,
            )
    b.spots["motor"] = [MY, MZ]
    # terminal box at the back and a cable that droops to it
    plate(p, "Gold", [(-19.9, 3.3), (-18.9, 4.3), (-18.3, 3.7), (-19.3, 2.7)], -1.65, 1.65, 0.15)
    for s in (1, -1):
        braid(p, [(s * 1.3, -19.4, 3.6), (s * 1.8, -20.0, 1.2), (s * 1.8, -19.6, -2.2), (s * 1.5, -18.2, -3.6)], 0.2, "Red", "Hardware")
        stripes(p, face((s * 1.38, -10.3, 0), Y, Z, (s, 0, 0)), 1.0, 3.4, 3)

    # ---- the roof beam: two chords and braces with openings between, painted green over old timber
    SAWS = ((-3.4, 5.55), (7.6, 4.95), (17.3, 4.35))
    for s in (1, -1):
        x0, x1 = (0.2, 0.85) if s > 0 else (-0.85, -0.2)
        plate(
            p,
            "Primary",
            [
                (-10.0, 0.85),
                (-6.0, 0.8),
                (-5.2, 1.05),
                (1.0, 0.95),
                (8.0, 0.9),
                (18.4, 0.7),
                (18.4, 1.45),
                (14.0, 1.55),
                (13.2, 1.35),
                (8.0, 1.6),
                (-10.0, 1.75),
            ],
            x0,
            x1,
            0.1,
        )
        plate(
            p,
            "Primary",
            [(-10.0, -1.75), (-1.0, -1.6), (-0.2, -1.35), (7.0, -1.55), (18.4, -1.45), (18.4, -0.7), (8.0, -0.9), (1.0, -0.95), (-10.0, -0.85)],
            x0,
            x1,
            0.1,
        )
        y = -9.6
        k = 0
        while y < 17:
            a, c = (-0.95, 0.95) if k % 2 == 0 else (0.95, -0.95)
            plate(p, "Primary", [(y, a), (y + 0.55, a), (y + 2.15, c), (y + 1.6, c)], x0 + 0.04, x1 - 0.04, 0.06)
            y += 1.75
            k += 1
    # pale sawn timber where the beam ends, splintered
    for dz, ln in ((0.95, 3.4), (-0.75, 2.6)):
        plate(
            p,
            "Secondary",
            [(17.8, dz - 0.75), (19.4, dz - 0.7), (18.4 + ln, dz - 0.12), (19.5, dz + 0.08), (18.9 + ln * 0.55, dz + 0.6), (17.8, dz + 0.72)],
            -0.75,
            0.75,
            0.12,
        )
    plate(p, "Secondary", [(-10.4, -0.55), (-9.6, -0.55), (-9.6, 0.55), (-10.4, 0.55)], -0.95, 0.95, 0.08)
    # old steel straps, gang nail plates and bolts
    for y in (-9.2, 2.2, 12.4):
        for s in (1, -1):
            plate(p, "Hardware", [(y, -1.95), (y + 0.7, -1.95), (y + 0.7, 1.95), (y, 1.95)], min(s * 0.8, s * 1.02), max(s * 0.8, s * 1.02), 0.06)
        for z in (-1.5, -0.6, 0.6, 1.5):
            bolt(p, y + 0.35, z, 1.02, 0.2)
        plate(p, "Hardware", [(y, 1.6), (y + 0.7, 1.6), (y + 0.7, 1.95), (y, 1.95)], -0.9, 0.9, 0.06)
        plate(p, "Hardware", [(y, -1.95), (y + 0.7, -1.95), (y + 0.7, -1.6), (y, -1.6)], -0.9, 0.9, 0.06)
    for y, z in ((3.8, 1.25), (11.8, -1.2), (13.6, 1.1)):
        pair(p, "Detail", [(y - 1.0, z - 0.4), (y + 0.9, z - 0.45), (y + 1.0, z + 0.4), (y - 0.9, z + 0.45)], 0.83, 0.94, 0.03)
        for i in range(4):
            for j in range(2):
                rivet(p, y - 0.65 + i * 0.45, z - 0.18 + j * 0.36, 0.94, 0.09)

    # ---- belts and pulleys on both sides, from the motor to every saw
    def PX(s, a, c):
        return (min(s * a, s * c), max(s * a, s * c))

    stations = [(MY + 5.2, 1.5)] + [(y, 1.4) for y, R in SAWS]
    for s in (1, -1):
        for (y0, r0), (y1, r1), x in zip(stations, stations[1:], (1.55, 1.32, 1.55)):
            for u in (1, -1):
                plate(p, "Hardware", [(y0, u * (r0 - 0.28)), (y1, u * (r1 - 0.28)), (y1, u * r1), (y0, u * r0)], *PX(s, x - 0.02, x + 0.22), 0.04)
                n = int((y1 - y0) / 0.8)
                for k in range(1, n):
                    y = y0 + (y1 - y0) * k / n
                    z = u * (r0 + (r1 - r0) * k / n)
                    plate(
                        p,
                        "Foam",
                        [(y - 0.09, z - u * 0.22), (y + 0.09, z - u * 0.22), (y + 0.09, z - u * 0.08), (y - 0.09, z - u * 0.08)],
                        *PX(s, x + 0.2, x + 0.26),
                        0.01,
                    )
        y, r = stations[0]
        disc(p, "Hardware", y, 0, s * 1.2, s * 1.75, [(0, r - 0.15), (0.2, r), (0.45, r - 0.25), (0.8, r - 0.2), (1, r - 0.4)], 28)
        spun(p, "Gold", (s * 1.7, y, 0), (s * 1.9, y, 0), [(0, r - 0.4), (1, r - 0.55), (1, r - 0.75), (0, r - 0.75), (0, r - 0.4)], 28)
        boltring(p, (s * 1.78, y, 0), (0, 1, 0) if s > 0 else (0, -1, 0), (0, 0, 1), 0.45, 5, 0.15)
        disc(p, "Accent", y, 0, s * 1.7, s * 2.0, [(0, 0.25), (1, 0.18)], 6)
        plate(p, "Accent", [(-10.4, -1.0), (y + 0.6, -0.7), (y + 0.6, 0.7), (-10.4, 1.0)], *PX(s, 0.9, 1.2), 0.08)

    # the gear housing where the motor hands over to the belts
    plate(p, "Accent", [(-9.8, -2.7), (-8.6, -2.7), (-7.3, -1.9), (-7.3, 1.9), (-8.6, 2.7), (-9.8, 2.7)], -1.25, 1.25, 0.2)
    for z in (-1.8, -0.9, 0.9, 1.8):
        plate(p, "Hardware", [(-9.6, z - 0.18), (-8.2, z - 0.18), (-8.0, z + 0.18), (-9.6, z + 0.18)], -1.34, 1.34, 0.04)
    for z in (-2.25, 2.25):
        bolt(p, -8.9, z, 1.25, 0.22, "Gold")

    # ---- the saws
    def saw(i, y, R):
        q = b.node(f"saw{i}", (0, y, 0), None, 0.0)
        n = int(R * 4.4)
        da = TAU / n
        root = R - 0.78
        P = lambda a, r: (math.cos(a) * r, math.sin(a) * r)
        pts = []
        for k in range(n):
            a = k * da
            pts += [P(a, root), P(a + da * 0.5, root + 0.3), P(a + da * 0.86, R - 0.05), P(a + da * 0.9, root)]
        plate(q, "Detail", pts, -0.13, 0.13, 0.035)
        for k in range(n):
            a = k * da
            plate(q, "Gold", [P(a + da * 0.55, R - 0.5), P(a + da * 0.95, R), P(a + da * 0.97, R - 0.55)], -0.24, 0.24, 0.03)
        for s in (1, -1):
            for k in range(5):
                a = TAU * k / 5 + 0.3
                L = [Vector((s * 0.15, *P(a + 0.06 * j * j / 3, root - 0.25 - j * 0.55))) for j in range(4)]
                q.bent("Hardware", L, [0.16, 0.15, 0.14, 0.24], 0.05, (0, -math.sin(a), math.cos(a)), 0.01)
            ring_r = R * 0.6
            for k in range(8):
                a0 = TAU * k / 8 + 0.12
                plate(
                    q,
                    "Accent" if k % 2 == 0 else "Ivory",
                    [
                        P(a0, ring_r - 0.28),
                        P(a0 + 0.28, ring_r - 0.28),
                        P(a0 + 0.56, ring_r - 0.28),
                        P(a0 + 0.56, ring_r + 0.28),
                        P(a0 + 0.28, ring_r + 0.28),
                        P(a0, ring_r + 0.28),
                    ],
                    min(s * 0.11, s * 0.19),
                    max(s * 0.11, s * 0.19),
                    0.02,
                )
            plate(
                q,
                "Foam",
                [P(TAU * k / 28, R * 0.76) for k in range(29)] + [P(TAU * k / 28, R * 0.66) for k in range(28, -1, -1)],
                min(s * 0.11, s * 0.17),
                max(s * 0.11, s * 0.17),
                0.02,
            )
            for k in range(14):
                yy, zz = P(TAU * k / 14, R * 0.71)
                q.rivet(face((s * 0.17, yy, zz), Y, Z, (s, 0, 0)), 0, 0, 0, 0.13)
        b.spots.setdefault("saws", []).append([y, R])
        # the pulley and arbor nut turn with the saw
        for s in (1, -1):
            spun(q, "Hardware", (s * 1.3, 0, 0), (s * 1.55, 0, 0), [(0, 1.3), (0.3, 1.3), (1, 1.2)], 32)
            spun(q, "Accent", (s * 1.5, 0, 0), (s * 1.74, 0, 0), [(0, 1.3), (0.6, 1.3), (1, 1.14), (1, 0.95), (0, 0.95), (0, 1.3)], 32)
            for k in range(5):
                a = TAU * k / 5
                q.bent(
                    "Detail",
                    [(s * 1.62, math.cos(a) * 0.4, math.sin(a) * 0.4), (s * 1.62, math.cos(a) * 1.05, math.sin(a) * 1.05)],
                    [0.26, 0.34],
                    0.16,
                    (0, -math.sin(a), math.cos(a)),
                    0.03,
                )
            spun(q, "Gold", (s * 1.55, 0, 0), (s * 1.95, 0, 0), [(0, 0.55), (0.5, 0.55), (0.6, 0.4), (1, 0.34)], 6)

    for i, (y, R) in enumerate(SAWS):
        saw(i, y, R)
    # an orange hood over the back of each saw, held by two stays on the beam
    for y, R in SAWS:
        z = lambda a, r: (y + math.cos(a) * r, math.sin(a) * r)
        a0, a1 = math.radians(96), math.radians(146)
        A = [a0 + (a1 - a0) * k / 8 for k in range(9)]
        for u in (1, -1):
            for s in (1, -1):
                plate(
                    p,
                    "Accent",
                    [z(u * a, R - 0.1) for a in A] + [z(u * a, min(R + 0.5, 6.0 - abs(y) * 0)) for a in A[::-1]],
                    min(s * 0.32, s * 0.55),
                    max(s * 0.32, s * 0.55),
                    0.05,
                )
                for a in (A[1], A[7]):
                    yy, zz = z(u * a, R + 0.2)
                    p.bolt(face((s * 0.55, yy, zz), Y, Z, (s, 0, 0)), 0, 0, 0, 0.17, "Gold")
            plate(p, "Hardware", [z(u * a, R + 0.22) for a in A] + [z(u * a, min(R + 0.52, 6.0)) for a in A[::-1]], -0.56, 0.56, 0.05)
            for s in (1, -1):
                p.bent(
                    "Accent",
                    [(s * 0.62, *z(u * A[5], R + 0.1)), (s * 0.9, *z(u * math.radians(125), 1.75))],
                    [0.55, 0.75],
                    0.2,
                    (0, math.sin(u * A[5]), -math.cos(A[5])),
                    0.05,
                )
    # old boards nailed over the beam as repairs
    for yc, zc, ang in ((2.0, -1.25, 0.05), (12.2, 1.2, -0.07)):
        c, d = math.cos(ang), math.sin(ang)
        pts = [(yc + c * u - d * v, zc + d * u + c * v) for u, v in ((-1.9, -0.42), (1.6, -0.45), (1.95, -0.1), (1.7, 0.42), (-1.75, 0.4), (-2.0, 0.05))]
        pair(p, "Secondary", pts, 0.9, 1.12, 0.05)
        for u in (-1.5, -0.6, 0.5, 1.3):
            rivet(p, yc + u, zc + ang * u + 0.12 * (1 if int(u * 10) % 2 else -1), 1.12, 0.14)
    # an iron shoe round the broken end
    pair(p, "Hardware", [(18.3, -1.65), (19.0, -1.65), (19.0, 1.65), (18.3, 1.65)], 0.6, 0.98, 0.08)
    for z_ in (-1.2, 0, 1.2):
        bolt(p, 18.65, z_, 0.98, 0.2, "Gold")
    # pillow blocks that hold each arbor on the beam
    for y, R in SAWS:
        for s in (1, -1):
            plate(
                p,
                "Accent",
                [
                    (y - 2.2, -0.75),
                    (y - 1.3, -1.15),
                    (y + 1.3, -1.15),
                    (y + 2.2, -0.75),
                    (y + 2.2, -0.35),
                    (y + 1.4, -0.35),
                    (y + 0.95, -0.9),
                    (y - 0.95, -0.9),
                    (y - 1.4, -0.35),
                    (y - 2.2, -0.35),
                ],
                *PX(s, 0.8, 1.25),
                0.1,
            )
            plate(
                p,
                "Accent",
                [
                    (y - 2.2, 0.75),
                    (y - 1.3, 1.15),
                    (y + 1.3, 1.15),
                    (y + 2.2, 0.75),
                    (y + 2.2, 0.35),
                    (y + 1.4, 0.35),
                    (y + 0.95, 0.9),
                    (y - 0.95, 0.9),
                    (y - 1.4, 0.35),
                    (y - 2.2, 0.35),
                ],
                *PX(s, 0.8, 1.25),
                0.1,
            )
        for dy in (-1.85, 1.85):
            for z in (-0.55, 0.55):
                bolt(p, y + dy, z, 1.27, 0.17, "Gold")
    chips(p, 34, 7, "Primary", 0.7)
    chips(p, 6, 2, "Accent", 0.6)
    b.shine = dict(
        Primary=(0.2, 0.55),
        Secondary=(0.05, 0.75),
        Accent=(0.3, 0.42),
        Detail=(0.93, 0.24),
        Hardware=(0.6, 0.45),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.4),
        Gold=(0.7, 0.32),
        Ivory=(0.4, 0.35),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The saws turn, so they have to stay round.
    b.round = (1, 2)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
