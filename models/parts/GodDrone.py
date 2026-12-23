"""God drone, "Guardian Angel". (Seraph set): wheels within wheels around one soft flame, four armor feathers, a slim gold gun. y forward, floats upright"""

from kit.specials import *  # noqa: F403

GRADE = "God"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.9, -5.4)
PAINTS = dict(Primary="#ece9e2", Secondary="#1e4fb8", Accent="#dca532", Hardware="#1a1c24", Detail="#ffe29a")
# Two of the wheels turn in the game, each in one white mesh, so SHADES paints their gold rails and blue plates.
MESHES = {
    "Primary.HaloA": [("ring0", None)],
    "Primary.HaloB": [("ring1", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Hardware"))],
    "Accent": [("*", ("Accent", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
# A gold glow starts pinker than it looks, because Neon by day shifts it to yellow.
GLOW = "#ffa880"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _wheel(radius, wide, thick, plates, plane):
    """The colors of a turning wheel, as shares of its white paint: gold rails and bearings, blue plates let into the band."""
    gold, blue = (0.85, 0.46, 0.04), (0.004, 0.03, 0.42)

    def shade(at, _normal):
        far, around, off = plane(at)
        if abs(far - radius) > wide / 2 - 0.16:
            return gold
        share = (around / (math.tau / plates)) % 1
        if abs(off) > thick / 2 + 0.02 and 0.12 < share < 0.88:
            return blue
        return 1.0

    return shade


def _flame(at):
    # White-gold at the root, gold in the middle, amber at the tip, with tongues that wind up.
    way = 0.9 - (at.z + 1.25) / 3.4 + 0.2 * math.sin(3 * math.atan2(at.y, at.x) + 3.6 * at.z)
    return [(1.0, 0.36, 0.02), (1.0, 0.55, 0.08), (1.0, 0.76, 0.28), (1.0, 0.95, 0.7)], way


SHADES = {
    "Primary.HaloA": _wheel(4.45, 0.8, 0.72, 8, lambda at: (math.hypot(at.x, at.z), math.atan2(at.z, at.x), at.y)),
    "Primary.HaloB": _wheel(3.5, 0.66, 0.62, 6, lambda at: (math.hypot(at.y, at.z), math.atan2(at.y, at.z), at.x)),
    "Glow": lit(GLOW, _flame),
}


def build():

    b = Remake("GodDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    _nd = b.node

    def _flat(*a, **k):
        q_ = _nd(*a, **k)
        q_.bevel = 0
        return q_

    b.node = _flat
    V_ = Vector

    def zs(q, ch, z0, z1, prof, n=24, x=0, y=0):
        spun(q, ch, (x, y, z0), (x, y, z1), prof, n)

    def ys(q, ch, y0, y1, prof, n=20, x=0, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), prof, n)

    def circ(c, u, v, r, n=28):
        return [V_(c) + V_(u) * math.cos(TAU * i / n) * r + V_(v) * math.sin(TAU * i / n) * r for i in range(n + 1)]

    def wheel(name, R, w, th, u, v, blue, bear, teeth):
        """One heavy wheel in the plane u, v: a white enamel band between gold rails, blue plates let in, bearing houses, bolts."""
        q = b.node(name, (0, 0, 0), None, 0)
        u, v = V_(u), V_(v)
        n = u.cross(v)
        E = lambda a: (u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a))

        def band(ch, r0, r1, h0, h1, c, a0=0.0, a1=TAU, m=64):
            sec = [(r0 + c, h0), (r1 - c, h0), (r1, h0 + c), (r1, h1 - c), (r1 - c, h1), (r0 + c, h1), (r0, h1 - c), (r0, h0 + c)]
            rings = [[tuple(E(a0 + (a1 - a0) * j / m)[0] * r + n * h) for r, h in sec] for j in range(m + 1)]
            q.loft(ch, F, rings)

        band("Primary", R - w / 2 + 0.08, R + w / 2 - 0.08, -th / 2, th / 2, 0.12)
        for s in (1, -1):
            band("Accent", R + w / 2 - 0.14, R + w / 2 + 0.03, s * th / 2 - 0.1, s * th / 2 + 0.1, 0.04)
            band("Accent", R - w / 2 - 0.03, R - w / 2 + 0.14, s * th / 2 - 0.1, s * th / 2 + 0.1, 0.04)
            band("Hardware", R - w / 2 + 0.15, R - w / 2 + 0.25, s * (th / 2 - 0.02) - 0.06, s * (th / 2 - 0.02) + 0.06, 0.02)
            band("Hardware", R + w / 2 - 0.25, R + w / 2 - 0.15, s * (th / 2 - 0.02) - 0.06, s * (th / 2 - 0.02) + 0.06, 0.02)
        for i in range(blue):
            a = TAU * (i + 0.5) / blue
            d = math.pi / blue * 0.58
            for s in (1, -1):
                band(
                    "Accent", R - w * 0.3, R + w * 0.3, s * th / 2 - 0.03, s * th / 2 + 0.09, 0.03, a - d - 0.03, a + d + 0.03, 8
                ) if False else None
                band("Secondary", R - w * 0.24, R + w * 0.24, s * (th / 2 + 0.03) - 0.08, s * (th / 2 + 0.03) + 0.08, 0.04, a - d, a + d, 8)
                e, t = E(a)
                q.ball("Detail", tuple(e * R + n * s * (th / 2 + 0.14)), w * 0.13, 8)
                for ea in (a - d - 0.07, a + d + 0.07):
                    e, t = E(ea)
                    spun(q, "Detail", e * R + n * s * th * 0.45, e * R + n * s * (th * 0.5 + 0.12), [(0, 0.13), (0.6, 0.12), (1, 0.05)], 8)
        for i in range(bear):
            a = TAU * i / bear
            e, t = E(a)
            band("Hardware", R - w / 2 - 0.06, R + w / 2 + 0.06, -th / 2 - 0.1, th / 2 + 0.1, 0.08, a - 0.2 / R, a + 0.2 / R, 3)
            for s in (1, -1):
                c = e * R + n * s * (th / 2 + 0.05)
                spun(q, "Accent", c, c + n * s * 0.3, [(0, w * 0.52), (0.35, w * 0.56), (0.6, w * 0.44), (1, w * 0.34)], 18)
                spun(q, "Detail", c + n * s * 0.28, c + n * s * 0.46, [(0, w * 0.2), (0.7, w * 0.2), (1, w * 0.1)], 6)
                for k in range(6):
                    aa = TAU * k / 6
                    o = e * math.cos(aa) * w * 0.42 + t * math.sin(aa) * w * 0.42
                    spun(q, "Hardware", c + o + n * s * 0.2, c + o + n * s * 0.34, [(0, 0.055), (1, 0.045)], 6)
        for i in range(teeth):
            a = TAU * i / teeth
            if min(abs((a - TAU * k / bear + math.pi) % TAU - math.pi) for k in range(bear)) < 0.34 / R + 0.03:
                continue
            e, t = E(a)
            c = e * (R + w / 2 + 0.02)
            q.loft(
                "Accent",
                F,
                [
                    [tuple(c + t * 0.11 * sx + n * 0.14 * sz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                    [tuple(c + e * 0.17 + t * 0.06 * sx + n * 0.09 * sz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                ],
            )
        return q

    wheel("ring0", 4.45, 0.8, 0.72, X, Z, 8, 4, 56)
    wheel("ring1", 3.5, 0.66, 0.62, Z, Y, 6, 4, 0)
    wheel("ring2", 2.66, 0.54, 0.52, X, Y, 4, 4, 0)
    # ---- the flame in its gold cage
    zs(p, "Accent", -2.25, -1.45, [(0, 0.12), (0.15, 0.55), (0.35, 0.38), (0.6, 0.6), (0.85, 1.32), (1, 1.42)], 24)
    zs(p, "Detail", -1.5, -1.3, ring(0.95, 1.5, 0.2, 0.05), 28)
    zs(p, "Primary", -1.62, -1.42, ring(0.5, 1.2, 0.2, 0.05), 24)
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        e = V_((math.cos(a), math.sin(a), 0))
        P_ = lambda r, z: e * r + V_((0, 0, z))
        pts = [P_(1.36, -1.4), P_(1.72, -0.55), P_(1.62, 0.55), P_(1.05, 1.45), P_(0.38, 1.95)]
        pipe(p, "Accent", pts, lambda u: 0.13 - 0.04 * u, 8, 6)
        p.ball("Detail", tuple(P_(1.82, -0.1)), 0.17, 8)
        p.ball("Secondary", tuple(P_(1.55, 0.75)), 0.12, 8)
        pipe(p, "Detail", [P_(1.36, -1.4), e.lerp(V_((-e.y, e.x, 0)), 0.25) * 1.55 + V_((0, 0, -0.75)), P_(1.73, -0.1)], 0.06, 5, 5)
    for z, r in ((-0.1, 1.78), (1.45, 1.08)):
        pipe(p, "Accent", circ((0, 0, z), X, Y, r, 32), 0.085, 6, 1)
    zs(p, "Accent", 1.85, 2.2, [(0, 0.5), (0.3, 0.55), (0.6, 0.25), (1, 0.14)], 16)
    p.ball("Detail", (0, 0, 2.22), 0.17, 10)
    fl = b.node("flame", (0, 0, -1.25), None, 0)

    def lathe(q, ch, prof, n=24):
        q.loft(ch, F, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof])

    # the flame: bigger than the cage's middle, lobed, and its tip leans
    prof = [
        (0, 0.3),
        (0.15, 0.95),
        (0.4, 1.56),
        (0.75, 1.72),
        (1.15, 1.54),
        (1.55, 1.12),
        (1.95, 0.68),
        (2.35, 0.42),
        (2.8, 0.2),
        (3.35, 0.01),
    ]
    fl.loft(
        "Glow",
        F,
        [
            [
                (
                    math.cos(a) * r * (1 + 0.16 * math.sin(3 * a + 3.6 * z)) + 0.2 * (z / 3.3) ** 2 * math.sin(z * 2.6),
                    math.sin(a) * r * (1 + 0.16 * math.sin(3 * a + 3.6 * z)),
                    z,
                )
                for a in (TAU * i / 24 for i in range(24))
            ]
            for z, r in prof
        ],
    )
    core = b.node("core", (0, 0, -0.5), None, 0)
    lathe(core, "Glow", [(-0.4, 0.08), (-0.2, 0.36), (0.15, 0.44), (0.55, 0.28), (1.0, 0.08), (1.15, 0.01)], 16)
    # ---- the pivot under the outer wheel, and the gun that hangs from it
    zs(p, "Accent", -5.12, -4.02, [(0, 0.45), (0.1, 0.62), (0.22, 0.4), (0.75, 0.4), (0.85, 0.66), (1, 0.5)], 20)
    zs(p, "Primary", -4.95, -4.7, ring(0.3, 0.7, 0.25, 0.06), 20)
    for s in (1, -1):
        pipe(p, "Accent", [(0, s * 1.6, -5.25), (0, s * 0.9, -4.75), (0, s * 0.35, -4.65)], 0.13, 8, 5)
    G = -5.42
    ys(p, "Hardware", -2.5, -1.7, [(0, 0.06), (0.3, 0.34), (0.6, 0.22), (1, 0.46)], 16, z=G)
    ys(p, "Primary", -1.75, 1.7, [(0, 0.46), (0.06, 0.57), (0.94, 0.57), (1, 0.46)], 8, z=G)
    for y in (-1.15, 0.45):
        spun(p, "Hardware", (0, y, G), (0, y + 0.75, G), ring(0.5, 0.6, 0.75, 0.08), 8)
    for y in (-1.6, -0.2, 1.4):
        spun(p, "Accent", (0, y, G), (0, y + 0.24, G), ring(0.45, 0.66, 0.24, 0.05), 20)
    for s in (1, -1):
        p.slab("Secondary", face((s * 0.55, -0.9, G), Y, Z, (s, 0, 0)), box(-0.55, -0.2, 0.55, 0.2, 0.1), 0.1, 0.03)
        p.slab("Secondary", face((s * 0.55, 0.65, G), Y, Z, (s, 0, 0)), box(-0.55, -0.2, 0.55, 0.2, 0.1), 0.1, 0.03)
        pipe(
            p, "Detail", [(s * 0.55, -1.6, G - 0.25), (s * 0.72, 0.4, G - 0.28), (s * 0.48, 2.2, G - 0.15), (s * 0.22, 3.2, G)], 0.075, 6, 5
        )
    ys(p, "Accent", 1.65, 5.2, [(0, 0.44), (0.05, 0.28), (0.9, 0.22), (1, 0.3)], 14, z=G)
    for i in range(7):
        y = 2.1 + i * 0.34
        spun(p, "Detail", (0, y, G), (0, y + 0.14, G), ring(0.2, 0.42 - i * 0.012, 0.14, 0.03), 16)
    ys(p, "Primary", 4.6, 5.25, [(0, 0.26), (0.15, 0.42), (0.85, 0.4), (1, 0.28)], 12, z=G)
    ys(p, "Accent", 5.2, 5.95, [(0, 0.28), (0.25, 0.4), (0.5, 0.24), (0.75, 0.38), (1, 0.26)], 16, z=G)
    tip = b.node("muzzle", (0, 5.9, G), None, 0)
    tip.ball("Glow", (0, 0, 0), 0.16, 8)
    # ---- the halo above
    pipe(p, "Detail", circ((0, 0, 5.62), X, Y, 1.35, 40), 0.13, 8, 1)
    for i in range(12):
        a = TAU * i / 12
        e = V_((math.cos(a), math.sin(a), 0))
        spun(
            p,
            "Accent",
            e * 1.45 + V_((0, 0, 5.62)),
            e * (2.1 if i % 3 == 0 else 1.82) + V_((0, 0, 5.62)),
            [(0, 0.1), (0.3, 0.07), (1, 0.004)],
            6,
        )
    zs(p, "Accent", 4.82, 5.45, [(0, 0.55), (0.3, 0.28), (0.7, 0.16), (1, 0.1)], 14)
    for i in range(3):
        a = TAU * i / 3
        pipe(
            p,
            "Accent",
            [(0, 0, 5.2), (math.cos(a) * 0.7, math.sin(a) * 0.7, 5.4), (math.cos(a) * 1.35, math.sin(a) * 1.35, 5.62)],
            0.055,
            5,
            4,
        )
    # ---- four armor feathers at the diagonals: a gold shaft, rows of white vanes laid over one another, a blue eye at the root
    b.spots["feathers"] = []
    for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        d = V_((sx, 0, sz)).normalized()
        t = d.cross(V_((0, 1, 0))).normalized()
        low = 1.0 if sz > 0 else 0.86
        root = d * 4.75
        q = b.node(f"feather{k}", tuple(root), None, 0)
        b.spots["feathers"].append(list(root))
        L = 2.75 * low + 0.1

        def at(u, side=0.0, y=0.0):
            return d * (L * u) + t * side + V_((0, y - 1.0 * u * u, 0))

        for s in (1, -1):
            for i in range(7):
                u = 0.02 + i * 0.122
                wd = 1.3 * math.sin(math.pi * (0.18 + 0.7 * (i / 7))) * low
                base = at(u, s * 0.1, 0.02 * i)
                end = at(min(1.08, u + 0.34), s * wd, -0.05 + 0.02 * i)
                mid = base.lerp(end, 0.55) + t * s * 0.22
                out = lambda pt, dy: pt + V_((0, dy, 0))
                pts = [base, mid, end]
                widths = [0.62, 0.62, 0.05]
                side_ = (end - base).cross(V_((0, 1, 0))).normalized()
                q.bent("Primary", pts, widths, 0.16, side_, 0.04)
                for fs in (1, -1):
                    pipe(
                        q,
                        "Accent",
                        [
                            out(x, fs * 0.11) + side_ * s * sgn * w * 0.5
                            for x, w, sgn in ((base, 0.62, -1), (mid, 0.62, -1), (end, 0.05, -1))
                        ],
                        0.045,
                        4,
                        4,
                    )
                    pipe(q, "Detail", [out(base, fs * 0.12), out(mid, fs * 0.12), out(base.lerp(end, 0.85), fs * 0.1)], 0.03, 4, 3)
        q.bent("Primary", [at(0.72), at(0.92, 0, 0.1), at(1.14)], [0.8, 0.55, 0.04], 0.2, t, 0.05)
        for y in (0.22, -0.22):
            pipe(q, "Accent", [at(u, 0, y * (1 - u * 0.6)) for u in (-0.05, 0.25, 0.5, 0.75, 1.08)], lambda u: 0.2 - 0.16 * u, 8, 5)
            spun(q, "Accent", at(0, 0, 0), at(0, 0, y * 1.7), [(0, 0.6), (0.6, 0.56), (1, 0.3)], 18)
            q.ball("Secondary", tuple(at(0, 0, y * 1.7)), 0.3, 12)
            for j in range(3):
                q.ball("Secondary", tuple(at(0.24 + j * 0.2, 0, y * (1.25 - j * 0.18))), 0.17 - j * 0.025, 8)
    b.spots["muzzle"] = [0, 5.95, G]
    b.shine = dict(Primary=(0.12, 0.2), Secondary=(0.55, 0.18), Accent=(0.96, 0.24), Detail=(0.96, 0.2), Hardware=(0.8, 0.36))
    return b
