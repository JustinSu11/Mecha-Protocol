"""Siege wing. A stubby, extremely thick wing in layers of slab armor: three keyed nose blocks that step back towards the tip,
a fortress hinge with shock absorbers, an armored intake and a square lift nozzle with thick lips that tilts. The mech is at -x."""

from kit.tier_siege import *  # noqa: F403
from parts.JunkWing import Foil, beam, dome, game, hinge, in_node, section

GRADE = "Siege"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
MESHES = meshes({})
MESHES.pop("Glow")
PLAIN = 9000

WING = Foil([(-21.0, 9.8, -11.6, 0.0, 5.0), (2.0, 6.0, -9.6, 0.0, 4.0), (25.5, 1.4, -6.6, 0.0, 2.8)])
# The three blocks of the leading edge: from where to where, and how far forward their faces are.
STAIRS = ((-19.4, -5.9, 14.4), (-4.1, 8.9, 9.0), (10.7, 24.6, 3.6))
# The lift nozzle: where its axis runs and where it swivels.
NX, NY, NZ = -12.6, -8.6, 0.0


def plate(q, wing, x0, x1, u0, u1, off, th, side=1, cut=0.9, ch="Secondary"):
    """An armor slab lying on the skin, its corners cut and its edges stepped: from `off` to `off` + `th` above it."""
    rings = []
    du = 0.028
    for x, k in ((x0, du), (x0 + cut, 0), ((x0 + x1) / 2, 0), (x1 - cut, 0), (x1, du)):
        us = [u0 + k + (u1 - u0 - 2 * k) * i / 7 for i in range(8)]
        upper = [wing.pt(x, u, side, off + th) for u in us]
        low = [wing.pt(x, u, side, off - 0.12) for u in reversed(us)]
        rings.append([tuple(v) for v in upper + low])
    q.loft(ch, FLAT, rings)


def square(q, ch, rings, caps=False):
    """A square tube along y with cut corners: rings of (y, half width, half height)."""
    out = [[(x, y, z) for x, z in box(-w, -h, w, h, min(w, h) * 0.2)] for y, w, h in rings]
    q.loft(ch, FLAT, out, caps)


def hugerivet(q, at, out, r=0.36, ch="Accent"):
    """The grade's huge rivet, cheap enough that the plain model keeps every one."""
    dome(q, at, out, r * 1.15, ch)


def build():
    b = Remake("SiegeWing", (60, 30, 10), PAINT, MESHES)
    look(b, **LOOK)
    p, w = b.main, WING
    bits = b.node("bolts", soft=0, ornament=True)

    def rivet(x, u, off, r=0.5, side=1, q=bits):
        f = w.frame(x, u, side, off)
        hugerivet(q, f @ Vector((0, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), r)

    # ---- the mount: two stepped slabs on the cube
    face_ = frame((-30, -0.5, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Primary", face_, box(-9.4, -4.9, 9.4, 4.9, 2.0), 1.1, 0.3)
    p.slab("Secondary", face_ @ Matrix.Translation((0, 0, 1.0)), box(-8.0, -4.0, 8.0, 4.0, 1.5), 0.9, 0.25)
    for y in (-8.3, 8.3):
        for z in (-3.1, 3.1):
            hugerivet(bits, face_ @ Vector((y, z, 1.5 if abs(y) > 8 else 1.9)), (1, 0, 0), 0.55)
    # ---- the heavy hinge: a drum on one great pin, keyed bands round it, between two thick cheeks
    spun(p, "Primary", (-24.6, -9.6, 0), (-24.6, 8.6, 0), [(0, 2.0), (0.03, 2.8), (0.97, 2.8), (1, 2.0)], 24)
    for y in (-7.6, -0.5, 6.6):
        keyring(p, (-24.6, y, 0), (0, 1, 0), 3.6, 2.0, 0.9, 7, "Secondary", 0.2, 28)
    for y in (-10.2, 9.2):
        d = 1 if y > 0 else -1
        spun(p, "Hardware", (-24.6, y - d * 0.8, 0), (-24.6, y + d * 0.3, 0), [(0, 2.3), (0.6, 2.3), (1, 1.8)], 16)
        hugerivet(bits, (-24.6, y + d * 0.2, 0), (0, d, 0), 1.2, "Secondary")
    for y in (-4.0, 3.2):
        for z in (2.0, -3.0):
            p.slab(
                "Secondary",
                frame((0, 0, z), (1, 0, 0), (0, 1, 0)),
                [(-29.0, y - 1.6), (-24.0, y - 1.6), (-19.6, y - 1.1), (-19.6, y + 1.1), (-24.0, y + 1.6), (-29.0, y + 1.6)],
                1.0,
                0.22,
            )
        hugerivet(bits, (-27.4, y, 3.0), Z, 0.7)
        hugerivet(bits, (-21.2, y, 3.0), Z, 0.6)

    # ---- the wing itself: a real airfoil, very thick
    section(p, "Primary", w, -21.0, -0.8, 0.0, 0.999, 8, 20, 0.15)
    section(p, "Primary", w, -0.8, 25.5, 0.0, 0.70, 8, 16, 0.15)
    section(p, "Hardware", w, -21.4, -20.8, 0.0, 0.999, 1, 18, -0.15)
    # the end of the tip: a thick slab that shows the airfoil
    section(p, "Secondary", w, 25.3, 27.2, 0.0, 0.70, 2, 18, -0.55)
    section(p, "Accent", w, 25.7, 26.2, 0.0, 0.70, 1, 18, -0.68)
    for u in (0.12, 0.45):
        f = w.mid(27.3, u)
        hugerivet(bits, f, (1, 0, 0), 0.8)

    # ---- three keyed blocks on the leading edge, stepping back like stairs
    # each block has a straight face of its own, so that the leading edge is a stair
    for x0, x1, nose in STAIRS:
        rings = []
        for x, k in ((x0, 0.82), (x0 + 0.8, 1.0), (x1 - 0.8, 1.0), (x1, 0.82)):
            th = w.at(x)[3] / 2
            front = nose - (1 - k) * 4
            back = w.y(x, 0.16)
            z = w.at(x)[2]
            top_ = th * 1.02 * k
            rings.append(
                [
                    (x, back, z + top_),
                    (x, front - 1.3, z + top_ * 0.86),
                    (x, front, z + top_ * 0.3),
                    (x, front, z - top_ * 0.3),
                    (x, front - 1.3, z - top_ * 0.86),
                    (x, back, z - top_),
                ]
            )
        p.loft("Secondary", FLAT, rings)
        mx = (x0 + x1) / 2
        # an oxblood band round the middle of each block, and huge rivets on its face
        beam(p, "Accent", (x0 + 0.8, nose + 0.02, 0), (x1 - 0.8, nose + 0.02, 0), 0.4, 0.5)
        th = w.at(mx)[3] / 2
        beam(p, "Detail", (x0 + 0.5, nose - 1.2, th * 0.9), (x1 - 0.5, nose - 1.2, th * 0.9), 0.75, 0.6)
        for x in (x0 + 2.4, x1 - 2.4):
            y = nose
            th = w.at(x)[3] / 2
            for s in (-1, 1):
                hugerivet(bits, (x, y - 0.65, s * th * 0.62), (0, 0.6, s * 0.8), 0.78)
    # keys that lock the blocks together
    for x, th in ((-5.0, 2.8), (9.8, 2.3)):
        f = frame((x, w.y(x, 0.07), th * 0.93), (1, 0, 0), (0, 1, 0))
        keyblock(p, f, 2.6, 2.4, 0.7, "Primary")

    # ---- the armor on top and below: three layers at the root, two in the middle, one at the tip, all with stepped edges
    for side in (1, -1):
        for x0, x1, layers, u1 in ((-19.6, -5.4, 3, 0.68), (-4.6, 9.4, 2, 0.66), (10.2, 24.6, 1, 0.65)):
            a0, a1, v0, v1, off = x0, x1, 0.19, u1, 0.1
            for i in range(layers):
                if side < 0 and i:
                    break
                plate(p, w, a0 - 0.25, a1 + 0.25, v0 - 0.015, v1 + 0.015, off, 0.18, side, 0.6, "Hardware")
                plate(p, w, a0, a1, v0, v1, off + 0.12, 0.4, side, 0.9, ("Primary", "Secondary", "Primary")[(i + layers + 1) % 3])
                off += 0.5
                if side > 0:
                    for x in (a0 + 0.9, a1 - 0.9):
                        for u in (v0 + 0.045, v1 - 0.045):
                            if i == layers - 1:
                                rivet(x, u, off, 0.85)
                a0, a1, v0, v1 = a0 + 1.5, a1 - 1.5, v0 + 0.075, v1 - 0.075
        # thin oxblood bands where the blocks meet
        for x in (-5.0, 9.8):
            plate(p, w, x - 0.25, x + 0.25, 0.18, 0.69, 0.3, 0.3, side, 0.1, "Accent")

    # battle marks on the outer slabs
    for x, u, off, seed in ((-9.0, 0.56, 1.02, 3), (3.0, 0.45, 1.12, 5), (6.0, 0.6, 0.6, 7), (15.0, 0.36, 0.62, 9), (20.0, 0.52, 0.62, 11)):
        scars(bits, w.frame(x, u, 1, off), 4, 1.4, 1.0, 0.0, seed)

    # ---- the armored intake on the root: a square mouth with thick lips and a grate
    at = w.pt(-12.6, 0.42, 1, 0.0)
    g = frame((at.x, at.y, at.z + 0.6), (1, 0, 0), (0, 1, 0))
    for s in (-1, 1):
        p.slab("Secondary", g @ Matrix.Translation((0, s * 2.7, 0)), box(-4.1, -0.9, 4.1, 0.9, 0.45), 1.15, 0.3)
        p.slab("Secondary", g @ Matrix.Translation((s * 3.2, 0, 0)), box(-0.9, -1.9, 0.9, 1.9, 0.3), 1.0, 0.3)
    p.slab("Hardware", g, box(-2.6, -2.0, 2.6, 2.0), 0.4, 0.05)
    for i in range(4):
        beam(p, "Detail", g @ Vector((-2.4, -1.35 + i * 0.9, 0.55)), g @ Vector((2.4, -1.35 + i * 0.9, 0.55)), 0.34, 0.5)
    for u in (-3.3, 3.3):
        for v in (-2.7, 2.7):
            hugerivet(bits, g @ Vector((u, v, 1.1)), Z, 0.55)

    # ---- shock absorbers from the mount to the armor, and buttress ribs under the wing
    for y, u in ((7.2, 0.14), (-7.6, 0.66)):
        absorber(p, (-28.2, y, 3.7), w.pt(-15.8 if y > 0 else -18.6, u, 1, 1.3), 0.85)
    for x in (-18.0, -4.8, 9.6):
        a, c = w.pt(x, 0.1, -1, 0.0), w.pt(x, 0.68, -1, 0.0)
        low = -4.7 + (x + 18) * 0.045
        q = frame((x - 0.55, 0, 0), (0, 1, 0), (0, 0, 1))
        p.slab("Secondary", q, [(c.y, c.z), (c.y + 4.5, low), (a.y - 4.0, low), (a.y, a.z)], 1.1, 0.22)

    # ---- the square lift nozzle in the notch of the trailing edge: a fixed throat, and a mouth that tilts
    with p.placed(Matrix.Translation((NX, 0, NZ))):
        square(p, "Secondary", [(-4.0, 4.0, 3.2), (-5.0, 4.4, 3.5), (-6.6, 4.4, 3.5), (-7.2, 3.6, 3.0)], True)
    for s in (-1, 1):
        x = NX + s * 4.9
        p.slab(
            "Primary",
            frame((x - 0.6, 0, 0), (0, 1, 0), (0, 0, 1)),
            [(-6.0, -2.4), (NY - 0.6, -1.9), (NY - 1.3, 0), (NY - 0.6, 1.9), (-6.0, 2.4)],
            1.2,
            0.25,
        )
        spun(p, "Hardware", (x - s * 0.9, NY, NZ), (x + s * 0.9, NY, NZ), [(0, 1.5), (0.8, 1.5), (1, 1.1)], 16)
        hugerivet(bits, (x + s * 0.8, NY, NZ), (s, 0, 0), 0.9, "Secondary")
    n = b.node("nozzle", (NX, NY, NZ))
    nb = b.node("boltnozzle", (NX, NY, NZ), soft=0, ornament=True)
    square(n, "Primary", [(1.0, 3.2, 2.5), (-1.0, 3.7, 2.9), (-3.4, 3.8, 3.0)], True)
    square(n, "Accent", [(-1.2, 3.95, 3.12), (-1.8, 4.0, 3.17)], True)
    # the thick lips: a ring of four walls round the dark mouth
    square(
        n,
        "Secondary",
        [(-3.2, 4.0, 3.15), (-3.4, 4.3, 3.45), (-5.4, 4.3, 3.45), (-5.8, 3.9, 3.05), (-5.8, 2.9, 2.1), (-3.5, 2.6, 1.8), (-3.2, 4.0, 3.15)],
    )
    square(n, "Hardware", [(-3.45, 2.75, 1.95), (-3.7, 2.7, 1.9)], True)
    for i in (-1, 0, 1):
        beam(n, "Detail", (i * 1.35, -4.3, -1.9), (i * 1.35, -4.3, 1.9), 0.4, 0.7)
    for x in (-2.4, 2.4):
        hugerivet(nb, (x, -4.4, 3.45), Z, 0.5)
    for s in (-1, 1):
        for y in (-4.4, -0.6):
            hugerivet(nb, (s * 4.3 if y < -3 else s * 3.65, y, 0), (s, 0, 0), 0.55)

    # ---- the flap: a thick slab of its own on three great hinges
    x0, x1, uh = -0.4, 25.0, 0.735
    at, turn = hinge(w, x0, x1, uh)
    fl = b.node("flap", at, turn)
    fb = b.node("boltflap", at, turn, soft=0, ornament=True)
    with fl.placed(in_node(Vector(at), turn)), fb.placed(in_node(Vector(at), turn)):
        for a, c in ((-0.4, 12.0), (12.8, 25.4)):
            section(fl, "Primary", w, a, c, 0.745, 0.999, 6, 8, -0.05)
            for side in (1, -1):
                plate(fl, w, a + 0.7, c - 0.7, 0.765, 0.91, 0.25, 0.45, side, 0.7)
            plate(fl, w, a + 0.3, c - 0.3, 0.93, 0.965, 0.3, 0.3, 1, 0.2, "Accent")
            for x in (a + 2.0, c - 2.0):
                rivet(x, 0.8, 0.7, 0.65, 1, fb)
    for x in (0.8, 12.4, 24.0):
        c = w.mid(x, uh)
        spun(p, "Secondary", c - Vector((1.1, 0, 0)), c + Vector((1.1, 0, 0)), [(0, 1.0), (0.15, 1.45), (0.85, 1.45), (1, 1.0)], 14)
        for s in (-1, 1):
            beam(p, "Hardware", w.pt(x, 0.66, s, 0.2), c + Vector((0, 0, s * 0.9)), 1.6, 0.8)
    return game(
        b,
        light={"Primary": 0.68, "Secondary": 0.65, "Accent": 0.8, "Detail": 0.75},
        keep=("bolts", "boltflap", "nozzle", "boltnozzle"),
        poses={"nozzle": 0.3, "boltnozzle": 0.3, "flap": 0.1, "boltflap": 0.1},
    )
