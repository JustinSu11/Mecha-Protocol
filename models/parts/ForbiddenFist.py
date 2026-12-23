"""Final Blow: the instant of the hit, stopped. Black lacquered lames with thin gold edges, an hourglass that no longer runs in the forearm, an escapement on the shoulder, a clock ring at the wrist and the shock wave standing around the knuckles.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#1d1924",
    "Secondary": "#2e2a38",
    "Accent": "#d8a446",
    "Hardware": "#141218",
    "Detail": "#6d6878",
    "Copper": "#b9783a",
    "Red": "#a10d28",
    "Gold": "#f4c96c",
    "Ivory": "#efe6d0",
}
MESHES = {
    "Accent.HaloA": [("clock", ("Accent", "Gold", "Primary", "Red"))],
    "Glow.Upper": [("dial", ("Glow",)), ("halog", ("Glow",)), ("jewel", ("Glow",)), ("rod", ("Glow",))],
    "Primary.Upper": [
        ("anchor", ("Gold", "Hardware", "Primary")),
        ("dial", ("Gold", "Hardware", "Primary")),
        ("halo", ("Gold", "Hardware", "Primary")),
        ("halog", ("Gold", "Hardware", "Primary")),
        ("jewel", ("Gold", "Hardware", "Primary")),
        ("rod", ("Gold", "Hardware", "Primary")),
        ("upper", ("Gold", "Hardware", "Primary")),
        ("wheel", ("Gold", "Hardware", "Primary")),
    ],
    "Hardware.Upper": [
        ("anchor", ("Accent", "Secondary", "Detail", "Red")),
        ("dial", ("Accent", "Secondary", "Detail", "Red")),
        ("halo", ("Accent", "Secondary", "Detail", "Red")),
        ("halog", ("Accent", "Secondary", "Detail", "Red")),
        ("jewel", ("Accent", "Secondary", "Detail", "Red")),
        ("rod", ("Accent", "Secondary", "Detail", "Red")),
        ("upper", ("Accent", "Secondary", "Detail", "Red")),
        ("wheel", ("Accent", "Secondary", "Detail", "Red")),
    ],
    "Glow.Fore": [("elbow", ("Glow",)), ("glass", ("Glow",)), ("slit0", ("Glow",)), ("slit1", ("Glow",)), ("slit2", ("Glow",))],
    "Primary.Fore": [
        ("clock", ("Primary", "Hardware", "Detail")),
        ("elbow", ("Primary", "Hardware", "Detail")),
        ("fore", ("Primary", "Hardware", "Detail")),
        ("glass", ("Primary", "Hardware", "Detail")),
        ("slit0", ("Primary", "Hardware", "Detail")),
        ("slit1", ("Primary", "Hardware", "Detail")),
        ("slit2", ("Primary", "Hardware", "Detail")),
    ],
    "Accent.Fore": [
        ("clock", ("Accent",)),
        ("elbow", ("Accent",)),
        ("fore", ("Accent",)),
        ("glass", ("Accent",)),
        ("slit0", ("Accent",)),
        ("slit1", ("Accent",)),
        ("slit2", ("Accent",)),
    ],
    "Hardware.Fore": [
        ("clock", ("Gold",)),
        ("elbow", ("Gold",)),
        ("fore", ("Gold",)),
        ("glass", ("Gold",)),
        ("slit0", ("Gold",)),
        ("slit1", ("Gold",)),
        ("slit2", ("Gold",)),
    ],
    "Glow.Hand": [("debrisg", ("Glow",)), ("joints", ("Glow",)), ("palm", ("Glow",)), ("seal", ("Glow",)), ("wave", ("Glow",))],
    "Primary.Hand": [
        ("debris", ("Primary", "Hardware", "Gold", "Detail")),
        ("debrisg", ("Primary", "Hardware", "Gold", "Detail")),
        ("hand", ("Primary", "Hardware", "Gold", "Detail")),
        ("joints", ("Primary", "Hardware", "Gold", "Detail")),
        ("palm", ("Primary", "Hardware", "Gold", "Detail")),
        ("seal", ("Primary", "Hardware", "Gold", "Detail")),
        ("wave", ("Primary", "Hardware", "Gold", "Detail")),
        ("waveb", ("Primary", "Hardware", "Gold", "Detail")),
    ],
    "Hardware.Hand": [
        ("debris", ("Accent",)),
        ("debrisg", ("Accent",)),
        ("hand", ("Accent",)),
        ("joints", ("Accent",)),
        ("palm", ("Accent",)),
        ("seal", ("Accent",)),
        ("wave", ("Accent",)),
        ("waveb", ("Accent",)),
    ],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "halo": ((0.0, 0.0, 0.057), (0.0, -0.0, 0.0)),
    "halog": ((0.0, 0.0, 0.057), (0.0, -0.0, 0.0)),
    "jewel": ((12.3, -3.0, 28.4), (0.0, -0.0, 0.0)),
    "anchor": ((12.2, -3.0, 35.0), (0.11, -0.0, 0.0)),
    "debris": ((0.0, 0.0, -0.048), (0.0, -0.0, 0.0)),
    "debrisg": ((0.0, 0.0, -0.048), (0.0, -0.0, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (12.96, 15.82, 40.396)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("sand", "grain")


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The browser draws the hourglass, its sand and the rod with shaders. Here they are painted on the light itself:
    # bright sand in the dark crimson glass, a white-hot neck, and dark veins down the rod.
    x, y, z = points.T
    E_, d_ = np.array((0, -8.44, 7.72)), np.array((0, 8.79, -25.53)) / 27.0
    t = (points - E_) @ d_
    r = np.linalg.norm(points - E_ - t[:, None] * d_, axis=1)
    mott = grain(points, 0.55)
    base = base * (1.0, 0.07, 0.2)
    glass = (t > 4.6) & (t < 22.6) & (r < 5.9)
    deep = np.array((0.66, 0.0, 0.1)) + between(0.35, 0.7, mott)[:, None] * (0.3, 0.03, 0.09)
    base = np.where(glass[:, None], deep, base)
    sand = glass & (((t > 8.6) & (t < 13.0)) | ((t > 17.4) & (t < 21.6)))
    base = np.where(sand[:, None], np.array((1.0, 0.07, 0.24)) + between(0.62, 0.8, grain(points, 1.6))[:, None] * (0.0, 0.3, 0.24), base)
    edge = glass & ((abs(t - 8.7) < 0.4) | (abs(t - 17.5) < 0.4) | (abs(t - 13.4) < 0.8))
    base = np.where(edge[:, None], (1.0, 0.42, 0.48), base)
    rod = (abs(x) < 2.9) & (z > 9.5) & (z < 26) & (y < -1.0) & ~glass
    vein = (1 - between(0.0, 0.09, abs(grain(points, 0.9) - 0.5)))[:, None]
    base = np.where(rod[:, None], np.array((0.34, 0.0, 0.05)) + between(0.4, 0.75, mott)[:, None] * (0.3, 0.0, 0.03) + vein * (0.55, 0.1, 0.15), base)
    wave_ = (np.hypot(x, np.hypot(y - 10.2, z + 26.7)) > 9.0) & (z < -14) & (y > -2)
    base = np.where(wave_[:, None], (1.0, 0.2, 0.34), base)
    eyes = ((x > 9.5) & (z > 24.5)) | ((abs(x) > 5.6) & (np.hypot(y + 8.44, z - 7.72) < 2.6))
    base = np.where(eyes[:, None], (1.0, 0.62, 0.55), base)
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}

# These stand past the block, at the preview's distance and size. They are not pressed into it.
LOOSE_NODES = ("debris", "debrisg", "hand", "joints", "palm", "seal", "wave", "waveb")
LOOSE_MESHES = ("Glow.Hand", "Hardware.Hand", "Primary.Hand")
STICKS_OUT = (1.8, 1.1, 1.7)


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        if _name in LOOSE_NODES:
            continue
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
    X_ = lambda v: Vector((v, 0, 0))
    _curve = curve
    b = Remake("ForbiddenFist", (24, 30, 76), PAINTS, MESHES)
    S, E, T = Vector((0, -3, 28)), Vector((0, -8.44, 7.72)), Vector((0, 0.35, -17.81))
    up, fo, ha = b.node("upper", soft=0), b.node("fore", soft=0), b.node("hand", soft=0)
    r = random.Random(12)

    def torus(q, ch, c, n, R, rr, sides=40, tube_=8, squash=1.0):
        sides, tube_ = max(18, int(sides * 0.62)), min(tube_, 5)
        c, n = Vector(c), Vector(n).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        q.loft(
            ch,
            F,
            [
                [
                    tuple(c + (u * math.cos(t) + v * math.sin(t)) * (R + rr * math.cos(a)) + n * rr * squash * math.sin(a))
                    for t in (TAU * k / sides for k in range(sides))
                ]
                for a in (TAU * (i % tube_) / tube_ for i in range(tube_ + 1))
            ],
            False,
        )

    def plate(q, fn, out, ch="Primary", nu=7, nv=6, th=0.75, edge=0.19, inner=1.0, studs=0, echo=True, ech="Accent"):
        """One lacquered plate on a surface fn(u, v). `out(p)` says which way is outside. Thin gold edges, and a second fine line inside them."""
        P = [[Vector(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        N = []
        for i in range(nu + 1):
            row = []
            for j in range(nv + 1):
                du = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]
                dv = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]
                n = du.cross(dv).normalized()
                if n.dot(out(P[i][j])) < 0:
                    n = -n
                row.append(n)
            N.append(row)
        bm = q.mesh[ch]
        top = [[bm.verts.new(P[i][j] + N[i][j] * th / 2) for j in range(nv + 1)] for i in range(nu + 1)]
        low = [[bm.verts.new(P[i][j] - N[i][j] * th / 2) for j in range(nv + 1)] for i in range(nu + 1)]
        made = []
        for i in range(nu):
            for j in range(nv):
                made.append(bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])))
                made.append(bm.faces.new((low[i][j], low[i][j + 1], low[i + 1][j + 1], low[i + 1][j])))
        ring_ = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
        for (a, c), (d_, e) in zip(ring_, ring_[1:] + ring_[:1]):
            made.append(bm.faces.new((top[a][c], low[a][c], low[d_][e], top[d_][e])))
        bmesh.ops.recalc_face_normals(bm, faces=made)
        if edge:
            L = [P[i][j] + N[i][j] * th / 2 for i, j in ring_]
            pipe(q, "Accent", L + L[:2], edge, 4, 1)
        if echo and inner:
            W = lambda i, j: P[i][j] + N[i][j] * (th / 2 + 0.02)
            ii = [1, nu - 1]
            jj = [1, nv - 1]
            for j in jj:
                pipe(q, ech, [W(i, j) for i in range(1, nu)], edge * 0.55, 3, 1)
            for i in ii:
                pipe(q, ech, [W(i, j) for j in range(1, nv)], edge * 0.55, 3, 1)
        if studs:
            for u_, v_ in ((0.16, 0.14), (0.84, 0.14), (0.16, 0.86), (0.84, 0.86), (0.5, 0.14), (0.5, 0.86))[:studs]:
                i, j = round(u_ * nu), round(v_ * nv)
                c = P[i][j] + N[i][j] * (th / 2 - 0.05)
                spun(q, "Gold", c, c + N[i][j] * 0.45, [(0, 0.34), (0.55, 0.34), (1, 0.14)], 8)
        return P, N

    def interp(tab, t):
        for (a, x), (c, y) in zip(tab, tab[1:]):
            if t <= c:
                k = max(0, (t - a) / (c - a))
                k = k * k * (3 - 2 * k) * 0.5 + k * 0.5
                return x + (y - x) * k
        return tab[-1][1]

    # ================= the forearm: five lames around an hourglass that has stopped
    d = (T - E).normalized()
    fw = Vector((0, -d.z, d.y))
    at = lambda t, x=0, y=0: E + d * t + Vector((x, 0, 0)) + fw * y
    ev = lambda a: Vector((math.cos(a), 0, 0)) + fw * math.sin(a)
    RF = [(2.6, 4.6), (7, 6.0), (12, 8.0), (17, 9.9), (21, 10.2), (23.4, 8.6)]
    axis_out = lambda p: (p - E) - d * (p - E).dot(d)
    slits = [b.node(f"slit{i}", (0, 0, 0), None, 0) for i in range(3)]

    def wrap(q, t0, t1, a0, a1, grow=0.0, flare=0.0, point=0.0, **k):
        """A lame around the forearm axis from t0 to t1 and from angle a0 to a1 (degrees). point: its lower edge comes to a tip."""

        def fn(u, v):
            a = math.radians(a0 + (a1 - a0) * v)
            tt = t0 + (t1 - t0 + point * (1 - abs(2 * v - 1))) * u
            rr = interp(RF, tt) + grow + flare * u**3 + 0.35 * math.sin(math.pi * v)
            return at(tt) + ev(a) * rr

        return plate(q, fn, axis_out, **k)

    for a0, a1 in ((43, 103), (108, 170), (176, 252), (258, 317)):
        wrap(fo, 3.0, 9.6, a0, a1, 0.0, 0.5, 1.3, studs=2, nu=8)
        wrap(fo, 9.0, 16.0, a0 + 1, a1 - 1, 0.12, 0.7, 1.6, studs=4, nu=8, ch="Primary")
        wrap(fo, 15.4, 21.6, a0, a1, 0.3, 1.0, 1.4, studs=4, nu=8)
        # a narrow raised keel with a crimson slit down the middle of every lame
        am = math.radians((a0 + a1) / 2)
        for t0, t1 in ((4.0, 8.6), (10.2, 15.0), (16.4, 20.6)):
            L = [at(t_) + ev(am) * (interp(RF, t_) + 0.95 + 0.5 * ((t_ - t0) / (t1 - t0)) ** 3) for t_ in (t0, (t0 + t1) / 2, t1)]
            pipe(fo, "Gold", L, 0.32, 6, 4)
            g_ = slits[[4.0, 10.2, 16.4].index(t0)]
            for s in (-1, 1):
                pipe(g_, "Glow", [p + ev(am + s * 0.5 * math.pi) * 0.75 - ev(am) * 0.34 for p in L], 0.16, 5, 4)
    # the rims of the open window: two heavy gold rails with rivet lugs
    for a in (40, -40):
        a = math.radians(a)
        L = [at(t_) + ev(a) * (interp(RF, t_) + 0.5) for t_ in (3.0, 7, 11, 15, 19, 22.4)]
        pipe(fo, "Accent", L, 0.5, 8, 4)
        pipe(fo, "Hardware", [p - ev(a) * 0.6 for p in L], 0.65, 8, 4)
        for p, t_ in zip(L[1:-1], (7, 11, 15, 19)):
            spun(fo, "Gold", p, p + ev(a) * 1.0, [(0, 0.68), (0.5, 0.68), (1, 0.3)], 8)
    # the hourglass
    TOP, NECK, BOT = 4.6, 13.4, 22.2
    glass = b.node("glass", (0, 0, 0), None, 0)
    sand = b.node("sand", (0, 0, 0), None, 0)
    grain = b.node("grain", (0, 0, 0), None, 0)
    spun(
        glass,
        "Glow",
        at(TOP + 0.6),
        at(BOT - 0.6),
        [(0, 2.6), (0.08, 4.0), (0.22, 4.2), (0.40, 1.8), (0.5, 0.65), (0.60, 2.4), (0.78, 5.6), (0.92, 5.5), (1, 3.8)],
        36,
    )
    spun(sand, "Glow", at(TOP + 4.2), at(NECK - 0.5), [(0, 2.4), (0.12, 2.45), (1, 0.35)], 28)
    spun(sand, "Glow", at(BOT - 4.6), at(BOT - 0.9), [(0, 0.3), (0.55, 2.6), (0.8, 4.6), (1, 4.5)], 32)
    for k in range(46):
        t_ = NECK - 0.4 + 5.0 * (k / 46) + r.uniform(-0.1, 0.1)
        a = r.uniform(0, TAU)
        c = at(t_) + ev(a) * (r.random() * (0.12 + 0.9 * (k / 46) ** 2))
        s = r.uniform(0.12, 0.3)
        spun(grain, "Glow", c - d * s, c + d * s, [(0, 0.02), (0.5, s), (1, 0.02)], 4)
    for t_, rr, s in ((TOP, 4.6, 1), (BOT, 6.6, -1)):
        spun(fo, "Hardware", at(t_ - 0.9), at(t_ + 0.9), [(0, rr - 1.2), (0.15, rr), (0.85, rr), (1, rr - 1.2)], 32)
        torus(fo, "Gold", at(t_ + s * 0.85), d, rr - 0.5, 0.34)
        torus(fo, "Accent", at(t_ - s * 0.85), d, rr - 0.5, 0.26)
    torus(fo, "Gold", at(NECK), d, 1.25, 0.45, 24)
    torus(fo, "Accent", at(NECK - 1.0), d, 1.5, 0.2, 24)
    torus(fo, "Accent", at(NECK + 1.0), d, 1.5, 0.2, 24)
    for a in (75, 180, 285):  # three turned gold posts hold the two ends
        o = ev(math.radians(a))
        pipe(fo, "Accent", [at(TOP) + o * 4.0, at(NECK) + o * 4.6, at(BOT) + o * 5.9], 0.34, 8, 8)
        for t_, rr in ((7.0, 4.2), (10.2, 4.5), (13.4, 4.6), (16.6, 5.0), (19.6, 5.55)):
            fo.ball("Gold", at(t_) + o * rr, 0.6, 12)
    spun(fo, "Hardware", at(0), at(TOP), [(0, 2.8), (1, 3.4)], 28)
    spun(fo, "Hardware", at(BOT), at(27.0), [(0, 5.6), (0.3, 6.4), (0.75, 5.0), (1, 4.0)], 36)

    # ================= the elbow: a stopped gear on each side of the drum, and a spur
    spun(
        fo,
        "Hardware",
        E + Vector((-5.4, 0, 0)),
        E + Vector((5.4, 0, 0)),
        [(0, 3.0), (0.06, 3.7), (0.2, 3.7), (0.24, 3.0), (0.76, 3.0), (0.8, 3.7), (0.94, 3.7), (1, 3.0)],
        36,
    )

    def gear(q, c, n, R, teeth, th, ch="Accent", tooth=0.7, spokes=6, hub=1.2):
        c, n = Vector(c), Vector(n).normalized()
        u = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0))
        u = (u - n * u.dot(n)).normalized()
        v = n.cross(u)
        f = frame(c, u, v)
        outline = []
        for i in range(teeth):
            a = TAU * i / teeth
            for k, rr in ((0, R - tooth), (0.14, R), (0.34, R), (0.62, R - tooth)):
                outline.append((math.cos(a + TAU / teeth * k) * rr, math.sin(a + TAU / teeth * k) * rr))
        in_ = R - tooth - 0.75
        q.loft(
            ch,
            f,
            [[(x * s, y * s, z) for x, y in outline] for s, z in ((1, -th / 2), (1, th / 2))]
            + [[(x / math.hypot(x, y) * in_, y / math.hypot(x, y) * in_, z) for x, y in outline] for z in (th / 2, -th / 2)]
            + [[(x, y, -th / 2) for x, y in outline]],
            False,
        )
        for i in range(spokes):
            a = TAU * i / spokes
            q.slab(
                ch,
                f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, -th * 0.35)),
                [(hub * 0.6, -0.32), (in_ + 0.1, -0.2), (in_ + 0.1, 0.2), (hub * 0.6, 0.32)],
                th * 0.7,
                0.08,
            )
        spun(q, "Hardware", c - n * th * 0.7, c + n * th * 0.8, [(0, hub), (0.8, hub), (1, hub * 0.7)], 20)

    elbowg = b.node("elbow", (0, 0, 0), None, 0)
    for s in (1, -1):
        gear(fo, E + X_(s * 6.0), X_(s), 4.4, 20, 0.8)
        spun(fo, "Gold", E + X_(s * 6.4), E + X_(s * 7.1), [(0, 1.25), (0.6, 1.25), (1, 0.7)], 8)
        torus(fo, "Gold", E + X_(s * 5.7), X, 2.4, 0.22, 32)
        g_ = elbowg
        torus(g_, "Glow", E + X_(s * 6.25), X, 1.85, 0.2, 32, 6)
        fo.piston(E + Vector((s * 4.0, -3.0, -2.0)), Vector((s * 4.6, -9.0, -9.5)), 0.85, 0.42)

    def horn4(q, ch, pts, radii, sides=4):
        q.horn(ch, pts, radii, sides, 0.6, X)

    for s in (0,):
        horn4(fo, "Primary", [E + Vector((0, -2.6, 0.5)), E + Vector((0, -5.4, 3.0)), E + Vector((0, -6.6, 7.0))], [1.9, 1.2, 0.05])
        pipe(fo, "Gold", [E + Vector((0, -3.0, 2.3)), E + Vector((0, -5.9, 4.0)), E + Vector((0, -6.6, 7.0))], 0.2, 6, 5)

    # ================= the upper arm: lames around a crimson rod
    ud = (E - S).normalized()
    uf = Vector((0, -ud.z, ud.y))
    if uf.y < 0:
        uf = -uf
    uat = lambda t: S.lerp(E, t)
    uev = lambda a: Vector((math.cos(a), 0, 0)) + uf * math.sin(a)

    def uwrap(t0, t1, a0, a1, r0, r1, point=0.04, **k):
        fn = lambda u, v: (
            uat(t0 + (t1 - t0 + point * (1 - abs(2 * v - 1))) * u) + uev(math.radians(a0 + (a1 - a0) * v)) * (r0 + (r1 - r0) * u + 0.45 * math.sin(math.pi * v))
        )
        return plate(up, fn, lambda p: p - S - ud * (p - S).dot(ud), **k)

    up.horn("Hardware", [S, S.lerp(E, 0.5) + Vector((0, -0.5, 0)), E], [2.8, 2.2, 2.8], 20)
    g_ = b.node("rod", (0, 0, 0), None, 0)
    pipe(g_, "Glow", [uat(0.18), uat(0.5) + Vector((0, -0.5, 0)), uat(0.84)], 2.55, 16, 6)
    for t_ in (0.2, 0.34, 0.48, 0.62, 0.76):
        c = uat(t_) + Vector((0, -0.45 * math.sin(math.pi * t_), 0))
        torus(up, "Hardware", c, ud, 2.75, 0.48, 28, 8)
        torus(up, "Accent", c + ud * 0.48, ud, 2.8, 0.14, 28, 5)
    for a0, a1 in ((-42, 42), (138, 222)):
        uwrap(0.14, 0.52, a0, a1, 4.3, 5.1, studs=4)
        uwrap(0.48, 0.80, a0 + 6, a1 - 6, 4.9, 3.9, studs=2)
    uwrap(0.18, 0.66, 62, 118, 3.9, 4.0, nv=6, studs=2)
    uwrap(0.22, 0.74, 248, 292, 4.0, 3.8, nv=6, studs=2)
    for s in (1, -1):
        up.piston(S + Vector((s * 3.6, 3.2, -2.4)), E + Vector((s * 3.8, 2.2, 2.6)), 0.85, 0.45)
        braid(
            up,
            [
                S + Vector((s * 2.6, -4.4, -0.4)),
                uat(0.4) + Vector((s * 3.0, -5.4, 0)),
                uat(0.72) + Vector((s * 3.4, -4.8, 0)),
                E + Vector((s * 3.0, -2.6, 2.4)),
            ],
            0.4,
            "Gold",
            "Hardware",
        )

    # ================= the shoulder: four overlapping lames, and on their face the escapement that runs the clock
    spun(
        up,
        "Hardware",
        (-10.8, S.y, S.z),
        (5.4, S.y, S.z),
        [(0, 4.2), (0.07, 4.7), (0.2, 4.7), (0.24, 3.6), (0.74, 4.0), (0.78, 5.0), (0.96, 5.0), (1, 4.2)],
        40,
    )
    for x_ in (-9.2, -3.6):
        torus(up, "Gold", (x_, S.y, S.z), X, 4.6, 0.3, 40, 8)
    for i in range(12):
        a = TAU * i / 12
        c = Vector((-7.4, S.y + math.cos(a) * 4.4, S.z + math.sin(a) * 4.4))
        spun(up, "Gold", c, c - Vector((0.7, 0, 0)), [(0, 0.4), (0.7, 0.4), (1, 0.26)], 6)

    def arch(x0, z0, xm, zm, x1, z1, wy0, wym, wy1, tipy=1.6):
        def fn(u, v):
            x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * xm + u * u * x1
            z = (1 - u) ** 2 * z0 + 2 * u * (1 - u) * zm + u * u * z1
            w = (1 - u) ** 2 * wy0 + 2 * u * (1 - u) * wym + u * u * wy1
            a = (v - 0.5) * 2
            return Vector((x - 1.7 * a * a, S.y + a * w, z - 2.0 * a * a + (-tipy * (1 - abs(a))) * u**4))

        return fn

    outw = lambda p: p - Vector((0, S.y, 26))
    for i, args in enumerate(
        (
            (-5.6, 36.0, 1.0, 39.0, 7.4, 36.0, 5.0, 6.4, 7.4),
            (-0.8, 36.0, 7.6, 37.4, 10.0, 31.2, 6.8, 9.0, 9.2),
            (5.0, 33.6, 10.2, 31.8, 10.4, 26.0, 8.0, 9.4, 8.6),
            (7.0, 28.8, 10.4, 26.0, 9.8, 20.4, 7.4, 7.8, 5.2),
        )
    ):
        P, N = plate(up, arch(*args), outw, nu=8, nv=8, th=0.9, edge=0.26, studs=4, ch="Primary" if i % 2 == 0 else "Secondary")
        pipe(up, "Gold", [P[j][4] + N[j][4] * 0.6 for j in range(9)], 0.26, 4, 1)

    # three swept blades fan out behind and above: the force of the blow, leaving through the shoulder
    def fang(q, pts, w, n=(1, 0, 0)):
        pts = [Vector(p) for p in pts]
        n = Vector(n).normalized()
        side = (pts[-1] - pts[0]).cross(n).normalized()
        P2 = _curve(pts, 5)
        m = len(P2) - 1
        rings = []
        for i, p in enumerate(P2):
            t_ = i / m
            ww = w * (1 - t_**1.6) + 0.05
            rings.append(
                [tuple(p + side * x + n * z) for x, z in ((-ww, 0), (-ww * 0.35, 0.45), (ww * 0.45, 0.3), (ww, 0), (ww * 0.45, -0.3), (-ww * 0.35, -0.45))]
            )
        q.loft("Primary", F, rings)
        for k in (-1, 1):
            pipe(q, "Accent", [p + side * k * (w * (1 - (i / m) ** 1.6) + 0.05) for i, p in enumerate(P2)], 0.2, 5, 1)
        for s in (1, -1):
            pipe(q, "Gold", [p + n * s * 0.47 for p in P2[: int(m * 0.7)]], 0.13, 5, 1)
        spun(
            q,
            "Hardware",
            pts[0] - (pts[1] - pts[0]).normalized() * 1.0,
            pts[0] + (pts[1] - pts[0]).normalized() * 1.2,
            [(0, 0.6), (0.3, w * 0.8), (1, w * 0.75)],
            10,
        )

    fang(up, ((-4.0, -9.0, 33.0), (-5.6, -13.0, 35.6), (-7.0, -15.6, 38.4)), 1.4, (1, 0.25, 0))
    # a great dial that broke at the hit: five pieces of its rim hang behind the shoulder, still in their order
    DC = Vector((8.6, -1.2, 26.4))
    dp = lambda a, rr, x=0.0: DC + Vector((x, math.cos(a) * rr, math.sin(a) * rr))
    halo = b.node("halo", (0, 0, 0), None, 0.02)
    halog = b.node("halog", (0, 0, 0), None, 0)
    for i, (a0, a1, off, tilt) in enumerate(((68, 96, 0.2, 0.0), (101, 133, 0.9, 0.3), (137, 166, 0.4, -0.2), (171, 206, 1.3, 0.5), (212, 236, 0.8, -0.4))):
        C_ = Vector()
        q = halo

        def band(ch, r0, r1, x0, x1):
            q.loft(
                ch,
                F,
                [
                    [tuple(dp(math.radians(a0 + (a1 - a0) * k / 8), rr + off, x + tilt) - C_) for rr, x in ((r0, x0), (r1, x0), (r1, x1), (r0, x1))]
                    for k in range(9)
                ],
            )

        band("Primary", 10.4, 13.0, -0.4, 0.4)
        band("Accent", 10.1, 10.42, -0.55, 0.55)
        band("Accent", 12.98, 13.3, -0.55, 0.55)
        for k, ad in enumerate(range(a0 + 3, a1 - 1, 5)):
            a = math.radians(ad)
            e = Vector((0, math.cos(a), math.sin(a)))
            t_ = Vector((0, -math.sin(a), math.cos(a)))
            for sx in (1, -1):
                f = face(dp(a, 11.7 + off, tilt + sx * 0.38) - C_, t_, e, (sx, 0, 0))
                if ad % 15 < 5:
                    q.slab("Gold", f, [(-0.3, -1.0), (0.3, -1.0), (0.65, 0.7), (0, 1.15), (-0.65, 0.7)], 0.3, 0.08)
                else:
                    q.slab("Gold", f, box(-0.11, -0.6, 0.11, 0.6, 0.03), 0.2, 0.04)
        g_ = halog
        pipe(g_, "Glow", [dp(math.radians(a0 + 2 + (a1 - a0 - 4) * k / 8), 9.65 + off, tilt) - C_ for k in range(9)], 0.16, 4, 1)
        pipe(g_, "Glow", [dp(math.radians(a), 10.45 + off, tilt) - C_ for a in (a0 - 0.2,)] + [dp(math.radians(a0 - 0.2), 12.95 + off, tilt) - C_], 0.2, 4, 1)
        pipe(g_, "Glow", [dp(math.radians(a1 + 0.2), 10.45 + off, tilt) - C_, dp(math.radians(a1 + 0.2), 12.95 + off, tilt) - C_], 0.2, 4, 1)
    # the escapement
    WC = Vector((11.3, S.y, 28.4))
    spun(up, "Hardware", WC - X_(2.4), WC - X_(0.9), [(0, 3.6), (0.6, 4.0), (1, 3.4)], 32)
    spun(up, "Hardware", WC - X_(1.4), WC - X_(0.55), [(0, 5.5), (0.7, 5.5), (1, 5.2)], 48)
    torus(up, "Gold", WC - X_(0.55), X, 5.55, 0.3, 56, 8)
    g_ = b.node("dial", (0, 0, 0), None, 0)
    torus(g_, "Glow", WC - X_(0.45), X, 2.3, 0.16, 40, 6)
    for i in range(24):
        a = TAU * i / 24
        e = Vector((0, math.cos(a), math.sin(a)))
        up.slab(
            "Gold", face(WC - X_(0.55) + e * 4.9, e.cross(Vector((1, 0, 0))), e, (1, 0, 0)), box(-0.08, -0.3, 0.08, 0.3 if i % 6 else 0.5, 0.02), 0.16, 0.03
        )
    wheel = b.node("wheel", WC, None, 0.02)

    def ratchet(q, R, teeth, th):
        f = frame((0, 0, 0), Y, Z)
        outline = []
        for i in range(teeth):
            a = TAU * i / teeth
            for k, rr in ((0, R - 1.0), (0.55, R), (0.68, R - 0.9)):
                outline.append((math.cos(a + TAU / teeth * k) * rr, math.sin(a + TAU / teeth * k) * rr))
        in_ = R - 1.6
        q.loft(
            "Accent",
            f,
            [[(x, y, z) for x, y in outline] for z in (0, th)]
            + [[(x / math.hypot(x, y) * in_, y / math.hypot(x, y) * in_, z) for x, y in outline] for z in (th, 0)]
            + [[(x, y, 0) for x, y in outline]],
            False,
        )
        for i in range(6):
            q.slab("Accent", f @ Matrix.Rotation(TAU * i / 6, 4, "Z"), [(0.5, -0.34), (in_ + 0.1, -0.16), (in_ + 0.1, 0.16), (0.5, 0.34)], th * 0.8, 0.08)

    ratchet(wheel, 4.3, 24, 0.5)
    spun(wheel, "Gold", Vector((0, 0, 0)), Vector((1.0, 0, 0)), [(0, 1.1), (0.5, 1.1), (0.55, 0.8), (1, 0.55)], 20)
    jewel = b.node("jewel", WC + X_(1.0), None, 0)
    jewel.turned("Glow", Vector((0, 0, 0)), Vector((0.5, 0, 0)), [(0, 0.55), (0.6, 0.42), (1, 0.05)], 12)
    anch = b.node("anchor", WC + Vector((0.9, 0, 6.6)), None, 0.03)
    for s in (1, -1):
        anch.horn("Gold", [(0, 0, 0), (0, s * 2.2, -0.5), (0, s * 3.7, -1.9), (0, s * 3.5, -3.1)], [0.55, 0.42, 0.36, 0.08], 6, 0.6, X)
        spun(anch, "Red", Vector((-0.2, s * 3.55, -2.6)), Vector((0.45, s * 3.55, -2.6)), [(0, 0.34), (1, 0.3)], 8)
    spun(anch, "Hardware", (-0.5, 0, 0), (0.6, 0, 0), [(0, 0.9), (0.8, 0.9), (1, 0.6)], 16)
    anch.horn("Gold", [(0, 0, 0), (0, 0, 1.6), (0, 0, 2.6)], [0.4, 0.25, 0.05], 6)
    up.horn("Hardware", [(8.4, S.y, 35.2), (11.0, S.y, 35.4), (12.0, S.y, 35.0)], [0.7, 0.55, 0.45], 8)

    # ================= the hand
    k_ = math.radians(11)
    D = Vector((0, math.sin(k_), -math.cos(k_)))
    Fh = Vector((0, math.cos(k_), math.sin(k_)))
    H = lambda x, f, d_: T + Vector((x * 1.1, 0, 0)) + Fh * (f * 0.97) + D * d_

    def block(q, ch, pts):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    def piece(q, ch, x, w, a, b_, t0, t1, c=0.6, cut=0.25):
        a, b_ = Vector(a), Vector(b_)
        u = (b_ - a).normalized()
        v = Vector((u.y, -u.x))
        pts = []
        for at_, t, e in ((a - u * cut, t0, 0.72), (a + u * 0.6, t0, 1), (b_ - u * 0.7, t1, 1), (b_ + u * cut, t1, 0.72)):
            for sv in (-1, 1):
                for sx, wt in ((w / 2, t - c), (w / 2 - c, t), (-w / 2 + c, t), (-w / 2, t - c)):
                    p_ = at_ + v * sv * wt / 2 * e
                    pts.append(H(x + sx * (1 if e == 1 else 0.86), p_.x, p_.y))
        block(q, ch, pts)

    def hplate(q, x, w, a, b_, lift, bow=0.45, point=0.7, **k):
        """A lame on the outside of one finger bone: from a to b in the (f, d) plane, raised by `lift`."""
        a, b_ = Vector(a), Vector(b_)
        u = (b_ - a).normalized()
        v = Vector((u.y, -u.x))
        if v.dot((a + b_) / 2 - Vector((2.5, 13))) < 0:
            v = -v

        def fn(uu, vv):
            s = 2 * vv - 1
            p = a + u * ((b_ - a).length * uu + point * (1 - abs(s)) * uu) + v * (lift - bow * s * s + 0.25 * uu**3)
            return H(x + s * w / 2, p.x, p.y)

        n3 = (Fh * v.x + D * v.y).normalized()
        return plate(q, fn, lambda p: n3, **k)

    spun(ha, "Hardware", T + Vector((0, 0, 1.4)), H(0, 0, 3.0), [(0, 4.6), (0.3, 6.2), (1, 6.6)], 36)
    block(
        ha,
        "Hardware",
        [
            H(sx * w, f, d_)
            for d_, w, f0, f1 in ((1.6, 6.0, -4.6, 4.0), (4.0, 9.0, -7.0, 5.0), (10.5, 10.4, -7.6, 5.6), (13.2, 9.6, -5.4, 4.8))
            for f in (f0, f1)
            for sx in (-1, 1)
        ],
    )
    joints = b.node("joints", (0, 0, 0), None, 0)
    FX4 = (-8.1, -2.7, 2.7, 8.1)
    for i, x in enumerate(FX4):
        o = (-0.6, 0.15, 0.3, -0.45)[i]
        A, B_, C_, Dd = (3.4, 8.0 + o), (9.0, 13.6 + o), (6.0, 19.2 + o), (-0.8, 17.4 + o)
        piece(ha, "Hardware", x, 4.7, A, B_, 5.0, 5.2)
        piece(ha, "Hardware", x, 4.4, B_, C_, 4.9, 4.2)
        piece(ha, "Hardware", x, 4.2, C_, Dd, 3.9, 3.4)
        hplate(ha, x, 4.9, (3.6, 7.4 + o), (8.3, 12.4 + o), 2.95, nu=4, nv=4, th=0.7, edge=0.25, echo=False)
        hplate(ha, x, 4.7, (9.3, 14.6 + o), (6.6, 18.8 + o), 2.55, nu=4, nv=4, th=0.7, edge=0.25)
        hplate(ha, x, 4.3, (5.2, 19.1 + o), (0.2, 17.6 + o), 2.1, nu=4, nv=4, th=0.6, edge=0.22, echo=False)
        # joint pins and the light that sits in every joint
        for (f_, d_), rr in ((B_, 1.25), (C_, 1.1)):
            for s in (-1, 1):
                spun(ha, "Accent", H(x + s * 2.15, f_, d_), H(x + s * 2.6, f_, d_), [(0, rr), (0.7, rr), (1, rr * 0.6)], 14)
        g_ = joints
        for f_, d_ in (B_, None) if False else ((9.55, 13.9 + o), (6.3, 19.55 + o)):
            pipe(g_, "Glow", [H(x - 1.9, f_, d_), H(x + 1.9, f_, d_)], 0.42, 8, 1)
        # the knuckle: a blunt anvil of black steel in a gold collar, with a crimson eye
        c = H(x, 10.5, 12.9 + o)
        n = (Fh * 0.84 + D * 0.54).normalized()
        u = Vector((1, 0, 0))
        v = n.cross(u)
        f = face(c, u, v, n)
        q = ha
        q.slab("Primary", f, box(-2.25, -2.1, 2.25, 2.1, 0.8), 1.15, 0.3)
        q.band("Gold", f, box(-2.25, -2.1, 2.25, 2.1, 0.8), 0.04, 0.46, 1.15, 0.18)
        q.loft(
            "Detail",
            f @ Matrix.Translation((0, 0, 1.0)),
            [[(x_ * s_, y_ * s_, z) for x_, y_ in box(-1.5, -1.4, 1.5, 1.4, 0.55)] for s_, z in ((1, 0), (0.85, 1.0), (0.55, 1.7))],
        )
        q.band("Gold", f @ Matrix.Translation((0, 0, 1.0)), box(-0.95, -0.9, 0.95, 0.9, 0.35), -0.02, 0.28, 1.6, 0.2)
        g_.turned("Glow", c + n * 2.45, c + n * 3.05, [(0, 0.55), (1, 0.12)], 8)
        # a gold tendon rod up the back of the hand
        ha.piston(H(x * 0.82, 6.0, 2.6), H(x, 6.9, 7.6 + o), 0.45, 0.42)
    for x, a, b_, t0, t1 in ((-9.4, (-1.8, 4.0), (5.6, 9.6), 5.0, 4.6), (-9.0, (5.8, 10.2), (6.4, 16.0), 4.0, 3.2)):
        piece(ha, "Hardware", x, 4.2, a, b_, t0, t1)
        hplate(ha, x, 4.4, (a[0] + 0.8, a[1]), (b_[0] + 0.8, b_[1]), t1 / 2 + 0.35, nu=4, nv=4, th=0.6, edge=0.15, echo=False)

    # the back of the hand: a great lame with a sunk crimson seal, and two smaller ones on the sides
    def backfn(u, v):
        s = 2 * v - 1
        return H(s * (8.6 + 1.6 * u), 6.1 + 0.9 * math.sin(math.pi * u) - 1.1 * s * s, 2.6 + u * 6.2 + 1.3 * (1 - abs(s)) * u)

    P, N = plate(ha, backfn, lambda p: Fh, nu=6, nv=8, th=0.8, edge=0.24, studs=6)
    c = H(0, 7.6, 5.6)
    spun(ha, "Hardware", c - Fh * 0.3, c + Fh * 0.65, [(0, 2.5), (0.8, 2.5), (1, 2.1)], 28)
    torus(ha, "Gold", c + Fh * 0.65, Fh, 2.2, 0.3, 40)
    g_ = b.node("seal", (0, 0, 0), None, 0)
    torus(g_, "Glow", c + Fh * 0.66, Fh, 1.35, 0.22, 32, 6)
    g_.turned("Glow", c + Fh * 0.6, c + Fh * 1.1, [(0, 0.7), (1, 0.2)], 6)
    for sx in (1, -1):

        def sidefn(u, v, sx=sx):
            s = 2 * v - 1
            return H(sx * (9.9 + 0.9 * math.sin(math.pi * v) * math.sin(math.pi * u)), s * 5.6 - 0.8, 3.6 + u * 8.6 + 1.6 * (1 - abs(s)) * u)

        plate(ha, sidefn, lambda p, sx=sx: Vector((sx, 0, 0)), nu=5, nv=6, th=0.7, edge=0.2, studs=4)
        c = H(sx * 10.9, -0.8, 7.6)
        gear(ha, c, (sx, 0, 0), 2.5, 14, 0.45, tooth=0.45, spokes=5, hub=0.7)

    def heelfn(u, v):
        s = 2 * v - 1
        return H(s * 8.8, -8.4 - 0.8 * math.sin(math.pi * u) + 1.2 * s * s, 3.4 + u * 8.0 + 1.4 * (1 - abs(s)) * u)

    plate(ha, heelfn, lambda p: -Fh, nu=5, nv=6, th=0.8, edge=0.22, studs=4)
    g_ = b.node("palm", (0, 0, 0), None, 0)
    for x in (-5.4, 0, 5.4):
        pipe(g_, "Glow", [H(x, -9.6, 4.4), H(x, -10.4, 7.4), H(x, -9.4, 10.6)], 0.24, 6, 4)

    # ================= the clock ring at the wrist
    CC = T + Vector((0, -0.1, 1.3))
    clock = b.node("clock", CC, (math.radians(-13), math.radians(14), 0), 0.02)
    clockg = b.node("clockg", CC, (math.radians(-13), math.radians(14), 0), 0)

    def flatring(q, ch, r0, r1, z0, z1, n=64):
        q.loft(
            ch,
            F,
            [[(math.cos(TAU * k / n) * rr, math.sin(TAU * k / n) * rr, z) for k in range(n)] for rr, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1), (r0, z0))],
            False,
        )

    flatring(clock, "Primary", 9.6, 12.4, -0.35, 0.35)
    flatring(clock, "Accent", 9.35, 9.7, -0.5, 0.5)
    flatring(clock, "Accent", 12.3, 12.7, -0.5, 0.5)
    for i in range(60):
        a = TAU * i / 60
        e = Vector((math.cos(a), math.sin(a), 0))
        t_ = Vector((-math.sin(a), math.cos(a), 0))
        if i % 5:
            clock.slab("Gold", face(e * 11.3 + Vector((0, 0, 0.33)), t_, e, (0, 0, 1)), box(-0.08, -0.45, 0.08, 0.45, 0.02), 0.14, 0.02)
            clock.slab("Gold", face(e * 12.68, t_, Vector((0, 0, 1)), e), box(-0.08, -0.3, 0.08, 0.3, 0.02), 0.14, 0.02)
        else:
            big = i % 15 == 0
            f = face(e * 11.35, t_, e, (0, 0, 1))
            w = 0.75 if big else 0.5
            for s in (1, -1):
                g2 = face(e * 11.35 + Vector((0, 0, s * 0.33)), t_, e, (0, 0, s))
                clock.slab("Gold", g2, [(-w * 0.45, -0.9), (w * 0.45, -0.9), (w, 1.2), (0, 1.7 if big else 1.4), (-w, 1.2)], 0.28, 0.07)
                clock.slab("Red", g2 @ Matrix.Translation((0, 0, 0.27)), [(-w * 0.14, -0.6), (w * 0.14, -0.6), (w * 0.34, 0.9), (-w * 0.34, 0.9)], 0.08, 0.02)
            clock.slab("Primary", face(e * 12.66, t_, Vector((0, 0, 1)), e), box(-w, -0.85, w, 0.85, 0.3), 0.5, 0.14)
            clock.slab("Red", face(e * 13.14, t_, Vector((0, 0, 1)), e), box(-0.14, -0.5, 0.14, 0.5, 0.08), 0.08, 0.02)
    # the mark it can never reach: a gold pointer fixed to the forearm, one step past twelve
    for a in (8,):
        o = ev(math.radians(a))
        fo.horn("Gold", [at(21.4) + o * 10.4, at(23.6) + o * 12.0, at(25.4) + o * 11.6], [0.7, 0.45, 0.03], 6)

    # ================= the shock wave that stands around the knuckles, and the pieces that hang
    n = (Fh * 0.88 + D * 0.48).normalized()
    KC = H(0, 8.2, 10.6)
    u = Vector((1, 0, 0))
    v = n.cross(u).normalized()
    wave = b.node("wave", KC, None, 0)
    waveb = b.node("waveb", KC, None, 0)

    def shards_ring(q, ch, R, depth, count, lean, seed, w_r, gold=False, th=0.22):
        dd = random.Random(seed)
        a = 0.0
        while a < TAU - 0.1:
            span_ = min(dd.uniform(0.6, 1.5) * TAU / count, TAU - a - 0.03)
            gap = 0.035
            m = 6
            inner, outer = [], []
            for i in range(m + 1):
                t_ = a + gap + (span_ - 2 * gap) * i / m
                j = 1 - abs(2 * i / m - 1)
                inner.append((t_, R - w_r * 0.5 * (0.3 + j * 0.7)))
                outer.append((t_, R + w_r * 0.5 * (0.3 + j * 0.7) + (dd.uniform(0.4, 1.0) if i in (2, 4) and dd.random() < 0.6 else 0)))

            def P_(t_, rr, z):
                return u * math.cos(t_) * rr + v * math.sin(t_) * rr + n * (z + lean * (rr - R))

            rings = [[tuple(P_(t_, ri, -th / 2)), tuple(P_(t_, ro, 0)), tuple(P_(t_, ri, th / 2))] for (t_, ri), (_, ro) in zip(inner, outer)]
            q.loft(ch, F, rings)
            if gold:
                pipe(q, "Accent", [P_(t_, ro, 0) for t_, ro in outer], 0.13, 4, 1)
            a += span_

    shards_ring(wave, "Glow", 11.0, 0, 9, -0.10, 1, 0.55)
    shards_ring(waveb, "Primary", 11.9, 0, 11, -0.45, 2, 0.8, True, 0.5)
    shards_ring(wave, "Glow", 12.7, 0, 16, -0.8, 3, 0.3)
    dd_ = random.Random(5)
    for i in range(22):
        a = TAU * (i + dd_.uniform(-0.3, 0.3)) / 22
        e = u * math.cos(a) + v * math.sin(a)
        tg = -u * math.sin(a) + v * math.cos(a)
        L_ = dd_.uniform(2.2, 5.6)
        w_ = dd_.uniform(0.25, 0.65)
        base = e * 11.2 - n * 0.5
        tip = e * (11.7 + dd_.uniform(0.0, 0.9)) - n * (0.5 + L_)
        wave.loft(
            "Glow",
            F,
            [
                [tuple(base - tg * w_), tuple(base - e * 0.22), tuple(base + tg * w_), tuple(base + e * 0.22)],
                [tuple(tip - tg * 0.03), tuple(tip - e * 0.02), tuple(tip + tg * 0.03), tuple(tip + e * 0.02)],
            ],
        )
    rr_ = random.Random(77)
    debris = b.node("debris", (0, 0, 0), None, 0.02)
    debrisg = b.node("debrisg", (0, 0, 0), None, 0)

    def chip(at_, rot, size, hot):
        """A broken piece of lame, hanging where it was flung: a black plate with a gold rim, and a hot crack in the big ones."""
        M_ = Matrix.Translation(at_) @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[2], 4, "Z")
        m = rr_.randint(4, 5)
        o = [
            (
                math.cos(TAU * i / m + rr_.uniform(-0.3, 0.3)) * size * rr_.uniform(0.5, 1.25),
                math.sin(TAU * i / m + rr_.uniform(-0.3, 0.3)) * size * 0.7 * rr_.uniform(0.6, 1.2),
            )
            for i in range(m)
        ]
        f = M_ @ frame((0, 0, 0), Y, Z)
        th = min(0.3, size * 0.18)
        debris.loft("Primary", f, [[(x * s_, y * s_, z) for x, y in o] for s_, z in ((0.82, -th), (1, -th * 0.4), (1, th * 0.4), (0.82, th))])
        pipe(debris, "Accent", [f @ Vector((x, y, th * 0.5)) for x, y in o + o[:2]], 0.1 if size < 1.5 else 0.15, 3, 1)
        if hot:
            for sx in (-1, 1):
                pipe(
                    debrisg,
                    "Glow",
                    [
                        f @ Vector((-size * 0.6, -size * 0.2, sx * (th + 0.03))),
                        f @ Vector((0, size * 0.12, sx * (th + 0.03))),
                        f @ Vector((size * 0.5, -size * 0.05, sx * (th + 0.03))),
                    ],
                    0.11,
                    3,
                    1,
                )

    spots = [
        (11.8, -9.0, 4.0, 2.4),
        (12.4, -4.6, -6.0, 1.7),
        (11.2, -11.6, -9.0, 2.2),
        (8.0, -12.4, -20.0, 2.7),
        (-11.4, -9.0, -6.0, 2.2),
        (-9.6, -12.0, -19.0, 1.9),
        (2.0, -12.8, -13.0, 1.7),
        (12.4, -10.4, -27.0, 1.7),
        (11.4, -7.0, 14.0, 1.8),
        (-10.6, -11.6, 9.0, 1.5),
        (4.6, -13.2, -30.0, 1.4),
        (12.6, 7.0, -9.0, 1.2),
    ]
    for x, y, z, s_ in spots:
        chip((x, y, z), [rr_.uniform(-0.6, 0.6) for _ in range(3)], s_, True)
    # the finer pieces thin out from the point of the hit, up and back
    for i in range(40):
        k = i / 40
        a = rr_.uniform(0, TAU)
        z = -27 + k * 36 + rr_.uniform(-3, 3)
        rad = rr_.uniform(9.4, 13.2) - k * 1.6
        y = -5.5 - 6.5 * math.sin(math.pi * min(1, k * 1.25)) + rr_.uniform(-2.5, 2.5) + max(0, math.sin(a)) * 3
        chip(
            (math.cos(a) * rad, min(y, -7.0 + abs(math.cos(a)) * 1.0), z),
            [rr_.uniform(-1.4, 1.4) for _ in range(3)],
            rr_.uniform(0.35, 1.15) * (1.15 - 0.5 * k),
            i % 5 == 0,
        )
    b.spots["wave"] = [list(KC), list(n)]
    b.shine = dict(
        Primary=(0.82, 0.2),
        Secondary=(0.75, 0.3),
        Accent=(0.95, 0.22),
        Hardware=(0.65, 0.42),
        Detail=(0.9, 0.3),
        Copper=(0.9, 0.3),
        Red=(0.4, 0.3),
        Gold=(0.95, 0.18),
        Ivory=(0.15, 0.4),
    )

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes if n not in GONE]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    fit = b._fit

    def press(objects):
        free = [o for o in objects if re.sub(r"\.\d+$", "", o.name) in LOOSE_MESHES]
        fit([o for o in objects if o not in free])
        for o in free:
            o.data.transform(Matrix.Diagonal((*b.squeezed, 1)))

    b._fit = press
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
