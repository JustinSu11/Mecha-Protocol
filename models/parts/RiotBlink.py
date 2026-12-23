"""RiotBlink: an upright gate ring of six black segments with white shield plates, held by two yellow clamps and tube ram bars over a caged foot."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(COL)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 9800


def build():
    b = Remake("RiotBlink", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    b.shine = dict(LOOK)
    D = math.radians
    ringf = frame((0, 0, 1), X, Z)  # local z = -y, angles from +x toward +z

    # ---- the gate: a dark inner ring, six segments on it
    arc(p, "Hardware", ringf, 3.7, 5.1, 0, TAU, -1.3, 1.3, .2, 36)
    for i in range(6):
        c = D(90 + 60 * i)
        arc(p, "Primary", ringf, 3.45, 5.45, c - D(26.5), c + D(26.5), -1.6, 1.6, .28, 5)
        arc(p, "Secondary", ringf, 5.3, 5.88, c - D(23), c + D(23), -1.75, 1.75, .18, 5)
        for s in (-1, 1):  # front and back: white face plate, warning edge inside it, a bolt row
            y = s * 1.6
            z0, z1 = sorted((-y, -y - s * .32))
            arc(p, "Secondary" if i % 2 else "Primary", ringf, 4.35, 5.3, c - D(21), c + D(21), z0, z1, .1, 4)
            for k in (-15, 0, 15):  # yellow blocks on the black inner edge: the warning band
                a0 = c + D(k) - D(4)
                arc(p, "Accent", ringf, 3.55, 4.25, a0, a0 + D(8), z0 + .04, z1 - .04, .05, 1)
            for k in (-15, 0, 15):
                a = c + D(k)
                at = V3(math.cos(a) * 4.83, s * 1.9, 1 + math.sin(a) * 4.83)
                spun(p, "Detail", at, at + V3(0, s * .28, 0), [(0, .25), (.7, .25), (1, .16)], 6)
        for k in (-12, 12):
            a = c + D(k)
            e = V3(math.cos(a), 0, math.sin(a))
            at = V3(0, 0, 1) + e * 5.85
            spun(p, "Detail", at, at + e * .15, [(0, .3), (1, .22)], 6)
    # prongs into the hole
    for a in (45, 135, 225, 315):
        e, t = across(D(a))
        o = V3(0, 0, 1)
        spun(p, "Hardware", o + e * 3.7, o + e * 3.2, [(0, .75), (.6, .75), (1, .55)], 8)
        spun(p, "Detail", o + e * 3.25, o + e * 2.55, [(0, .48), (.7, .4), (1, .22)], 8)
        spun(p, "Accent", o + e * 3.2, o + e * 2.95, [(0, .66), (1, .66)], 14)
    # hydraulic lines across the joints, on the back and front of the dark gaps
    for i in (1, 2, 4, 5):
        a = D(60 * i)
        for s in (-1, 1):
            pts = [V3(math.cos(a + D(d)) * r, s * y, 1 + math.sin(a + D(d)) * r) for d, r, y in ((-8, 4.6, 1.7), (0, 4.9, 2.35), (8, 4.6, 1.7))]
            pipe(p, "Detail", pts, .2, 6, 2)
            for d in (-8, 8):
                at = V3(math.cos(a + D(d)) * 4.6, s * 1.85, 1 + math.sin(a + D(d)) * 4.6)
                spun(p, "Hardware", at, at + V3(0, s * .4, 0), [(0, .34), (1, .34)], 6)

    # ---- two clamps left and right
    for s in (-1, 1):
        f = face((s * 5.0, 0, 1), (0, 1, 0), Z, (s, 0, 0))
        p.slab("Primary", face((s * 5.55, 0, 1), Y, Z, (s, 0, 0)), box(-2.3, -1.25, 2.3, 1.25, .4), .85, .18)
        for t in (-1, 1):
            ff = face((s * 4.85, t * 1.95, 1), (s, 0, 0), Z, (0, t, 0))
            p.slab("Accent", ff, box(-1.35, -1.1, 1.55, 1.1, .35), .45, .12)
            for u, v in ((-.75, -.55), (-.75, .55), (.85, -.55), (.85, .55)):
                p.bolt(ff, u * (1 if (ff.to_3x3() @ V3(1, 0, 0)).x * s > 0 else -1), v, .45, .27)
        sf = face((s * 6.4, 0, 1), Y, Z, (s, 0, 0))
        edge(p, sf, 4.0, 1.0, .04)
        for v in (-.9, .9):
            hexrow(p, sf, (-1.5, v), (1.5, v), 3, .02, .22)
        # slanted shield plate on a hinge above each clamp
        sh = face((s * 6.15, 0, 3.0), Y, (-s * .42, 0, .91), (s * .91, 0, .42))
        shield(p, sh, 3.6, 2.5, "Secondary", "Primary", .28, False, False)
        hinge(p, face((s * 6.5, 0, 2.2), Y, Z, (s, 0, 0)), 0, 0, 1.8, .32, .05)
        # tube ram bar from the foot up to the clamp, front and back
        for t in (-1, 1):
            rambar(p, [(s * 3.6, t * 3.0, -6.2), (s * 6.1, t * 3.1, -3.4), (s * 6.1, t * 3.1, 1.0), (s * 5.4, t * 2.3, 1.0)], .42, (1,))

    # ---- foot: black plate, warning edge all round, bolt rows
    top = frame((0, 0, -7), X, Y)
    p.slab("Primary", top, box(-5.6, -3.9, 5.6, 3.9, 1.2), .95, .2)
    p.slab("Hardware", top @ Matrix.Translation((0, 0, .9)), box(-4.7, -3.2, 4.7, 3.2, 1.0), .35, .1)
    for t in (-1, 1):
        edge(p, face((0, t * 3.9, -6.52), X, Z, (0, t, 0)), 8.4, .75, 0)
        edge(p, face((t * 5.6, 0, -6.52), Y, Z, (t, 0, 0)), 5.0, .75, 0)
        hexrow(p, top, (-3.9, t * 3.5), (3.9, t * 3.5), 6, .95, .22)
    # saddle that carries the ring
    for s in (-1, 1):
        p.slab("Secondary", face((s * 2.0, 0, -5.0), Y, Z, (s, 0, 0)), [(-2.6, -.9), (2.6, -.9), (2.0, 1.3), (-2.0, 1.3)], .8, .16)
        hexrow(p, face((s * 2.8, 0, -5.0), Y, Z, (s, 0, 0)), (-1.5, -.2), (1.5, -.2), 3, 0, .25)
    p.slab("Hardware", frame((0, 0, -6.0), X, Y), box(-2.2, -1.9, 2.2, 1.9, .4), 1.7, .2)
    # capacitor drums and cables behind mesh, front and back
    for t in (-1, 1):
        for x in (-1.1, .9):
            spun(p, "Detail", (x - .7, t * 2.45, -5.25), (x + .7, t * 2.45, -5.25), [(0, .5), (1, .65)], 8)
            spun(p, "Accent", (x - .15, t * 2.45, -5.25), (x + .15, t * 2.45, -5.25), [(0, .74), (1, .74)], 14)
        cage(p, face((0, t * 2.6, -5.0), X, Z, (0, t, 0)), 4.4, 1.7, .9, 1.1, .15, .24)
    for s in (-1, 1):
        for t in (-1, 1):
            pipe(p, "Hardware", [(s * 4.0, t * 1.6, -5.9), (s * 4.4, t * 1.5, -4.0), (s * 3.3, t * .9, -2.6), (s * 2.6, t * .5, -2.4)], .34, 6, 2)
            fitting(p, (s * 4.0, t * 1.6, -5.9), (0, 0, 1), .3, "Detail")

    chips(p, 7, 4, "Secondary", .5)
    return b
