"""Warlord hover stabilizer, "War Compass" (Night Raid). A raider's binnacle: a compass bowl in black scale armor between its two
iron correcting balls. The star card floats level in indigo oil under a dome and hunts for north, amber marks blink around it"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#3a35a8",
    Secondary="#24214f",
    Accent="#e2a237",
    Hardware="#17151b",
    Detail="#b9b5c4",
    Ivory="#e9dfc4",
    Gold="#ffc04a",
    Red="#a3242c",
)
MESHES = {
    "Detail.HaloA": [("card*", None)],
    "Primary": [("*", ("Primary", "Secondary"))],
    "Accent": [("*", ("Accent", "Gold", "Detail", "Ivory", "Red"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow.LampA": [("lamp*", None)],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8f8cff"
PLAIN = 9000


def zt(q, ch, prof, n=48, turn=0.0):
    """A lathed ring around the upright axis from (z, r) points."""
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def side(a, r, z, w=None, lean=0.0):
    """A plane on the side of a drum: x around it, y up, leaning out by `lean`."""
    e, t = P2(a, 1), P2(a + math.pi / 2, 1)
    up = (Vector(Z) + e * lean).normalized()
    return face(e * r + Vector((0, 0, z)), t, up, e)


def blade(q, ch, o, x, y, out, pts, depth, cut=0.06):
    q.slab(ch, face(o, x, y, out), pts, depth, cut)


def build():
    b = Remake("WarlordHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the foot: an eight sided plinth with four iron claws that bite into the mech
    zt(p, "Hardware", [(-6, 0.4), (-6, 3.9), (-5.75, 4.15), (-5.4, 3.9), (-5.4, 0.4)], 8, TAU / 16)
    zt(p, "Accent", [(-5.45, 2.4), (-5.45, 3.6), (-5.2, 3.45), (-5.2, 2.4)], 8, TAU / 16)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p.horn("Hardware", [P2(a, 2.2, -4.2), P2(a, 3.7, -4.3), P2(a, 4.7, -5.0), P2(a, 5.0, -6.0)], [0.75, 0.62, 0.45, 0.22], 6)
        p.bolt(side(a, 4.72, -4.72, lean=1.0), 0, 0, 0.1, 0.3)
    # the column of the binnacle: a waisted drum in scale armor with a lit door
    zt(p, "Secondary", [(-5.3, 0.5), (-5.3, 3.1), (-4.9, 2.7), (-4.0, 2.2), (-3.0, 2.15), (-2.0, 2.75), (-1.85, 3.0), (-1.85, 0.5)], 40)
    for row, (z, r, h) in enumerate(((-4.95, 2.85, 1.3), (-3.85, 2.36, 1.25), (-2.85, 2.42, 1.2))):
        for i in range(10):
            a = TAU * (i + 0.5 * (row % 2)) / 10
            if abs(math.atan2(math.sin(a - 4.71), math.cos(a - 4.71))) < 0.5:
                continue
            f = side(a, r - 0.12, z, lean=-0.22 if row == 0 else (0.0 if row == 1 else 0.42))
            scale(p, "Primary", f, 1.4, h, 0.24, "Accent", True)
            trim.rivet(f, 0, 0.14, 0.34, 0.11)
    for z, r in ((-5.15, 3.05), (-1.95, 3.0)):
        zt(
            p,
            "Accent",
            [
                (z - 0.22, r - 0.3),
                (z - 0.22, r + 0.05),
                (z - 0.1, r + 0.18),
                (z + 0.1, r + 0.18),
                (z + 0.22, r + 0.05),
                (z + 0.22, r - 0.3),
            ],
            40,
        )
    # the door with the binnacle lamp behind its bars
    f = side(4.71, 2.45, -3.65)
    p.slab("Hardware", f, [(-1.0, -1.3), (1.0, -1.3), (1.0, 0.55), (0.6, 1.1), (0, 1.3), (-0.6, 1.1), (-1.0, 0.55)], 0.35, 0.1)
    p.slab("Glow", f, [(-0.68, -1.0), (0.68, -1.0), (0.68, 0.45), (0.4, 0.82), (0, 0.98), (-0.4, 0.82), (-0.68, 0.45)], 0.42, 0.02)
    for x in (-0.34, 0.0, 0.34):
        p.slab("Hardware", f, box(x - 0.07, -1.05, x + 0.07, 1.0), 0.56, 0.02)
    for y in (-0.55, 0.3):
        p.slab("Accent", f, box(-1.08, y - 0.11, 1.08, y + 0.11, 0.04), 0.62, 0.04)
        p.bolt(f, -0.9, y, 0.6, 0.13)
        p.bolt(f, 0.9, y, 0.6, 0.13)
    # the two correcting balls on their brackets, iron with a gold belt and a studded cap
    for s in (-1, 1):
        c = Vector((s * 4.45, 0, -0.55))
        for y in (-0.55, 0.55):
            p.bent("Hardware", [(s * 2.3, y, -2.3), (s * 3.3, y, -2.55), (s * 4.3, y, -2.25)], [0.5, 0.45, 0.4], 0.55, Y, 0.12)
        p.slab("Accent", frame((c.x, 0, -2.3), X, Y), box(-0.95, -0.95, 0.95, 0.95, 0.35), 0.35, 0.1)
        spun(p, "Hardware", (c.x, 0, -2.0), (c.x, 0, -1.6), ring(0, 0.7, 0.4, 0.1), 16)
        prof = [(math.cos(math.pi * (i + 0.5) / 16), math.sin(math.pi * (i + 0.5) / 16)) for i in range(16)]
        spun(p, "Primary", c - Vector((0, 0, 1.45)), c + Vector((0, 0, 1.45)), [((1 - u) / 2, v * 1.45) for u, v in prof], 32)
        zt_at = Matrix.Translation(c)
        p.loft(
            "Accent",
            zt_at,
            [
                [(math.cos(TAU * i / 32) * r, math.sin(TAU * i / 32) * r, z) for i in range(32)]
                for z, r in ((-0.22, 1.42), (-0.22, 1.55), (0.22, 1.55), (0.22, 1.42), (-0.22, 1.42))
            ],
            False,
        )
        for i in range(10):
            e = P2(TAU * i / 10, 1)
            trim.rivet(face(c + e * 1.55, Vector((-e.y, e.x, 0)), Z, e), 0, 0, 0, 0.13)
        for i in range(6):
            a = TAU * i / 6
            for k in (-1, 1):
                d = Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, k * 0.66)).normalized()
                p.horn("Accent", [c + d * 1.35, c + d * 1.68], [0.17, 0.04], 6)
        spun(
            p,
            "Accent",
            c + Vector((0, 0, 1.35)),
            c + Vector((0, 0, 2.0)),
            [(0, 0.55), (0.3, 0.55), (0.5, 0.25), (0.75, 0.34), (1, 0.08)],
            12,
        )
    # the bowl: black, with a gold rim, a ring of pointed lames and little windows into the oil
    zt(
        p,
        "Hardware",
        [(-1.9, 0.5), (-1.9, 2.7), (-1.2, 3.55), (-0.2, 3.85), (0.55, 3.85), (0.55, 3.45), (-0.2, 3.3), (-1.0, 2.4), (-1.0, 0.5)],
        48,
    )
    zt(p, "Accent", [(0.4, 3.55), (0.4, 4.0), (0.55, 4.15), (0.8, 4.0), (0.8, 3.55)], 48)
    for i in range(14):
        a = TAU * i / 14
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.bent(
            "Primary" if i % 2 else "Secondary",
            [
                e * 2.7 + Vector((0, 0, -1.9)),
                e * 3.7 + Vector((0, 0, -1.15)),
                e * 4.02 + Vector((0, 0, -0.25)),
                e * 4.05 + Vector((0, 0, 0.45)),
            ],
            [0.5, 1.45, 1.5, 0.7],
            0.22,
            t,
            0.06,
        )
        trim.rivet(side(a, 4.14, -0.2), 0, 0, 0, 0.14)
        a2 = a + TAU / 28
        f = side(a2, 4.02, -0.3)
        p.slab("Accent", f, poly(6, 0.52, math.pi / 2), 0.2, 0.05)
        lamp = b.node(f"lamp{i}", ornament=False)
        lamp.slab("Glow", f @ Matrix.Translation((0, 0, 0.1)), poly(6, 0.34, math.pi / 2), 0.2, 0.04)
    boltring(p, (0, 0, 0.8), X, Y, 3.78, 16, 0.14)
    # indigo oil, a lit floor and a lit column under the card
    g = b.node("oil", (0, 0, 0))
    zt(g, "Glow", [(0.42, 0.6), (0.42, 3.45), (0.62, 3.45), (0.62, 0.6)], 48)
    spun(p, "Accent", (0, 0, -1.0), (0, 0, 1.25), [(0, 0.55), (0.6, 0.35), (0.8, 0.2), (1, 0.05)], 12)
    # the card: a floating drum with a gold scale, an eight pointed star and a spear head that points north
    c = b.node("card", (0, 0, 0))
    zt(c, "Secondary", [(1.05, 2.5), (1.05, 2.95), (1.2, 3.1), (1.95, 3.1), (2.1, 2.95), (2.1, 2.5)], 48)
    for z in (1.12, 2.05):
        zt(c, "Accent", [(z - 0.09, 3.0), (z - 0.09, 3.2), (z + 0.09, 3.2), (z + 0.09, 3.0)], 48)
    for i in range(32):
        a = TAU * i / 32
        long = i % 4 == 0
        c.slab(
            "Gold" if long else "Ivory",
            side(a, 3.05, 1.57),
            [(0, -0.36), (0.22, 0), (0, 0.36), (-0.22, 0)] if long else box(-0.05, -0.25, 0.05, 0.25),
            0.14 if long else 0.1,
            0.02,
        )
    zt(c, "Primary", [(1.85, 0.35), (1.85, 2.6), (2.05, 2.6), (2.2, 0.35)], 48)
    zt(c, "Accent", [(2.05, 2.2), (2.05, 2.42), (2.3, 2.38), (2.3, 2.24)], 48)
    for i in range(8):
        a = TAU * i / 8 - math.pi / 2
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        L, w = (2.95, 0.55) if i % 2 == 0 else (2.0, 0.38)
        for k, ch in ((1, "Gold"), (-1, "Ivory")):
            c.slab(
                ch,
                frame((0, 0, 2.12 + (0.06 if i % 2 == 0 else 0)), e, t),
                [(0.3, 0), (L, 0), (0.75, k * w)] if k > 0 else [(0.3, 0), (0.75, k * w), (L, 0)],
                0.3 if i % 2 == 0 else 0.22,
                0.04,
            )
    n = Vector((0, -1, 0))
    spear = [(-0.16, 0), (0.16, 0), (0.14, 0.9), (0.55, 0.75), (0.34, 1.25), (0, 2.15), (-0.34, 1.25), (-0.55, 0.75), (-0.14, 0.9)]
    blade(c, "Gold", n * 2.35 + Vector((0, 0, 2.25)), X, Z, n, spear, 0.3)
    blade(c, "Red", n * 2.55 + Vector((0, 0, 3.0)), X, Z, n, [(-0.14, 0.1), (0.14, 0.1), (0, 0.95)], 0.22, 0.03)
    blade(
        c,
        "Accent",
        -n * 2.35 + Vector((0, 0, 2.25)),
        X,
        Z,
        -n,
        [(-0.18, 0), (0.18, 0), (0.12, 0.7), (0.45, 1.05), (0, 0.95), (-0.45, 1.05), (-0.12, 0.7)],
        0.24,
    )
    spun(c, "Accent", (0, 0, 2.1), (0, 0, 3.0), [(0, 0.85), (0.3, 0.8), (0.45, 0.42), (0.7, 0.55), (0.9, 0.36), (1, 0.05)], 24)
    # the bail over the dome: two iron bands from the rim up to a crescent moon
    for s in (-1, 1):
        pts = [(s * 3.85, 0, 0.7), (s * 4.0, 0, 2.4), (s * 3.15, 0, 3.95), (s * 1.7, 0, 4.75), (0, 0, 4.98)]
        p.bent("Hardware", pts, [0.85, 0.62, 0.55, 0.55, 0.7], 0.42, Y, 0.1)
        p.bent("Accent", [(x + s * 0.2, y, z + 0.14) for x, y, z in pts[:-1]], [0.3, 0.26, 0.24, 0.24], 0.18, Y, 0.04)
        for x, z in ((s * 3.95, 1.3), (s * 3.55, 3.3), (s * 2.0, 4.6)):
            f = face((x, -0.36, z), X, Z, yv(-1))
            p.bolt(f, 0, 0, 0, 0.19)
            p.bolt(face((x, 0.36, z), X, Z, yv(1)), 0, 0, 0, 0.19)
        spun(p, "Accent", (s * 3.9, -0.65, 0.8), (s * 3.9, 0.65, 0.8), ring(0, 0.45, 1.3, 0.1), 16)
    spun(p, "Accent", (0, 0, 4.75), (0, 0, 5.2), [(0, 0.55), (0.5, 0.7), (1, 0.3)], 12)
    outer = [(math.cos(a) * 0.95, math.sin(a) * 0.95) for a in [math.radians(x) for x in range(140, 401, 20)]]
    inner = [(math.cos(a) * 0.78, math.sin(a) * 0.78 + 0.34) for a in [math.radians(x) for x in range(385, 154, -23)]]
    moon = outer + inner
    p.slab("Gold", face((0, -0.22, 5.55), X, Z, yv(-1)) @ Matrix.Scale(0.62, 4), moon, 0.7, 0.14)
    # amber rags of the night raiders hang from the bail
    for s in (-1, 1):
        p.loop("Detail", [(s * 3.2 + math.cos(TAU * k / 8) * 0.18, 0, 3.72 + math.sin(TAU * k / 8) * 0.25) for k in range(8)], 0.07, 6)
        spun(p, "Accent", (s * 3.2, 0, 2.55), (s * 3.2, 0, 3.55), [(0, 0.2), (0.12, 0.42), (0.6, 0.46), (0.75, 0.34), (1, 0.12)], 8)
        spun(p, "Gold", (s * 3.2, 0, 2.75), (s * 3.2, 0, 3.3), [(0, 0.45), (1, 0.45)], 4)
    b.shine = dict(
        Primary=(0.55, 0.3),
        Secondary=(0.5, 0.4),
        Accent=(0.85, 0.34),
        Detail=(0.85, 0.35),
        Gold=(0.7, 0.36),
        Ivory=(0.05, 0.6),
        Red=(0.2, 0.4),
    )
    chips(p, 40, 3, "Hardware", 0.7)
    return b
