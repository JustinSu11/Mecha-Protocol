"""Warlord blade, "Headhunter", set Night Raid: a black falchion on a swing hinge; a turbine blows dark smoke through its indigo channel

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Warlord"
PAINTS = {
    "Primary": "#23232f",
    "Secondary": "#383a4a",
    "Accent": "#4f4ff0",
    "Hardware": "#101014",
    "Detail": "#d5d9e6",
    "Copper": "#8a86ff",
    "Gold": "#d89a34",
    "Ivory": "#e8e2d0",
}
MESHES = {
    "Accent.HaloA": [("fan*", ("Accent", "Gold", "Hardware"))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Gold",))],
    "Primary": [("*", ("Primary", "Hardware", "Detail", "Copper", "Ivory"))],
    "Secondary": [("*", ("Secondary",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ada2ad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"fanA": ((1.397, -11.6, 0.0), None), "fanB": ((-1.397, -11.6, 0.0), None), "shine": ((0.0, -0.074, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.094, 22.008, 6.078)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    n = np.atleast_2d(np.asarray(_facing, float))
    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    lin = lambda c: ((np.asarray(c, float) / 255 / 2.6 + 0.2157 + 0.055) / 1.055) ** 2.4
    paint = ((np.array([int(GLOW[i : i + 2], 16) for i in (1, 3, 5)]) / 255 + 0.055) / 1.055) ** 2.4
    tone = lambda c: np.clip(lin(c) / paint, 0, 1)
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
    # Black smoke rolls through indigo light, the turbines sit on a swirl with a hot middle, and the notches burn amber.
    a = grain(points * np.array([1, 0.45, 0.9]), 1.0) * 0.65 + grain(points, 2.3) * 0.35
    out = mix(tone((100, 95, 255)), tone((45, 36, 165)), between(0.34, 0.5, a))
    out = mix(out, tone((5, 3, 26)), between(0.5, 0.64, a))
    out = mix(out, tone((165, 165, 255)), 1 - between(0.22, 0.38, a))
    r = np.hypot(y + 11.6, z) / 2.45
    arms = 0.5 + 0.5 * np.sin(np.arctan2(z, y + 11.6) * 4 + r * 7)
    port = mix(tone((5, 3, 26)), tone((95, 90, 255)), between(0.35, 0.75, arms))
    port = mix(port, tone((215, 220, 255)), np.exp(-r * r * 7))
    out = np.where(((r < 1.1) & (abs(x) > 0.8))[:, None], port, out)
    lamp = (abs(x) > 0.34) & (abs(x) < 0.75) & (y > -5.2) & (y < 7.4) & (z > 0.7)
    amber = mix(tone((255, 150, 12)), tone((255, 222, 120)), 1 - between(0.1, 0.45, abs(x) - 0.3))
    out = np.where(lamp[:, None], amber, out)
    return np.where((abs(x) < 0.12)[:, None], tone((225, 235, 255)), out)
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
    F = FLAT
    b = Remake("WarlordBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def yz(y, z, x=0):
        return Vector((x, y, z))

    def plate(q, ch, pts, x0, x1, c=0.1):
        q.slab(ch, frame((x0, 0, 0), Y, Z), pts, x1 - x0, c, both=True)

    def sides(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def on(s, x, y, z):
        return frame((s * x, y, z), Y, Z) if s > 0 else frame((-x, y, z), (0, -1, 0), Z)

    def bolts(q, x, pts, r=0.2, ch="Detail"):
        for s in (1, -1):
            for y, z in pts:
                q.bolt(on(s, x, y, z), 0, 0, 0, r, ch)

    def edge(q, outer, inner, t, ch="Detail"):
        """A ground edge: thick at the inner line, a thin bright line at the outer."""
        q.loft(ch, F, [[(-t, i[0], i[1]), (-0.05, o[0], o[1]), (0.05, o[0], o[1]), (t, i[0], i[1])] for o, i in zip(outer, inner)])

    def rod(q, ch, a, b_, r, n=20):
        spun(q, ch, a, b_, [(0, r * 0.85), (0.02, r), (0.98, r), (1, r * 0.85)], n)

    def collar(q, ch, at, d, r, h, n=20):
        at, d = Vector(at), Vector(d)
        spun(q, ch, at - d * h / 2, at + d * h / 2, [(0, r * 0.86), (0.2, r), (0.8, r), (1, r * 0.86)], n)

    def arc_(pts, n=4):
        from kit.kit import _curve

        return [(v.y, v.z) for v in _curve([Vector((0, y, z)) for y, z in pts], n)]

    def tri_bolt(x, y, z, r=0.2, ch="Detail"):
        bolts(p, x, [(y, z)], r, ch)

    # ---- the mount and the swing frame: end plate, two hydraulic rams and the hinge drum
    lug(p, (0, -21.55, 0), (0, -19.7, 0), 1.95)
    p.slab("Hardware", frame((0, -18.8, 0), X, Z), box(-1.9, -4.6, 1.9, 4.6, 0.9), 0.9, 0.18, both=True)
    for x in (-1.3, 1.3):
        for z in (-3.8, -1.6, 1.6, 3.8):
            p.bolt(frame((x, -19.7, z), X, Z), 0, 0, 0, 0.22, "Gold")
    C = Vector((0, -11.6, 0))
    for d in (1, -1):
        # ram: a black cylinder, indigo gland, silver rod into the hinge ear
        a, m, e = Vector((0, -18.6, d * 3.9)), Vector((0, -13.8, d * 4.6)), Vector((0, -9.6, d * 4.3))
        spun(p, "Primary", a, m, [(0, 0.5), (0.05, 0.82), (0.9, 0.82), (1, 0.7)], 24)
        for t in (0.12, 0.55, 0.86):
            spun(p, "Accent" if t > 0.5 else "Hardware", a.lerp(m, t), a.lerp(m, t + 0.09), [(0, 0.86), (0.2, 0.98), (0.8, 0.98), (1, 0.86)], 24)
        spun(p, "Detail", m, e, [(0, 0.42), (1, 0.42)], 16)
        collar(p, "Gold", m, (e - m).normalized(), 0.62, 0.35)
        for pt in (a, e):
            rod(p, "Hardware", pt + Vector((-1.2, 0, 0)), pt + Vector((1.2, 0, 0)), 0.62)
            rod(p, "Gold", pt + Vector((-1.55, 0, 0)), pt + Vector((1.55, 0, 0)), 0.28, 8)
        for s in (1, -1):
            x0, x1 = (0.7, 1.15) if s > 0 else (-1.15, -0.7)
            plate(p, "Secondary", [(-10.6, d * 2.3), (-8.6, d * 2.0), (-7.6, d * 3.0), (-8.9, d * 4.95), (-10.3, d * 4.9)][::d], x0, x1, 0.12)
            plate(p, "Secondary", [(-18.8, d * 2.2), (-17.2, d * 2.6), (-17.6, d * 4.7), (-18.8, d * 4.55)][::d], x0, x1, 0.12)
        pipe(p, "Copper", [(0.0, -18.0, d * 3.2), (0, -15.9, d * 3.45), (0, -14.4, d * 3.0)], 0.2, 8, 4)
    # the hinge drum with the smoke turbine in it
    rod(p, "Primary", C + Vector((-1.15, 0, 0)), C + Vector((1.15, 0, 0)), 3.45, 44)
    for y in (-18.2,):
        pass
    for s in (1, -1):
        A = lambda x: C + Vector((s * x, 0, 0))
        spun(p, "Secondary", A(1.1), A(1.8), [(0, 3.5), (0.6, 3.5), (1, 3.2), (1, 2.6), (0, 2.6)], 44)
        spun(p, "Accent", A(1.5), A(1.9), [(0, 2.75), (0.5, 2.75), (1, 2.6), (1, 2.38), (0, 2.38)], 44)
        boltring(p, A(1.8), Y, Z, 3.05, 14, 0.2, 0.1, "Gold")
        for k in range(10):  # cooling teeth round the drum
            a = TAU * k / 10 + 0.2
            e = Vector((0, math.cos(a), math.sin(a)))
            pipe(p, "Hardware", [A(1.2) + e * 3.42, A(1.2) + e * 3.85], 0.26, 6, 1)
        g = b.node(f"port{'A' if s > 0 else 'B'}", (0, 0, 0), None, 0)
        spun(g, "Glow", A(1.12), A(1.24), [(0, 2.45), (1, 2.4)], 44)
    for s in (1, -1):
        q = b.node(f"fan{'A' if s > 0 else 'B'}", tuple(C + Vector((s * 1.5, 0, 0))), None, 0)
        for k in range(9):
            a = TAU * k / 9
            pts = [(math.cos(a + t * 0.75) * r, math.sin(a + t * 0.75) * r) for t, r in ((0, 0.5), (0.35, 1.35), (0.8, 2.3))] + [
                (math.cos(a + t * 0.75 + 0.24) * r, math.sin(a + t * 0.75 + 0.24) * r) for t, r in ((0.8, 2.3), (0.35, 1.35), (0, 0.5))
            ]
            q.slab("Hardware", frame((-0.08, 0, 0), Y, Z), pts, 0.16, 0.03)
        rod(q, "Gold", (-0.3, 0, 0), (0.3, 0, 0), 0.68, 24)
        spun(q, "Accent", (s * 0.25, 0, 0), (s * 0.62, 0, 0), [(0, 0.45), (0.6, 0.34), (1, 0.1)], 16)
    # ---- the neck between hinge and blade
    plate(p, "Hardware", [(-9.0, -2.0), (-6.2, -2.3), (-5.4, -0.6), (-5.4, 0.9), (-6.2, 2.0), (-9.0, 2.0)], -1.4, 1.4, 0.2)
    for s in (1, -1):
        x0, x1 = (1.3, 1.65) if s > 0 else (-1.65, -1.3)
        plate(p, "Accent", [(-8.4, -1.4), (-6.6, -1.6), (-6.0, 0), (-6.6, 1.4), (-8.4, 1.4), (-7.6, 0)], x0, x1, 0.08)
        bolts(p, 1.65, [(-7.3, -1.0), (-7.0, 1.0)], 0.24, "Gold")

    # ---- the falchion: black heavy spine, a smoke channel, a deep belly and a cusped point
    # the spine, cut by eight notches, each with a lamp
    top = lambda y: 1.75 + max(0, y + 6) * 0.012 if y < 2 else 1.85 + (y - 2) * 0.115 if y < 9 else 2.65 + (y - 9) * 0.32
    plate(p, "Primary", [(-6.0, 0.55), (2, 0.7), (9, 1.3), (13, 1.9), (9, top(9) - 0.9), (2, top(2) - 0.85), (-6.0, 0.95)], -0.8, 0.8, 0.14)
    NY = [-4.7 + 1.62 * i for i in range(8)]
    edges = [-6.0] + [v for y in NY for v in (y - 0.33, y + 0.33)] + [8.6]
    for i in range(0, len(edges), 2):
        y0, y1 = edges[i], edges[i + 1]
        plate(p, "Secondary", [(y0, top(y0) - 0.95), (y1, top(y1) - 0.95), (y1 - 0.08, top(y1) + 0.25), (y0 + 0.28, top(y0) + 0.1)], -0.85, 0.85, 0.14)
        for s in (1, -1):
            p.bolt(on(s, 0.85, (y0 + y1) / 2 + 0.05, top((y0 + y1) / 2) - 0.45), 0, 0, 0, 0.17, "Gold")
    for i, y in enumerate(NY):
        n = b.node(f"notch{i}", (0, 0, 0), None, 0)
        plate(n, "Glow", [(y - 0.2, top(y) - 0.72), (y + 0.2, top(y) - 0.72), (y + 0.2, top(y) - 0.08), (y - 0.2, top(y) - 0.08)], -0.62, 0.62, 0.08)
        plate(p, "Detail", [(y - 0.36, top(y) - 0.98), (y + 0.36, top(y) - 0.98), (y + 0.36, top(y) - 0.74), (y - 0.36, top(y) - 0.74)], -0.9, 0.9, 0.05)
    # the hook and the cusped point
    plate(
        p,
        "Secondary",
        [
            (8.6, top(8.6) - 0.95),
            (11.0, 2.3),
            (13.6, 2.3),
            (16.2, 2.4),
            (19.2, 2.5),
            (22.0, 4.75),
            (19.0, 4.15),
            (16.8, 4.35),
            (15.0, 6.0),
            (13.6, 4.5),
            (11.4, 3.55),
            (8.6, top(8.6) + 0.2),
        ],
        -0.85,
        0.85,
        0.16,
    )
    plate(p, "Primary", [(13.4, 1.6), (17.4, 0.2), (20.5, -2.0), (21.0, 1.0), (22.0, 4.75), (19.0, 2.6), (15.4, 2.6)], -0.75, 0.75, 0.14)
    # the belly
    belly_in = [(-6.0, -1.25), (1, -1.7), (7, -3.1), (12, -4.55), (16, -4.3), (19.0, -2.3), (20.6, 0.8), (22.0, 4.7)]
    plate(
        p,
        "Primary",
        [(-6.0, -0.75), (2, -0.95), (9, -1.55), (13.5, -1.6), (17.4, 0.0), (19.0, 1.9)] + [(y, z) for y, z in reversed(belly_in[:-1])],
        -0.75,
        0.75,
        0.16,
    )
    out = [(-6.0, -2.1), (1, -2.75), (7, -4.45), (12, -6.0), (16, -5.75), (19.5, -3.45), (21.4, 0.5), (22.0, 4.75)]
    edge(p, out, belly_in, 0.75)
    # the heavy head: a bolted cheek of blued steel over the point, a back weight and vent slits
    for s in (1, -1):
        x0, x1 = (0.68, 1.1) if s > 0 else (-1.1, -0.68)
        plate(p, "Secondary", [(15.3, 2.95), (18.2, 3.0), (20.6, 3.7), (19.6, 2.0), (17.4, 0.7), (15.6, 1.3)], x0, x1, 0.12)
        bolts(p, 1.1, [(16.1, 2.5), (18.1, 2.5), (16.4, 1.55)], 0.24, "Gold")
        x0, x1 = (0.84, 1.3) if s > 0 else (-1.3, -0.84)
        plate(p, "Primary", [(10.2, 2.75), (13.2, 3.25), (14.9, 5.2), (15.5, 4.2), (14.6, 2.75), (10.8, 2.3)], x0, x1, 0.12)
        pipe(p, "Accent", [(s * 1.3, 10.4, 2.7), (s * 1.3, 13.2, 3.25), (s * 1.3, 14.9, 5.05)], 0.12, 8, 1)
        for k in range(3):
            x0, x1 = (1.26, 1.36) if s > 0 else (-1.36, -1.26)
            plate(
                p,
                "Gold",
                [(11.6 + k * 0.9, 2.65 + k * 0.1), (11.95 + k * 0.9, 2.7 + k * 0.1), (12.55 + k * 0.9, 3.05 + k * 0.25), (12.2 + k * 0.9, 3.0 + k * 0.25)],
                x0,
                x1,
                0.02,
            )
        for k in range(4):
            y = 14.2 + k * 1.15
            z = -4.55 + k * 0.42
            x0, x1 = (0.7, 0.84) if s > 0 else (-0.84, -0.7)
            plate(p, "Accent", [(y, z - 0.75), (y + 0.35, z - 0.65), (y + 0.95, z + 0.2), (y + 0.6, z + 0.1)], x0, x1, 0.03)
    # the channel: a dark web with the indigo smoke light on both faces, crossed by raked bridges
    web = [(-6.0, -0.9), (2, -1.1), (9, -1.7), (13.5, -1.75), (17.6, -0.1), (19.3, 2.0), (15.4, 2.7), (13, 2.0), (9, 1.5), (2, 0.85), (-6.0, 0.7)]
    plate(p, "Hardware", web, -0.2, 0.2, 0.03)
    ch = b.node("channel", (0, 0, 0), None, 0)
    sides(
        ch,
        "Glow",
        [(-5.4, -0.68), (2, -0.85), (9, -1.4), (13.3, -1.42), (17.0, 0.0), (18.5, 1.7), (15.2, 2.25), (13, 1.7), (9, 1.15), (2, 0.55), (-5.4, 0.45)],
        0.18,
        0.27,
        0.02,
    )
    for y, zl, zh, w in ((-3.2, -1.0, 0.8, 0.75), (1.0, -1.2, 1.0, 0.75), (5.2, -1.55, 1.3, 0.8), (9.4, -1.85, 1.75, 0.85), (13.6, -1.8, 2.3, 0.85)):
        sides(p, "Secondary", [(y, zl - 0.1), (y + w, zl - 0.1), (y + w + 0.9, zh), (y + 0.9, zh)], 0.2, 0.95, 0.1)
        bolts(p, 0.95, [(y + 0.42, zl + 0.25), (y + w + 0.45, zh - 0.35)], 0.2, "Gold")
    # indigo inlay lines that follow the channel, and ivory tally strokes on the belly
    for s in (1, -1):
        pipe(
            p,
            "Accent",
            [
                (s * 0.78, -5.8, -1.0),
                (s * 0.78, 2, -1.3),
                (s * 0.78, 9, -2.0),
                (s * 0.78, 13.4, -2.1),
                (s * 0.78, 17.6, -0.4),
                (s * 0.78, 19.6, 2.1),
                (s * 0.78, 21.4, 4.2),
            ],
            0.15,
            8,
            3,
        )
        pipe(
            p,
            "Accent",
            [(s * 0.82, -5.8, 0.82), (s * 0.82, 2, 1.05), (s * 0.82, 9, 1.75), (s * 0.82, 13, 2.3), (s * 0.82, 16.4, 3.3), (s * 0.82, 18.4, 3.6)],
            0.13,
            8,
            3,
        )
        for k, (y, z) in enumerate(((10.2, -3.0), (10.85, -3.15), (11.5, -3.3), (12.15, -3.45))):
            x0, x1 = (0.72, 0.86) if s > 0 else (-0.86, -0.72)
            plate(p, "Ivory", [(y, z - 0.7), (y + 0.22, z - 0.7), (y + 0.5, z + 0.5), (y + 0.28, z + 0.5)], x0, x1, 0.03)
        x0, x1 = (0.74, 0.9) if s > 0 else (-0.9, -0.74)
        plate(p, "Ivory", [(9.7, -3.55), (12.95, -3.3), (12.95, -3.05), (9.7, -3.3)], x0, x1, 0.03)
        for y, z in ((14.7, -2.45), (16.3, -2.0), (17.8, -0.9)):
            spun(p, "Hardware", (s * 0.7, y, z), (s * 1.0, y, z), [(0, 0.68), (0.6, 0.68), (1, 0.52)], 24)
            spun(p, "Accent", (s * 0.9, y, z), (s * 1.06, y, z), [(0, 0.42), (1, 0.34)], 24)
        for y, z in ((-4.6, -1.15), (-2.6, -1.3), (-0.6, -1.5), (1.4, -1.75), (3.4, -2.2), (5.4, -2.7), (7.4, -3.3)):
            p.bolt(on(s, 0.75, y, z - 0.12), 0, 0, 0, 0.17, "Gold")
        # smoke pipes from the drum into the channel
        pipe(p, "Primary", [(s * 0.9, -10.0, 3.0), (s * 1.55, -8.2, 2.9), (s * 1.6, -6.0, 1.6), (s * 1.0, -4.6, 0.5), (s * 0.4, -4.2, 0.1)], 0.42, 12, 5)
        for y, z, dy, dz in ((-8.2, 2.9, 1.6, -0.2), (-6.0, 1.6, 1.3, -1.2)):
            collar(p, "Accent", (s * (1.55 if y < -7 else 1.6), y, z), Vector((0, dy, dz)).normalized(), 0.55, 0.3)
    shine = b.node("shine", (0, 0, 0), None, 0)
    pipe(shine, "Glow", [(0, y, z) for y, z in out], 0.075, 8, 1)
    # end plate: indigo frame, dark vent slots and two lamps' worth of brass
    for s in (1, -1):
        x0, x1 = (1.85, 2.0) if s > 0 else (-2.0, -1.85)
        plate(p, "Accent", [(-19.45, -3.6), (-19.15, -3.6), (-19.15, 3.6), (-19.45, 3.6)], x0, x1, 0.03)
        for k in range(5):
            z = -2.6 + k * 1.3
            plate(p, "Gold", [(-18.95, z - 0.22), (-18.55, z), (-18.55, z + 0.28), (-18.95, z + 0.06)], x0 - 0.05, x1 - 0.05, 0.02)
    b.spots["notches"] = [[y, top(y) - 0.1] for y in NY]
    # keep inside the block's width
    for _n, _p, _at, _t in b.nodes:
        _at.x *= 0.9721
        for _bm in _p.mesh.values():
            for _v in _bm.verts:
                _v.co.x *= 0.9721
    b.shine = dict(
        Primary=(0.8, 0.34),
        Secondary=(0.75, 0.24),
        Accent=(0.55, 0.3),
        Hardware=(0.6, 0.45),
        Detail=(0.95, 0.16),
        Copper=(0.95, 0.25),
        Gold=(0.9, 0.28),
        Ivory=(0.1, 0.5),
    )

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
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
