"""Junk wheel. A patched tire on a dished rim welded together from scrap, in a bent fork with a torn fender."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = {"Detail.Fork": [("main", None)]}
for _c, _colors in (
    ("Primary", ("Primary", "Red")),
    ("Secondary", ("Secondary",)),
    ("Accent", ("Accent",)),
    ("Hardware", ("Hardware",)),
    ("Detail", ("Detail",)),
):
    MESHES[_c] = [("wheel", _colors)]
PLAIN = 9000


def e(a):
    return Vector((0, math.cos(a), math.sin(a)))


def t(a):
    return Vector((0, -math.sin(a), math.cos(a)))


def radial(a, r, x=0.0):
    return face(e(a) * r + Vector((x, 0, 0)), (1, 0, 0), t(a), e(a))


def side(a, r, s, x):
    return face(e(a) * r + Vector((s * x, 0, 0)), t(a), e(a), (s, 0, 0))


def build():
    b = Remake("JunkWheel", (10, 24, 24), JUNK, MESHES)
    b.round = (1, 2)
    junk_look(b)
    w = b.node("wheel", (0, 0, 0))
    # tire and tread
    spun(
        w,
        "Hardware",
        (-3.3, 0, 0),
        (3.3, 0, 0),
        [(0, 8.4), (0.02, 9.6), (0.12, 10.4), (0.5, 10.55), (0.88, 10.4), (0.98, 9.6), (1, 8.4), (0.9, 7.9), (0.1, 7.9), (0, 8.4)],
        40,
    )
    for i in range(18):
        a = TAU * i / 18
        for s in (-1, 1):
            aa = a + (0.09 if s > 0 else 0)
            if (i, s) == (4, 1):
                continue
            ch = "Primary" if (i, s) in ((11, -1), (15, 1)) else "Hardware"
            w.slab(ch, radial(aa, 10.2, s * 1.8), box(-1.65, -1.1, 1.65, 1.1, 0.4), 1.0, 0.22)
    # rim barrel and its two lips
    spun(w, "Hardware", (-2.6, 0, 0), (2.6, 0, 0), ring(6.9, 8.1, 5.2), 32)
    for s, ch in ((-1, "Accent"), (1, "Secondary")):
        spun(w, ch, (s * 2.6, 0, 0), (s * 3.55, 0, 0), ring(7.5, 8.6, 0.95, 0.2), 32)
        for i in range(10):
            if (i, s) != (7, 1):
                a = TAU * i / 10 + 0.2
                c = e(a) * 8.05 + Vector((s * 3.45, 0, 0))
                spun(w, "Detail", c, c + Vector((s * 0.45, 0, 0)), [(0, 0.38), (1, 0.28)], 6)
    spun(w, "Hardware", (-0.5, 0, 0), (0.5, 0, 0), [(0, 7.0), (1, 7.0)], 28)
    for s, chs, seed in ((-1, ("Primary", "Secondary", "Primary"), 3), (1, ("Secondary", "Accent", "Primary"), 9)):
        for k, ch in enumerate(chs):
            a0 = TAU * k / 3 + (0.5 if s > 0 else 0)

            def dish(u, v, a0=a0, s=s):
                a = a0 + u * (TAU / 3 - 0.3)
                r = 3.0 + 4.6 * v
                return (s * (1.0 + 1.6 * max(v, 0) ** 1.6), math.cos(a) * r, math.sin(a) * r)

            torn(w, ch, dish, 9, 5, 0.35, holes=[(0.5, 0.55, 0.2)] if k == 1 else [], jag=0.25, seed=seed + k)
            rust(w, dish, 0.25 if k else 0.7, 0.65, 0.14, 0.17, seed + k + 5, lift=0.24 * (1 if s < 0 else -1))
            # spoke over the seam between two sheets
            a = a0 - 0.15
            w.bent(
                "Accent" if ch != "Accent" else "Secondary",
                [e(a) * 2.0 + Vector((s * 3.0, 0, 0)), e(a) * 5.0 + Vector((s * 2.5, 0, 0)), e(a) * 7.5 + Vector((s * 3.0, 0, 0))],
                [1.9, 1.35, 1.7],
                0.7,
                t(a),
                0.15,
            )
            for r in (3.9, 6.6):
                c = e(a) * r + Vector((s * 3.0, 0, 0))
                spun(w, "Detail", c, c + Vector((s * 0.55, 0, 0)), [(0, 0.42), (1, 0.3)], 6)
            weld(w, [e(a0 + q) * 7.45 + Vector((s * 3.0, 0, 0)) for q in (0.1, 0.45, 0.8, 1.15)], 0.22)
        # hub with a bolt ring
        spun(w, "Hardware", (s * 0.4, 0, 0), (s * 3.3, 0, 0), [(0, 3.2), (0.85, 3.2), (1, 2.9)], 24)
        spun(w, "Primary" if s < 0 else "Accent", (s * 3.2, 0, 0), (s * 3.75, 0, 0), [(0, 2.6), (0.6, 2.6), (1, 2.2)], 20)
        spun(w, "Detail", (s * 3.6, 0, 0), (s * 4.0, 0, 0), [(0, 1.1), (1, 0.85)], 8)
        for i in range(8):
            if i != (2 if s < 0 else 6):
                a = TAU * i / 8
                c = e(a) * 1.85 + Vector((s * 3.65, 0, 0))
                spun(w, "Detail", c, c + Vector((s * 0.35, 0, 0)), [(0, 0.34), (1, 0.26)], 6)
    patch(w, "Accent", side(4.3, 5.4, 1, 2.95), 3.0, 2.6, 21, 0.2)
    patch(w, "Secondary", side(1.3, 5.3, -1, 2.9), 3.2, 2.5, 22, -0.25)
    wire(w, e(TAU * 4 / 18 + 0.05) * 10.4 + Vector((0.2, 0, 0)), e(TAU * 4 / 18 + 0.05) * 10.4 + Vector((3.3, 0, 0)), 0.75, 4, 0.14)
    # still holder
    p = b.main
    top = frame((0, 0, 11.35), (1, 0, 0), (0, 1, 0))
    p.slab("Hardware", top, box(-4.8, -4.2, 4.8, 4.2, 1.1), 0.65, 0.15)
    for x, y in ((-3.9, -3.3), (3.9, -3.3), (3.9, 3.3)):
        p.bolt(top, x, y, -0.05, 0.42, "Detail")
    for s, ch, seed in ((-1, "Secondary", 31), (1, "Primary", 32)):
        f = face((s * 4.1, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Hardware", f, [(-1.5, -1.6), (1.5, -1.6), (3.0, 11.3), (-3.0, 11.3)], 0.5, 0.15)

        def arm(u, v, s=s):
            return (s * 4.6, s * (u - 0.5) * (2.2 + 2.8 * v), 0.8 + 10.2 * v)

        torn(p, ch, arm, 6, 14, 0.3, holes=[(0.5, 0.55, 0.13)] if s > 0 else [], jag=0.35, seed=seed)
        rust(p, arm, 0.45, 0.25, 0.22, 0.1, seed + 3, lift=0.2)
        for u, v in ((0.2, 0.12), (0.8, 0.15), (0.22, 0.88), (0.78, 0.9)):
            c = Vector(arm(u, v))
            spun(p, "Detail", c, c + Vector((s * 0.2, 0, 0)), [(0, 0.4), (1, 0.3)], 6)
        lug(p, (s * 3.8, 0, 0), (s * 4.5, 0, 0), 1.5)
        coil(p, "Detail", (s * 4.35, 0, 2.0), (s * 4.35, 0, 3.8), 0.62, 5, 0.15, 5, 14)
        braid(p, [(s * 3.2, 4.3, 11.2), (s * 4.45, 4.6, 8.0), (s * 4.45, 2.4, 4.0), (s * 4.4, 0.5, 1.3)], 0.3, "Red" if s > 0 else "Accent")
    p.piston((4.35, -3.0, 9.6), (4.35, -0.6, 1.6), 0.45)
    strap(p, [(-4.6, -1.5, 3.0), (-4.75, -2.6, 6.5), (-4.6, -3.4, 10.0)], 0.9, (0, 1, 0))

    def fender(a0, a1, r, half=3.9, dx=0.0):
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * v)
            rr = r + 0.08 * math.sin(7 * v + 5 * u)
            return ((u - 0.5) * 2 * half + dx, math.cos(a) * rr, math.sin(a) * rr)

        return P

    torn(p, "Primary", fender(45, 93, 11.6), 8, 10, 0.35, holes=[(0.75, 0.3, 0.12)], jag=0.35, seed=41)
    torn(p, "Accent", fender(90, 137, 11.65, 3.7, 0.3), 8, 10, 0.35, jag=0.6, seed=42)
    torn(p, "Secondary", fender(62, 84, 11.85, 2.1, -1.2), 4, 4, 0.25, jag=0.3, seed=43)
    rust(p, fender(95, 135, 11.65), 0.6, 0.6, 0.2, 0.15, 44, lift=0.22)
    weld(p, [(x, -0.15 + 0.2 * math.sin(x * 3), 11.7) for x in (-3.4, -1.2, 1.2, 3.4)], 0.2)
    for a in (55, 72, 112, 128):
        for x in (-3.0, 3.0):
            c = e(math.radians(a)) * 11.65 + Vector((x, 0, 0))
            spun(p, "Detail", c, c + e(math.radians(a)) * 0.35, [(0, 0.32), (1, 0.22)], 6)
    for a in (60, 122):
        for s in (-1, 1):
            pipe(
                p,
                "Hardware",
                [(s * 4.4, math.cos(math.radians(a)) * 2.0, 7.5), e(math.radians(a)) * 11.4 + Vector((s * 3.4, 0, 0))],
                0.4,
                8,
            )
    chips(p, 24, 5, "Primary", 0.9)
    return b
