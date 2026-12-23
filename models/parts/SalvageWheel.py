"""Salvage wheel. A truck tyre on a rim put together from three machines, in a fork made of two mismatched arms.
It rolls around x, forward is +y."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = {
    "Detail.Fork": [("main", None)],
    "Primary": [("wheel", ("Primary",))],
    "Secondary": [("wheel", ("Secondary",)), ("keepwheel", None)],
    "Accent": [("wheel", ("Accent",))],
    "Hardware": [("wheel", ("Hardware", "Gold"))],
    "Detail": [("wheel", ("Detail", "Ivory"))],
}
PLAIN = 9000

XV = Vector((1, 0, 0))


def face_(o, t, u, e):
    return frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)


def out(a):
    """The way out from the axle at an angle, and the way around it."""
    return Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))


def lathe(q, ch, prof, sides=44):
    """A closed ring around the axle from (x, r) points."""
    q.loft(
        ch,
        FLAT,
        [[(x, math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r) for i in range(sides)] for x, r in prof + prof[:1]],
        False,
    )


def block(q, ch, a, r0, r1, x0, x1, w0, w1, skew=0.0):
    """One tread block, narrower at its top."""
    rings = []
    for r, w, d in ((r0, w0, 0.0), (r1 - 0.18, w1, 0.0), (r1, w1 - 0.18, 0.18)):
        ring_ = []
        for x, side, lean in ((x0 + d, -1, 0), (x1 - d, -1, skew), (x1 - d, 1, skew), (x0 + d, 1, 0)):
            e, t = out(a + lean)
            ring_.append(tuple(e * r + t * side * w / 2 + XV * x))
        rings.append(ring_)
    q.loft(ch, FLAT, rings)


def wheel(q, whole):
    """`whole` is what the game model keeps as it is: made coarser, the white rim let the tyre through in thin black slits."""
    lathe(q, "Hardware", [(-2.6, 8.0), (-3.4, 9.1), (-3.5, 9.9), (-2.9, 10.45), (2.9, 10.45), (3.5, 9.9), (3.4, 9.1), (2.6, 8.0)], 48)
    for i in range(18):  # chunky tread, the two rows out of step
        a = TAU * i / 18
        block(q, "Hardware", a, 10.3, 11.2, -3.4, -0.25, 2.5, 1.9, 0.07)
        block(q, "Hardware", a + TAU / 36, 10.3, 11.2, 3.4, 0.25, 2.5, 1.9, 0.07)
    lathe(q, "Ivory", [(-2.6, 7.7), (-2.6, 8.35), (2.6, 8.35), (2.6, 7.7)], 36)  # the steel barrel
    for s in (1, -1):
        # the outer rim off a truck: white, dished, with a ring of new bolts
        lathe(whole, "Secondary", [(s * 2.4, 6.3), (s * 3.75, 7.6), (s * 3.75, 8.7), (s * 3.2, 8.95), (s * 2.4, 8.4)], 32)
        for i in range(12):
            e, t = out(TAU * i / 12 + 0.13)
            q.bolt(frame(e * 8.0 + XV * s * 3.7, t, e * s), 0, 0, 0, 0.3, "Detail")
        for i in range(6):  # spokes: orange and sea green in turn, each held by a steel shoe
            a = TAU * i / 6 + 0.26
            e, t = out(a)
            ch = "Primary" if i % 2 else "Accent"
            rings = []
            for r, w, x0, x1 in ((2.4, 2.1, 1.7, 2.9), (4.6, 1.35, 1.5, 2.55), (6.9, 1.9, 1.9, 3.0)):
                rings.append([tuple(e * r + t * w / 2 * k + XV * s * x) for k, x in ((-1, x0), (1, x0), (0.6, x1), (-0.6, x1))])
            q.loft(ch, FLAT, rings)
            f = face_(e * 6.5 + XV * s * 2.9, t, e, XV * s)
            q.slab("Ivory", f, box(-1.25, -0.6, 1.25, 0.65, 0.3), 0.4, 0.09)
            for k in (-0.7, 0.7):
                q.bolt(f, k, 0, 0.36, 0.25, "Detail")
        # hub: bolted flange, green cap from a third machine, big nut
        lathe(q, "Hardware", [(s * 0.3, 0.4), (s * 0.3, 7.75), (s * 0.8, 7.75), (s * 0.8, 0.4)], 30)
        flange(q, (s * 2.75, 0, 0), XV, 1.6, 3.4, 0.55, 8)
        spun(q, "Secondary", (s * 2.9, 0, 0), (s * 3.75, 0, 0), [(0, 2.0), (0.6, 1.9), (1, 1.4)], 20)
        spun(q, "Detail", (s * 3.65, 0, 0), (s * 4.05, 0, 0), [(0, 0.95), (0.7, 0.95), (1, 0.7)], 6)


def arm(p, marks, s, ch):
    """One side of the fork: a plate cut off another machine, with its ribs, down to a bolted bearing."""
    f = face_((s * 4.15, 0, 0), (0, 1, 0), (0, 0, 1), XV * s)
    k = 1 if f.col[0][1] > 0 else -1
    pts = [(-1.3, -1.3), (1.3, -1.3), (1.9, 2.5), (1.7, 6.5), (3.4, 9.2), (3.4, 11.3), (-3.4, 11.3), (-3.4, 9.2), (-1.7, 6.5), (-1.9, 2.5)]
    donor(p, ch, f, [(a * k, b) for a, b in pts][::k], 0.5)
    for z, w in ((3.6, 2.4), (5.0, 2.3)):
        p.slab("Hardware", f @ Matrix.Translation((0, z, 0.42)), box(-w / 2, -0.35, w / 2, 0.35, 0.2), 0.2, 0.06)
    flange(p, (s * 4.45, 0, 0), XV, 0.8, 1.8, 0.4, 6)
    spun(p, "Ivory", (s * 4.55, 0, 0), (s * 4.85, 0, 0), [(0, 0.95), (0.6, 0.9), (1, 0.6)], 14)
    ad = f @ Matrix.Translation((0, 9.6, 0.42))
    adapter(p, ad, 6.0, 2.3, 0.33, 0.45, 0.24, (4, 2))
    twin_bracket(p, (s * 4.3, 4.6, 10.3), (s * 4.3, 1.3, 2.2), 0.5, XV, 0.22, "Ivory", "Accent")
    twin_bracket(p, (s * 4.3, -4.6, 10.3), (s * 4.3, -1.3, 2.2), 0.5, XV, 0.22, "Accent", "Ivory")


def build():
    b = Remake("SalvageWheel", (10, 24, 24), PAINT, MESHES)
    b.round = (1, 2)
    look(b, **MAT)
    p = b.main
    marks = b.node("keep", soft=0)
    wheel(b.node("wheel", (0, 0, 0)), b.node("keepwheel", (0, 0, 0), soft=0))
    # ---- mount: a bare adapter plate on an orange block
    top = frame((0, 0, 11.05), (1, 0, 0), (0, 1, 0))
    adapter(p, top, 9.6, 9.0, 0.6, 1.3, 0.38, (4, 4))
    # ---- fender: three plates off three machines over the top quarter
    for a0, a1, ch in ((38, 67, "Accent"), (69, 111, "Primary"), (113, 142, "Secondary")):
        for x0, x1, r0, r1, c in ((-3.8, 3.8, 11.38, 11.75, ch), (-4.15, -3.6, 11.2, 11.95, "Ivory"), (3.6, 4.15, 11.2, 11.95, "Ivory")):
            p.loft(
                c,
                FLAT,
                [
                    [tuple(out(math.radians(a0 + (a1 - a0) * i / 5))[0] * r + XV * x) for x, r in ((x0, r0), (x1, r0), (x1, r1), (x0, r1))]
                    for i in range(6)
                ],
            )
        for a in (a0 + 4, a1 - 4):
            e, t = out(math.radians(a))
            for x in (-2.6, 2.6):
                p.bolt(frame(e * 11.72 + XV * x, XV, t), 0, 0, 0, 0.24, "Detail")
    arm(p, marks, 1, "Primary")
    arm(p, marks, -1, "Secondary")
    number(marks, face_((-4.72, 0, 7.2), (0, 1, 0), (0, 0, 1), -XV), "37", 1.8, "Hardware", 5, 0.05)
    # strap and buckle round the right arm, a hose down the left one
    strap(p, [(4.05, -1.85, 4.4), (4.8, -1.85, 4.4), (4.8, 1.85, 4.4), (4.05, 1.85, 4.4)], (0, 0, 1), 0.7, 0.16)
    ratchet(p, (4.7, 0, 4.4), (0, 1, 0), XV, 0.55)
    braid(p, [(-4.5, -2.6, 10.6), (-4.8, -1.0, 8.9), (-4.8, 1.2, 5.6), (-4.8, 0.2, 2.6), (-4.7, 0, 1.7)], 0.24, "Ivory", "Hardware")
    for ch, n, s in (("Primary", 26, 3), ("Secondary", 20, 5)):
        chips(p, n, s, ch, 0.6)
    return b
