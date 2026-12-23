"""JunkRamPlate: a bulldozer wedge of torn sheets welded over a pipe frame, on two springs and two struts."""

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


def pt(x, z, lift=0.0):
    """A point of the wedge: a ridge at x = 0, leaning back to the sides."""
    return V((x, 3.0 - 3.5 * abs(x) / 12 + lift, z))


def top(x):  # the upper edge with its cut corners
    return 7.7 - max(0.0, abs(x) - 7.5) * .9


def sheet(x0, x1, z0, z1, lift=0.0):
    def P(u, v):
        x = x0 + (x1 - x0) * u
        return pt(x, z0 + (min(z1, top(x)) - z0) * v, lift)

    return P


def on(x, z, lift=.2, lean=0.0):  # a flat frame lying on the face
    s = 1 if x > 0 else -1
    right = V((12, -3.5 * s, 0)).normalized()
    return face(pt(x, z, lift), right, (lean, 0, 1), (s * 3.5, 12, 0))


def build():
    b = Remake("JunkRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    junk_look(b)

    # the dark frame behind the sheets: a rim of pipe round the outline, and cross girders
    rim = [(-11.4, -6.6), (-11.4, top(11.4) - .6), (-7.5, 7.1), (-3, 7.1), (0, 7.1), (3, 7.1), (7.5, 7.1), (11.4, top(11.4) - .6), (11.4, -6.6), (0, -6.6), (-11.4, -6.6)]
    pipe(p, "Hardware", [pt(x, z, -.6) for x, z in rim], .5, 8, 1)
    for z in (-3.6, .6, 4.4):
        pipe(p, "Hardware", [pt(-11.4, z, -.8), pt(0, z + .2, -.8), pt(11.4, z - .1, -.8)], .48, 8, 1)
    for x in (-8.2, -3.4, 3.4, 8.2):
        pipe(p, "Red", [pt(x, -6.6, -1.0), pt(x + .3, top(x) - .7, -1.0)], .38, 6, 1)
    pipe(p, "Hardware", [pt(0, -7.2, -.8), pt(0, 7.3, -.8)], .65, 8, 1)

    # the face: sheets from different wrecks. The upper outer plate on the left is gone
    torn(p, "Secondary", sheet(.25, 11.95, -6.0, .9), 14, 7, .5, holes=[(.8, .45, .07)], jag=.3, seed=2)
    torn(p, "Primary", sheet(.35, 7.4, .5, 7.8, .14), 10, 8, .46, jag=.35, seed=3)
    torn(p, "Red", sheet(6.9, 11.95, .3, 7.8, -.12), 8, 8, .42, jag=.45, seed=4, holes=[(.4, .6, .13)])
    torn(p, "Primary", sheet(-11.95, -.25, -6.0, 1.2, -.05), 14, 7, .5, jag=.3, seed=5)
    torn(p, "Secondary", sheet(-6.6, -.4, .8, 7.8, .12), 9, 8, .46, holes=[(.3, .35, .1)], jag=.4, seed=6)
    # what shows where the plate is gone: a torn stump, loose hoses and a coil spring
    torn(p, "Accent", sheet(-11.9, -8.6, .9, 3.0, -.1), 6, 4, .4, jag=1.1, seed=7)
    braid(p, [pt(-6.4, 6.4, -.9), pt(-8.2, 4.8, -.1), pt(-9.3, 2.9, -.5), pt(-11.0, 2.2, -.6)], .34)
    braid(p, [pt(-6.3, 2.4, -.7), pt(-8.4, 2.8, -1.4), pt(-9.6, 4.6, -.3), pt(-10.6, 4.4, -.8)], .26)
    spring(p, pt(-7.0, 1.4, -.55), pt(-10.2, 4.6, -.55), .7, 8, .17, "Detail")

    # crooked patches over patches
    patch(p, "Accent", on(8.3, -2.9), 4.6, 3.8, 11, .18)
    patch(p, "Primary", on(9.4, -3.6, .5), 2.6, 2.1, 12, -.3)
    patch(p, "Secondary", on(5.4, 4.6, .5), 3.6, 3.0, 13, -.16)
    patch(p, "Accent", on(-3.7, 3.9, .5), 3.4, 2.7, 14, .2)
    patch(p, "Secondary", on(-8.6, -2.7), 4.4, 3.6, 15, -.14)
    patch(p, "Primary", on(-1.9, -3.6, .25), 2.8, 3.0, 16, .12)
    patch(p, "Primary", on(2.1, -3.0, .25), 2.4, 2.4, 17, -.22)

    # fat welds: the ridge and the seams
    weld(p, [pt(.15 * math.sin(k * 2.3), -6.0 + k * 1.22, .35) for k in range(12)], .34)
    weld(p, [pt(x, .85 + .2 * math.sin(x * 2), .34) for x in (.4, 2, 3.5, 5, 6.5, 8, 9.5, 11.7)], .26)
    weld(p, [pt(-x, 1.1 + .2 * math.sin(x * 3), .32) for x in (.4, 2, 3.5, 5, 6.5, 8, 9.5, 11.7)], .26)
    weld(p, [pt(7.1 + .2 * math.sin(k * 2), 1.3 + k, .3) for k in range(7)], .24)

    # bent straps, bolted on at both ends
    strap(p, [pt(1.2, 6.9, .55), pt(3.6, 4.6, .75), pt(6.0, 2.6, .7), pt(8.0, .2, .55)], 1.1, (0, 0, 1), "Hardware", .3)
    strap(p, [pt(-10.6, .1, .45), pt(-7.0, -1.0, .7), pt(-3.6, -.2, .6), pt(-.9, -1.3, .45)], .9, (0, 0, 1), "Hardware", .3)
    for x, z in ((10.6, -5.0), (10.8, .1), (6.6, -5.0), (1.2, -.2), (6.2, 6.6), (1.2, 6.7), (10.3, 4.4), (-10.9, -5.0), (-6.2, -5.0), (-1.1, .3), (-5.8, 6.7), (-1.2, 6.5), (-10.9, -.5)):
        p.bolt(on(x, z, .34), 0, 0, 0, .42, "Detail")

    # the heavy lip: lengths of girder that don't quite line up
    for k, (x0, x1, ch, dz) in enumerate(((-11.9, -6.4, "Accent", .0), (-6.3, -.15, "Red", -.12), (.15, 5.2, "Primary", .05), (5.3, 11.9, "Secondary", -.1))):
        pts = [pt(x, -6.75 + dz + (.12 if i else -.08), .2) for i, x in enumerate((x0, x1))]
        p.bent(ch, pts, [2.1, 2.1], 1.15, (0, 0, 1), .25)
        for t in (.14, .5, .86):
            x = x0 + (x1 - x0) * t
            p.bolt(on(x, -6.75 + dz, .77), 0, 0, 0, .4, "Detail")
    for x in (-6.35, .0, 5.25):
        weld(p, [pt(x + .12 * (-1) ** i, -7.7 + i * .5, .72) for i in range(5)], .26)
    wire(p, pt(-9.6, -6.75, .2), pt(-8.2, -6.75, .2), 1.12, 4, .14)

    # two short blunt ram studs, the left one a fatter pipe end, the right one a shaft in a split collar
    for s, ch in ((1, "Accent"), (-1, "Secondary")):
        x, z = s * 4.2, -1.9 if s > 0 else -1.7
        base = pt(x, z)
        spun(p, "Hardware", (x, base.y - .8, z), (x, 3.55, z), [(0, 1.5), (.9, 1.42), (1, 1.3)], 14)
        spun(p, "Detail", (x, 3.45, z), (x, 4.0, z), [(0, 1.5), (.7, 1.5), (1, 1.2)], 10 if s > 0 else 8)
        spun(p, "Detail", (x, 3.97, z), (x, 4.0, z), [(0, .6), (1, .5)], 6)
        spun(p, ch, (x, base.y + .1, z), (x, base.y + .85, z), ring(1.35, 2.15, .75, .15), 16)
        for i in range(5):
            a = TAU * i / 5 + s * .4
            q = V((x + math.cos(a) * 1.8, base.y + .7, z + math.sin(a) * 1.8))
            spun(p, "Detail", q, q + V((0, .45, 0)), [(0, .28), (.7, .28), (1, .18)], 6)
        weld(p, [(x + math.cos(TAU * i / 10) * 2.15, pt(x + math.cos(TAU * i / 10) * 2.15, z).y + .35, z + math.sin(TAU * i / 10) * 2.15) for i in range(11)], .2)

    # back plate on the mech, with scraps welded on
    p.slab("Hardware", frame((0, -2.8, -.3), X, Z), box(-8.6, -5.6, 8.6, 5.6, 1.8), .7, .18)
    for x, ch, seed in ((-4.4, "Primary", 21), (4.3, "Secondary", 22)):
        torn(p, ch, flat_(face((x, -2.9, -.3), X, Z, Y), 7.6, 10.2), 8, 10, .24, jag=.3, seed=seed)
    for x, z in ((-7.3, -4.4), (-7.3, 3.9), (7.3, 3.9), (7.3, -4.4), (-1.4, 4.4), (1.3, -4.8)):
        p.bolt(face((x, -2.75, z), X, Z, Y), 0, 0, 0, .5, "Detail")

    # the side that meets the mech: two welded sheets, bent straps and a few bolts
    for x, z, ch, w, h, seed in ((-4.2, .2, "Red", 7.4, 9.4, 31), (4.1, -.7, "Secondary", 7.8, 8.8, 32)):
        torn(p, ch, flat_(face((x, -3.6, z), X, Z, (0, -1, 0)), w, h), 8, 9, .22, holes=[(.6, .65, .1)], jag=.4, seed=seed)
        for a, c in ((-.4, -.4), (.4, -.4), (.38, .41)):
            p.bolt(face((x + a * w, -3.6, z + c * h), X, Z, (0, -1, 0)), 0, 0, .0, .34, "Detail")
    for a, c in (((-8.0, -4.6), (7.6, 3.8)), ((-7.6, 4.2), (-1.0, -4.8))):
        strap(p, [(a[0], -3.55, a[1]), ((a[0] + c[0]) / 2, -3.8, (a[1] + c[1]) / 2), (c[0], -3.55, c[1])], 1.2, (-(c[1] - a[1]), 0, c[0] - a[0]), "Hardware", .26)
    weld(p, [(.2 * (-1) ** i, -3.75, -5.3 + i * 1.25) for i in range(9)], .3)

    # four push struts: springs one way, pistons the other
    for x, z, kind in ((-6.0, 3.0, 0), (6.0, 3.0, 1), (-6.0, -3.8, 1), (6.0, -3.8, 0)):
        a, c = V((x, -3.0, z)), pt(x, z, -.9)
        for end, w in ((a, V((0, .5, 0))), (c, V((0, -.5, 0)))):
            spun(p, "Primary" if kind else "Accent", end, end + w, [(0, 1.35), (.7, 1.35), (1, 1.05)], 14)
        if kind:
            p.piston(a + V((0, .4, 0)), c - V((0, .3, 0)), .75)
        else:
            spring(p, a + V((0, .4, 0)), c - V((0, .4, 0)), 1.0, 5, .26, "Detail")
    for x0, x1, z0, z1, r in ((-7.8, -2.0, -5.0, 5.6, .36), (7.8, 10.4, -5.0, 2.0, .3)):
        braid(p, [(x0, -2.9, z0), (x0 + 1.4, -1.4, (z0 + z1) / 2), pt(x1, z1, -1.2)], r)
    wire(p, pt(3.4, 2.0, -1.0), pt(3.45, 3.4, -1.0), .7, 4, .12)

    # rust, dents and scratches
    for k, (x, z) in enumerate(((2.6, 3.0), (9.8, 2.0), (4.0, -4.9), (-2.4, 5.6), (-5.0, -3.6), (-10.0, -4.0), (10.2, -.6), (-8.0, -.4), (6.6, -.9))):
        f = on(x, z, .0)
        rust(p, (lambda f: lambda u, v: f @ V(((u - .5) * 3, (v - .5) * 3, 0)))(f), .5, .5, .26 + .08 * (k % 3), .26, k, lift=.36)
    chips(p, 26, 3, "Primary", 1.0)
    chips(p, 26, 5, "Secondary", 1.0)
    return b
