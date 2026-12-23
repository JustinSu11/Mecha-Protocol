"""JunkEmp: a stack of three hand-wound coil rings on a scrap core, held by bent girders and clamps of torn sheet."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(JUNK)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 9500


def at(deg, r, z):
    a = math.radians(deg)
    return V((math.cos(a) * r, math.sin(a) * r, z))


def wound(p, ch, z, R, s, turns, r, sag=0.0):
    """Thick wire wound by hand round a ring of radius R: the turns are not quite even."""
    d = random.Random(int(R * 100))
    n, pts = turns * 7, []
    for i in range(n + 1):
        q = i / n
        deg = 360 * q
        ph = TAU * turns * q + .25 * math.sin(q * 37)
        k = s * (1 + d.uniform(-.06, .06))
        pts.append(at(deg, R + math.cos(ph) * k, z + math.sin(ph) * k + sag * math.sin(TAU * q + 1)))
    pipe(p, ch, pts, r, 5, 1)


def saddle(p, ch, z, R, s, deg, wide, seed, holes=()):
    """A torn sheet bent three quarters round a coil ring and riveted on."""
    def P(u, v):
        ph = math.radians(-130 + 260 * v)
        k = s + .24 * math.sin(9 * u + seed) * math.sin(13 * v + 2 * seed)  # beaten into shape, badly
        return at(deg - wide / 2 + wide * u + 7 * (v - .5), R + math.cos(ph) * k, z + math.sin(ph) * k)

    torn(p, ch, P, 6, 8, .3, jag=.75, seed=seed, holes=holes)
    d0 = deg - wide * .34
    weld(p, [at(d0 + 1.5 * (j % 2), R + math.cos(f) * (s + .14), z + math.sin(f) * (s + .14)) for j, f in enumerate((-2.0, -1.3, -.6, .1, .8, 1.5, 2.1))], .17)
    if seed % 2:  # a wire holds it as well
        pipe(p, "Detail", [at(deg + wide * .2 + 7 * (v / 8 - .5), R + math.cos(math.radians(-130 + 32.5 * v)) * (s + .26), z + math.sin(math.radians(-130 + 32.5 * v)) * (s + .26)) for v in range(9)], .14, 5, 1)
    for ph in (-.2, 1.15):
        o = at(deg, R + math.cos(ph) * (s + .05), z + math.sin(ph) * (s + .05))
        n = o - at(deg, R, z)
        spun(p, "Detail", o - n * .05, o + n.normalized() * .36, [(0, .34), (.6, .34), (1, .22)], 6)


def build():
    b = Remake("JunkEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    junk_look(b)
    rings = ((-3.25, 5.35, .95, "Primary", 38), (.55, 4.45, .9, "Accent", 33), (4.0, 3.55, .82, "Secondary", 28))

    # the core: a dark drum with uneven ribs and scraps welded on
    spun(p, "Hardware", (0, 0, -6), (0, 0, 5.8), [(0, 1.7), (.04, 1.95), (.96, 1.55), (1, 1.3)], 16)
    for z in (-5.1, -1.9, -1.35, -.8, 1.9, 2.45, 5.0):
        spun(p, "Detail", (0, 0, z), (0, 0, z + .34), ring(1.55, 2.25, .34, .09), 14)
    for a0, z0, z1, ch, seed in ((20, -2.6, .1, "Secondary", 4), (170, 1.1, 3.3, "Primary", 5), (265, -5.4, -3.2, "Accent", 6)):
        torn(p, ch, (lambda a0, z0, z1: lambda u, v: at(a0 + 90 * u, 2.3, z0 + (z1 - z0) * v))(a0, z0, z1), 7, 4, .24, jag=.45, seed=seed)

    wires = b.node("wires", soft=0)  # round wire needs no bevels
    # three coils, each from a different wire, on dark formers
    for k, (z, R, s, ch, turns) in enumerate(rings):
        spun(p, "Hardware", (0, 0, z - .5), (0, 0, z + .5), ring(R - .55, R + .45, 1.0, .25), 24)
        wound(wires, ch, z, R, s, turns, .2, (.05, -.07, .06)[k])
        for j in range(4):  # spokes to the core, with insulators
            d = 45 + 90 * j + 7 * k
            pipe(p, "Hardware", [at(d, 1.6, z), at(d, R - .5, z)], .32, 6, 1)
            for t in (.3, .5, .7):
                c = at(d, 1.6 + (R - 2.1) * t, z)
                spun(p, "Detail", c - at(d, .14, 0), c + at(d, .14, 0), [(0, .45), (.5, .66), (1, .45)], 8)

    # clamps of torn sheet, no two the same colour next to each other
    (z0, R0, s0), (z1, R1, s1), (z2, R2, s2) = [r[:3] for r in rings]
    for deg, wide, ch, seed, h in ((8, 30, "Secondary", 11, ()), (128, 42, "Accent", 12, [(.5, .75, .14)]), (250, 26, "Secondary", 13, ())):
        saddle(p, ch, z0, R0, s0 + .28, deg, wide, seed, h)
    for deg, wide, ch, seed in ((66, 44, "Primary", 14), (190, 30, "Secondary", 15), (305, 36, "Primary", 16)):
        saddle(p, ch, z1, R1, s1 + .28, deg, wide, seed)
    for deg, wide, ch, seed in ((15, 36, "Accent", 17), (140, 30, "Primary", 18), (262, 46, "Primary", 19)):
        saddle(p, ch, z2, R2, s2 + .28, deg, wide, seed)

    # three bent girders climb the stack from coil to coil
    for k, (deg, ch) in enumerate(((35, "Primary"), (158, "Red"), (283, "Secondary"))):
        bend = (0, .25, -.2)[k]
        pts = [at(deg, 4.6, -6.2), at(deg, R0 - 1.2 + bend, z0), at(deg, R1 - 1.15, -.9), at(deg + 3, R1 - 1.25, z1 + bend), at(deg, R2 - 1.05, 2.6), at(deg, R2 - 1.15, z2), at(deg, 2.2, 6.0)]
        side = at(deg + 90, 1, 0)
        p.bent(ch, pts, [1.25] * len(pts), .36, side)
        for i in (1, 3, 5):
            o = pts[i] + at(deg, .2, 0)
            spun(p, "Detail", o, o + at(deg, .45, 0), [(0, .42), (.6, .42), (1, .28)], 6)
    wire(p, at(158, 2.55, 1.75), at(158, 2.75, 3.0), .72, 4, .11)
    wire(p, at(35, 3.25, -2.0), at(35, 3.4, -.9), .75, 4, .11)

    # blunt cap: two crooked plates, a strap and a stub
    spun(p, "Hardware", (0, 0, 5.3), (0, 0, 6.4), [(0, 1.7), (.3, 2.9), (.85, 2.9), (1, 2.6)], 16)
    torn(p, "Primary", flat_(face((-.35, .1, 6.5), X, Y, Z), 4.5, 4.4), 8, 8, .34, jag=.4, seed=21)
    patch(p, "Accent", face((.8, -.5, 6.7), X, Y, Z), 2.6, 2.2, 22, .35)
    strap(p, [at(115, 3.2, 5.3), at(115, 2.5, 6.75), at(295, 2.5, 6.8), at(295, 3.2, 5.4)], .7, at(205, 1, 0), "Hardware", .24)
    for x, y in ((-1.8, 1.6), (-1.9, -1.5), (1.4, 1.7)):
        p.bolt(frame((0, 0, 6.6), X, Y), x, y, 0, .36, "Detail")
    weld(p, [at(d, 2.85, 6.05 + .1 * math.sin(d / 20)) for d in range(0, 361, 30)], .2)

    # mounting foot: a thick dark plate, two welded sheets, big bolts
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.2, -5.2, 5.2, 5.2, 2.2), .85, .18)
    torn(p, "Secondary", flat_(face((-2.3, 0, -6.05), X, Y, Z), 4.6, 8.4), 8, 10, .26, jag=.3, seed=31)
    torn(p, "Primary", flat_(face((2.4, .2, -5.97), (1, .07, 0), (-.07, 1, 0), Z), 4.4, 8.0), 8, 10, .26, holes=[(.7, .2, .09)], jag=.3, seed=32)
    patch(p, "Accent", face((-3.0, -2.6, -5.8), X, Y, Z), 2.4, 2.0, 33, -.4)
    weld(p, [(-.1, -4.6, -5.85), (.25, -1.5, -5.75), (-.2, 1.5, -5.75), (.1, 4.6, -5.85)], .25)
    for x, y in ((-4.2, 3.0), (-2.9, 4.3), (4.2, 3.0), (4.1, -3.0), (2.9, -4.2), (-4.3, -1.0)):
        p.bolt(frame((0, 0, -5.85), X, Y), x, y, 0, .45, "Detail")
    for d in (0, 90, 180, 270):
        p.bent("Red" if d % 180 else "Primary", [at(d, 3.4, -6.1), at(d, 2.0, -4.6)], [1.4, .9], .45, at(d + 90, 1, 0))

    # one cable from the foot up to each coil
    for d, z, R, s, r in ((318, z0, R0, s0, .34), (100, z1, R1, s1, .3), (218, z2, R2, s2, .27)):
        end = at(d, R + .2, z - s - .1)
        pts = [at(d - 16, 4.2, -6.0), at(d - 12, 6.3, -5.0), at(d - 3, max(R + 1.3, 5.6), z - 2.0), end]
        braid(p, pts, r)
        spun(p, "Hardware", end + V((0, 0, -.2)), end + V((0, 0, .5)), [(0, .45), (.8, .55), (1, .4)], 8)

    for k, (x, y) in enumerate(((-2.8, 1.8), (2.6, -2.2), (3.2, 2.4))):
        rust(p, flat_(face((x, y, -5.82), X, Y, Z), 2.4, 2.4), .5, .5, .32, .28, k, lift=.1)
    chips(p, 16, 3, "Primary", .8)
    chips(p, 12, 5, "Secondary", .8)
    return b
