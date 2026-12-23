"""SiegeRamPlate: a wedge of three slab layers on each side, keyed over a thick spine, two blunt studs and four shock absorbers."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(PAINT)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
PLAIN = 9500
LEAN = 3.5 / 12  # how far the two faces fall back for each stud to the side


def rivet(q, at, out, r=.36, ch="Accent"):
    """The tier's huge domed rivet without its washer: half the triangles, so the light model keeps the domes."""
    at, n = Vector(at), Vector(out).normalized()
    spun(q, ch, at - n * .03, at + n * r * .95, [(0, r * 1.1), (.55, r * .9), (1, r * .3)], 8)


def build():
    b = Remake("SiegeRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(LOOK)

    def side(s):
        """The frame of one face: u runs from the ridge to the side, v up, w out of the face. w = 0 is the outer skin's line."""
        u = V(s, -LEAN, 0).normalized()
        n = V(s * LEAN, 1, 0).normalized()
        f = face((0, 3.0, 0), u, (0, 0, 1), n)
        flip = 1 if (f.to_3x3() @ V(1, 0, 0)).dot(u) > 0 else -1

        def shape(points):
            out = [(x * flip, z) for x, z in points]
            return out if flip > 0 else out[::-1]

        def on(x, z, w):
            return f @ V(x * flip, z, w)

        def slab(ch, points, w0, thick, chamfer=.16):
            p.slab(ch, f @ Matrix.Translation((0, 0, w0)), shape(points), thick, chamfer)

        return f, n, flip, shape, on, slab

    for s in (-1, 1):
        f, n, flip, shape, on, slab = side(s)
        # three layers of slab with stepped edges, the upper corner cut
        slab("Primary", [(.45, -5.6), (12.45, -5.6), (12.45, 4.4), (8.9, 8.0), (.45, 8.0)], -1.7, .55, .2)
        slab("Hardware", [(.35, -5.3), (12.0, -5.3), (12.0, 4.0), (8.6, 7.5), (.35, 7.5)], -1.18, .16, .04)
        slab("Primary", [(.3, -5.4), (12.1, -5.4), (12.1, 4.25), (8.75, 7.65), (.3, 7.65)], -1.05, .5, .18)
        slab("Hardware", [(.2, -5.0), (11.6, -5.0), (11.6, 3.9), (8.4, 7.1), (.2, 7.1)], -.58, .14, .04)
        # outer slabs: an inner and an outer pair, so that no face is one big sheet
        panels = (
            [(.12, -4.85), (6.7, -4.85), (6.7, 7.2), (.12, 7.2)],
            [(7.4, -4.85), (11.55, -4.85), (11.55, -.55), (7.4, -.55)],
            [(7.4, .15), (11.55, .15), (11.55, 3.7), (8.4, 6.85), (7.4, 6.85)],
        )
        for i, o in enumerate(panels):
            slab("Secondary", o, -.5, .55, .2)
        for x, z in ((1.0, 6.3), (5.8, 6.3), (1.0, -3.95), (5.8, -3.95), (8.3, -3.9), (10.65, -3.9), (8.3, -1.5), (10.65, -1.5), (8.3, 1.1), (10.65, 1.1), (8.3, 5.6)):
            rivet(p, on(x, z, .05), n, .46)
        for x, z, w, h, seed in ((3.2, 4.4, 1.7, .9, 4), (3.6, -3.2, 1.4, .6, 9), (9.5, 2.7, .9, 1.0, 13)):
            scars(p, f @ Matrix.Translation((x * flip, z, 0)), 3, w, h, .05, seed + s)
        # a thick band over the gap between the columns, keyed
        slab("Primary", [(6.55, -5.15), (7.55, -5.15), (7.55, 7.0), (6.55, 7.0)], .0, .34, .12)
        for z in (-2.9, 1.0, 4.6):
            keyblock(p, face(on(7.05, z, .28), (s, -LEAN, 0), (0, 0, 1), n), 1.7, 1.2, .35, "Primary")
        # a thin oxblood band across the inner slab
        slab("Accent", [(.3, 2.75), (6.5, 2.75), (6.5, 3.15), (.3, 3.15)], .02, .12, .04)

        # the heavy lip along the bottom
        slab("Primary", [(.4, -8.0), (11.6, -8.0), (12.5, -7.0), (12.5, -5.25), (.4, -5.25)], -1.5, 1.45, .3)
        slab("Secondary", [(.15, -7.55), (11.6, -7.55), (12.0, -7.0), (12.0, -5.7), (.15, -5.7)], -.1, .62, .22)
        slab("Accent", [(.3, -5.55), (12.2, -5.55), (12.2, -5.3), (.3, -5.3)], -.08, .16, .05)
        for x in (1.6, 4.4, 7.4, 10.4):
            rivet(p, on(x, -6.65, .52), n, .5)

        # the ram stud: a keyed seat on the face, a thick straight shaft, a blunt end
        x, z = s * 3.9, -.2
        seat = face((x, 3.0 - LEAN * abs(x) - .1, z), (s, -LEAN, 0), (0, 0, 1), n)
        p.slab("Primary", seat, box(-2.25, -2.25, 2.25, 2.25, .75), .55, .18)
        for u in (-1.55, 1.55):
            for v in (-1.55, 1.55):
                rivet(p, seat @ V(u, v, .55), n, .34)
        spun(p, "Primary", (x, .6, z), (x, 3.2, z), [(0, 1.7), (.72, 1.7), (.74, 1.4), (1, 1.4)], 18)
        keyring(p, (x, 2.55, z), Y, 1.95, .5, .5, 0, "Accent", 0, 18)
        spun(p, "Secondary", (x, 2.8, z), (x, 3.85, z), [(0, 1.3), (.3, 1.5), (.82, 1.5), (1, 1.25)], 18)
        # a flat striking face, bolted on: nothing that looks like a barrel or a hole
        p.slab("Primary", face((x, 3.78, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)), poly(8, .95, TAU / 16), .22, .07)
        for k in range(4):
            u, v = math.cos(TAU * k / 4) * .5, math.sin(TAU * k / 4) * .5
            spun(p, "Detail", (x + u, 3.9, z + v), (x + u, 4.05, z + v), [(0, .2), (1, .12)], 6)

    # the ridge: a thick spine with keyed blocks that lock the two faces together
    spine = [(-1.0, 1.7), (-.55, 3.0), (0, 3.15), (.55, 3.0), (1.0, 1.7)]
    p.slab("Primary", frame((0, 0, -5.4), X, Y), spine, 13.5, .18)
    for z in (-3.4, .9, 5.3):
        for s in (-1, 1):
            f, n, flip, shape, on, slab = side(s)
            slab("Accent" if z == .9 else "Secondary", [(.05, z - .9), (1.15, z - .55), (1.75, z - .9), (1.75, z + .9), (1.15, z + .55), (.05, z + .9)], .0, .42, .1)
            rivet(p, on(1.25, z, .42), n, .3, "Detail")

    # wedge ribs behind the faces, and a dark frame
    for z in (-6.2, -1.4, 3.2, 6.6):
        w = 10.6 if z < 6 else 8.4
        rear = [(-w, -1.95), (w, -1.95), (w, 1.45 - LEAN * w - .2), (0, 1.25), (-w, 1.45 - LEAN * w - .2)]
        p.slab("Primary", frame((0, 0, z - .35), X, Y), rear, .7, .14)
    for x in (-8.6, 0, 8.6):
        p.slab("Hardware", frame((x - .7, -2.4, -6.8), X, Y), box(0, 0, 1.4, 1.0, .25), 13.6 if x == 0 else 12.2, .15)
    for z in (-4.0, 1.0):
        pipe(p, "Detail", [(-10.0, -2.1, z), (10.0, -2.1, z)], .34, 8, 1)
        for x in (-6.0, -2.6, 2.6, 6.0):
            spun(p, "Hardware", (x - .3, -2.1, z), (x + .3, -2.1, z), [(0, .55), (1, .55)], 10)

    # back plate, its crossed iron bands and the thick ring that joins the mech
    bk = face((0, -3.2, 0), X, Z, (0, -1, 0))
    p.slab("Primary", bk, box(-8.0, -6.4, 8.0, 6.4, 1.8), .35, .12)
    for u, v, w, h in ((-6.0, 0, 1.3, 11.6), (6.0, 0, 1.3, 11.6), (0, 4.4, 10.7, 1.3), (0, -4.4, 10.7, 1.3)):
        p.slab("Secondary", bk @ Matrix.Translation((u, v, .3)), box(-w / 2, -h / 2, w / 2, h / 2, .35), .32, .1)
    for x in (-6.0, 6.0):
        for z in (-4.4, -1.5, 1.5, 4.4):
            rivet(p, (x, -3.82, z), (0, -1, 0), .4)
    for x in (-2.6, 2.6):
        for z in (-4.4, 4.4):
            rivet(p, (x, -3.82, z), (0, -1, 0), .32, "Detail")
    keyring(p, (0, -3.65, 0), Y, 3.0, .55, .8, 8, "Secondary", 0, 24)
    p.slab("Hardware", bk @ Matrix.Translation((0, 0, .3)), poly(8, 2.2, TAU / 16), .12, .03)
    p.slab("Primary", bk @ Matrix.Translation((0, 0, .38)), poly(8, 1.6, TAU / 16), .42, .14)
    for x in (-.8, .8):
        for z in (-.8, .8):
            rivet(p, (x, -3.96, z), (0, -1, 0), .28)
    # ribs on the backs of the faces, where they stand past the back plate
    for x in (-10.3, 10.3):
        y = 3.0 - LEAN * abs(x) - 1.85
        p.slab("Secondary", frame((x - .5, y - .5, -5.0), X, Y), box(0, 0, 1.0, .7, .15), 9.0, .14)
        for z in (-3.6, -1.2, 1.2, 3.0):
            rivet(p, (x, y - .5, z), (0, -1, 0), .34)
    for x in (-1, 1):
        for z in (-4.4, 4.4):
            absorber(p, (x * 4.6, -3.0, z), (x * 9.3, -2.05, z), .75)
    return b
