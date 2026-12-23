"""Salvage hover pad. A steel duct with a ring of armor cut off three machines, a five-blade fan and a new adapter plate on top.
It blows down, forward is +y."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary",))],
    "Accent": [("main", ("Accent",))],
    "Hardware": [("main", ("Hardware", "Gold"))],
    "Detail": [("main", ("Detail", "Ivory"))],
    "Hardware.Fan": [("fan", None)],
}
PLAIN = 9000

ZV = Vector((0, 0, 1))


def face_(o, t, u, e):
    return frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)


def out(a):
    return Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))


def hoop_(q, ch, prof, sides=48):
    """A closed ring around the fan's axis from (r, z) points."""
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for r, z in prof + prof[:1]],
        False,
    )


def duct(p, marks):
    hoop_(p, "Hardware", [(7.3, -3.0), (8.0, -3.4), (8.65, -3.0), (8.65, 0.5), (8.0, 0.9), (7.3, 0.5)], 44)
    for z in (0.7, -3.35):
        hoop_(p, "Ivory", [(7.55, z - 0.3), (9.2, z - 0.3), (9.4, z), (9.2, z + 0.3), (7.55, z + 0.3)], 44)
        for i in range(16):
            e, t = out(TAU * i / 16 + 0.2)
            p.bolt(frame(e * 8.8 + ZV * (z + (0.25 if z > 0 else -0.25)), e if z > 0 else t, t if z > 0 else e), 0, 0, 0, 0.27, "Detail")
    for i, ch in enumerate(("Secondary", "Primary", "Accent", "Primary")):
        a = i * math.pi / 2
        e, t = out(a)
        arc(p, ch, FLAT, 8.55, 9.55, a - 0.6, a + 0.6, -2.85, 0.25, 0.25, 8)
        for k in (-0.44, 0.44):  # a steel strap with two bolts near each end of the plate
            u, w = out(a + k)
            p.bent("Ivory", [u * 8.4 + ZV * 1.05, u * 9.6 + ZV * 0.55, u * 9.68 + ZV * -2.9, u * 8.9 + ZV * -3.55], [0.75] * 4, 0.22, w)
            for z in (-0.3, -2.1):
                p.bolt(face_(u * 9.72 + ZV * z, w, ZV, u), 0, 0, 0, 0.24, "Detail")
        f = face_(e * 9.5 + ZV * -1.3, t, ZV, e)
        if i == 0:
            number(marks, face_(e * 9.62 + ZV * -1.3, t, ZV, e), "63", 2.2, "Hardware", 4, 0.05)
        elif i == 2:
            adapter(p, f, 4.6, 2.3, 0.3, 0.4, 0.23, (3, 2))
        else:  # pressed ribs of the donor machine
            for z in (-0.65, 0.65):
                p.slab(ch, f @ Matrix.Translation((0, z, 0)), box(-2.6, -0.35, 2.6, 0.35, 0.3), 0.3, 0.1)
    for i in range(4):  # a bolted port with a ribbed pipe end in each gap
        e, t = out(i * math.pi / 2 + math.pi / 4)
        c = e * 8.75 + ZV * -1.3
        flange(p, c, e, 0.6, 1.45, 0.45, 6)
        spun(p, "Ivory", c, c + e * 0.9, [(0, 0.75), (0.3, 0.75), (0.45, 0.6), (0.7, 0.75), (1, 0.65)], 14)
        for k in (-1.7, 1.7):
            u = e * 8.7 + t * k * 0.9
            p.bent("Gold", [u + ZV * 0.6, u + e * 0.25 + ZV * -1.3, u + ZV * -3.1], [0.3] * 3, 0.3, t)


def top(p):
    # the motor under a new adapter plate
    spun(p, "Hardware", (0, 0, -0.9), (0, 0, 3.1), [(0, 1.8), (0.1, 2.5), (0.6, 2.5), (0.7, 2.1), (1, 2.1)], 24)
    for z in (-0.1, 0.45, 1.0):
        hoop_(p, "Ivory", [(2.4, z - 0.13), (2.85, z - 0.13), (2.85, z + 0.13), (2.4, z + 0.13)], 24)
    flange(p, (0, 0, 2.2), ZV, 1.9, 3.3, 0.55, 8)
    spun(p, "Primary", (0, 0, 2.4), (0, 0, 3.2), [(0, 2.3), (0.8, 2.3), (1, 2.0)], 20)
    adapter(p, frame((0, 0, 3.05), (1, 0, 0), (0, 1, 0)), 7.4, 7.4, 0.6, 1.2, 0.37, (3, 3))
    # four arms to the gaps of the armor, each two struts off two machines
    for i, ch in enumerate(("Accent", "Primary", "Accent", "Primary")):
        e, t = out(i * math.pi / 2 + math.pi / 4)
        twin_bracket(p, e * 2.5 + ZV * 1.9, e * 8.1 + ZV * 1.25, 0.9, t, 0.34, "Ivory", ch)
        f = face_(e * 8.3 + ZV * 1.05, t, e, ZV)
        adapter(p, f, 3.0, 1.9, 0.3, 0.4, 0.22, (2, 2))
    # two hoses from two engines over the top
    for a, ch in ((0.12, "Secondary"), (math.pi + 0.12, "Accent")):
        e, t = out(a)
        pts = [e * 2.3 + ZV * 1.0, e * 4.2 + ZV * 3.0, e * 6.3 + ZV * 2.9, e * 8.0 + ZV * 1.2]
        braid(p, pts, 0.5, "Ivory", "Hardware")
        spun(p, ch, e * 4.4 + ZV * 3.02, e * 6.0 + ZV * 2.98, [(0, 0.55), (0.1, 0.82), (0.9, 0.82), (1, 0.55)], 14)
    # a ratchet strap holds a tank from a third machine
    a, b = Vector((-2.8, 5.6, 1.9)), Vector((2.8, 5.6, 1.9))
    spun(p, "Secondary", a, b, [(0, 0.6), (0.08, 1.1), (0.92, 1.1), (1, 0.6)], 18)
    for x in (-1.5, 1.5):
        strap(p, [(x, 4.35, 0.9), (x, 4.6, 3.15), (x, 6.6, 3.15), (x, 6.85, 0.9)], (1, 0, 0), 0.6, 0.14)
    ratchet(p, (1.5, 5.6, 3.25), (0, 1, 0), ZV, 0.55)


def guard(p):
    """Steel bars under the fan."""
    for x in (-3.6, 3.6):
        p.bent("Ivory", [(x, -6.9, -3.55), (x, 6.9, -3.55)], [0.45, 0.45], 0.35, (1, 0, 0))
    p.bent("Ivory", [(-7.7, 0, -3.72), (7.7, 0, -3.72)], [0.55, 0.55], 0.25, (0, 1, 0))
    for x in (-3.6, 3.6):
        p.bolt(frame((x, 0, -3.83), (0, 1, 0), (1, 0, 0)), 0, 0, 0, 0.3, "Detail")


def fan(q):
    for i in range(5):  # blades from two machines, pitched
        a = TAU * i / 5
        rings = []
        for r, w, pitch in ((1.6, 1.7, 0.65), (4.2, 3.1, 0.45), (6.9, 3.3, 0.32)):
            e, t = out(a + 0.25 * (r / 6.9))
            d = t * math.cos(pitch) + ZV * math.sin(pitch)
            n = e.cross(d).normalized() * 0.14
            c = e * r
            rings.append([tuple(c - d * w / 2), tuple(c + n), tuple(c + d * w / 2), tuple(c - n)])
        q.loft("Primary" if i % 2 == 0 else "Secondary", FLAT, rings)
        e, t = out(a + 0.05)
        q.bolt(frame(e * 1.95 + ZV * -0.95, t, e), 0, 0, 0, 0.3, "Detail")
    spun(q, "Ivory", (0, 0, -0.9), (0, 0, 0.7), [(0, 2.35), (0.3, 2.4), (1, 2.0)], 20)
    spun(q, "Accent", (0, 0, -1.9), (0, 0, -0.85), [(0, 0.5), (0.4, 1.25), (1, 1.6)], 18)


def build():
    b = Remake("SalvageHoverPad", (20, 20, 8), PAINT, MESHES)
    b.round = (0, 1)
    look(b, **MAT)
    p = b.main
    marks = b.node("keep", soft=0)
    duct(p, marks)
    top(p)
    guard(p)
    fan(b.node("fan", (0, 0, -1.5)))
    for ch, n, s in (("Primary", 24, 3), ("Secondary", 16, 5), ("Accent", 16, 8)):
        chips(p, n, s, ch, 0.6)
    return b
