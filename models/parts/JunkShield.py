"""JunkShield: a shield projector with a dish of six torn petals, on bent struts round a blunt emitter post."""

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


def height(r):  # the dish: its height at a distance from the middle
    return .3 + 3.2 * max(0.0, (r - 1.8) / 5.0) ** 1.7


def dish(a0, a1, r0, r1, lift=0.0, taper=0.0):
    def P(u, v):
        r = r0 + (r1 - r0) * v
        return at(a0 + (a1 - a0) * u, r + lift * .15, height(r) + lift)

    return P


def on(deg, r, lift=.25, turn=0.0):  # a flat frame on the inside (lift > 0) or outside of a petal
    up = at(deg, r + .3, height(r + .3)) - at(deg, r - .3, height(r - .3))
    right = at(deg + 90 + turn, 1, 0)
    n = right.cross(up)
    s = 1 if lift > 0 else -1
    return face(at(deg, r, height(r) + lift), right, up, n if n.z * s > 0 else -n)


def build():
    b = Remake("JunkShield", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    junk_look(b)

    # the dark inside: a bowl full of ribs
    spun(p, "Hardware", (0, 0, -1.2), (0, 0, .55), [(0, 1.6), (.4, 2.5), (1, 3.0)], 18)
    for d in range(0, 360, 30):
        pipe(p, "Detail" if d % 60 else "Red", [at(d, r, height(r) + .25) for r in (1.6, 2.8, 4.0, 5.0)], .24, 5, 1)
    for r in (2.6, 3.8):
        pipe(p, "Hardware", [at(d, r, height(r) + .12) for d in range(0, 361, 24)], .25, 6, 1)

    # six petals, each from another wreck. One has lost its sheet and shows its bare frame
    skins = ["Primary", "Secondary", "Primary", "Accent", None, "Secondary"]
    lifts = (.0, .15, -.1, .1, 0, -.12)
    for i, ch in enumerate(skins):
        a0, a1, lift = 60 * i + 3.5, 60 * i + 56.5, lifts[i]
        rim = 6.75 + lift * .3
        if ch:
            torn(p, ch, dish(a0, a1, 3.0, rim, lift + .25), 9, 7, .34, jag=.3, seed=i + 2, holes=[(.3, .6, .13)] if i == 2 else ())
            torn(p, ("Red", "Primary", "Secondary", "Red", "", "Primary")[i], dish(a0 + 3, a1 - 3, 3.4, rim - .8, lift - .15), 7, 4, .24, jag=.35, seed=i + 12)
            pipe(p, "Detail" if i % 2 else "Hardware", [at(a0 + (a1 - a0) * t / 6, rim - .05, height(rim) + lift + .25 + .08 * math.sin(t * 2 + i)) for t in range(7)], .2, 6, 1)
        else:
            for d in (a0 + 1, (a0 + a1) / 2, a1 - 1):
                pipe(p, "Red", [at(d, r, height(r)) for r in (2.9, 4.2, 5.4, 6.6)], .3, 6, 1)
            for r in (4.4, 6.55):
                pipe(p, "Primary", [at(a0 + (a1 - a0) * t / 4, r, height(r)) for t in range(5)], .26, 6, 1)
            torn(p, "Accent", dish(a0, a0 + 24, 3.0, 4.6, .25), 5, 4, .28, jag=1.0, seed=41)
            braid(p, [at(a0 + 30, 2.6, -.4), at(a0 + 42, 4.4, 1.1), at(a0 + 24, 5.6, 1.5), at(a0 + 40, 6.3, 2.6)], .25)
        # a girder under the petal, riveted
        m = 60 * i + (20 if i % 2 else 40)
        pipe(p, "Hardware" if i % 3 else "Detail", [at(m + 3 * k, r, height(r) + lift - .45) for k, r in enumerate((2.8, 4.2, 5.4, 6.4))], .3, 6, 1)
        # a strut from the neck to each petal
        d = 60 * i + 30
        a, c = at(d, 1.8, -4.2), at(d, 4.9, height(4.9) + lift - .2)
        lug(p, a - at(d + 90, .45, 0), a + at(d + 90, .45, 0), .48)
        if i % 3 == 0:
            p.piston(a, c, .42)
        elif i % 3 == 1:
            pipe(p, "Detail", [a, c], .28, 6, 1)
            coil(p, "Accent", a.lerp(c, .2), a.lerp(c, .8), .55, 5, .13, 5, 10)
        else:
            pipe(p, "Primary", [a, a.lerp(c, .5) + V((0, 0, -.7)), c], .4, 8, 2)
        spun(p, "Hardware", c - V((0, 0, .35)), c + V((0, 0, .1)), [(0, .45), (.7, .7), (1, .65)], 8)

    # crooked patches, clamps over two joints, welds over two others
    patch(p, "Accent", on(32, 5.1, .66, 5), 2.5, 1.9, 5, .25)
    patch(p, "Primary", on(88, 4.9, .82), 2.6, 2.0, 6, -.22)
    patch(p, "Secondary", on(212, 5.0, .78, -6), 2.4, 1.9, 7, .2)
    patch(p, "Primary", on(330, 5.2, .55), 2.4, 1.7, 8, -.3)
    patch(p, "Secondary", on(25, 5.0, -.4), 2.6, 2.0, 9, .2)
    patch(p, "Accent", on(145, 5.0, -.5), 2.4, 1.8, 10, -.25)
    for d, ch in ((60, "Hardware"), (240, "Hardware")):
        strap(p, [at(d - 8, 6.2, height(6.2) + .65), at(d - 2, 6.6, height(6.7) + .5), at(d + 4, 6.5, height(6.5) + .7), at(d + 11, 5.8, height(5.8) + .65)], .8, at(d, 1, 0), ch, .26)
    for d in (120, 180, 360):
        weld(p, [at(d + 2 * (-1) ** k, r, height(r) + .3) for k, r in enumerate((3.1, 3.9, 4.7, 5.5, 6.3))], .24)
    for d in (10, 50, 130, 170, 190, 230, 310, 350):
        p.bolt(on(d, 6.1, .55), 0, 0, 0, .3, "Detail")

    # the blunt emitter post: stacked scrap collars, wire, a flat head
    spun(p, "Hardware", (0, 0, -.5), (0, 0, 6.6), [(0, 1.5), (.05, 1.7), (.6, 1.45), (1, 1.2)], 16)
    for z, r, ch in ((.7, 2.25, "Secondary"), (2.4, 1.95, "Primary"), (4.0, 1.75, "Accent")):
        spun(p, ch, (0, 0, z), (0, 0, z + .75), ring(1.3, r, .75, .16), 16)
        for k in range(4):
            q = at(90 * k + z * 20, r * .72, z + .7)
            spun(p, "Detail", q, q + V((0, 0, .4)), [(0, .26), (.7, .26), (1, .16)], 6)
    coil(p, "Detail", (0, 0, 1.45), (0, 0, 2.4), 1.72, 3, .17, 6, 14)
    coil(p, "Accent", (0, 0, 3.15), (0, 0, 4.0), 1.6, 4, .15, 6, 14)
    spun(p, "Hardware", (0, 0, 4.7), (0, 0, 6.3), [(0, 1.2), (.2, 2.0), (.8, 2.0), (1, 1.7)], 14)
    torn(p, "Primary", lambda u, v: at(360 * u, 2.05, 4.9 + 1.2 * v), 20, 2, .24, jag=.4, seed=51)
    spun(p, "Detail", (0, 0, 6.2), (0, 0, 7.0), [(0, 1.6), (.6, 1.6), (1, 1.25)], 8)
    spun(p, "Hardware", (0, 0, 6.9), (0, 0, 7.0), [(0, .6), (1, .5)], 8)
    wire(p, (0, 0, 4.9), (0, 0, 5.6), 2.22, 3, .12)

    # short thick neck and the mounting foot
    spun(p, "Hardware", (0, 0, -6.2), (0, 0, -.9), [(0, 2.3), (.12, 1.8), (.88, 1.8), (1, 2.2)], 16)
    for z in (-5.0, -2.6, -1.7):
        spun(p, "Detail", (0, 0, z), (0, 0, z + .4), ring(1.6, 2.35, .4, .1), 14)
    for a0, ch, seed in ((20, "Primary", 61), (200, "Secondary", 62)):
        torn(p, ch, (lambda a0: lambda u, v: at(a0 + 115 * u, 2.25, -5.7 + 2.6 * v))(a0), 8, 4, .28, jag=.45, seed=seed)
    wire(p, (0, 0, -4.4), (0, 0, -3.8), 2.55, 3, .13)
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-4.8, -4.8, 4.8, 4.8, 1.8), .8, .18)
    torn(p, "Secondary", flat_(face((-2.1, 0, -6.1), X, Y, Z), 4.3, 7.8), 8, 10, .26, jag=.3, seed=31)
    torn(p, "Primary", flat_(face((2.2, .2, -6.02), (1, .07, 0), (-.07, 1, 0), Z), 4.2, 7.4), 8, 10, .26, holes=[(.7, .2, .1)], jag=.3, seed=32)
    patch(p, "Accent", face((2.6, -2.4, -5.85), X, Y, Z), 2.4, 2.0, 33, -.4)
    weld(p, [(-.1, -4.2, -5.9), (.25, -1.5, -5.8), (-.2, 1.5, -5.8), (.1, 4.2, -5.9)], .25)
    for x, y in ((-3.8, 2.8), (-2.7, 3.9), (3.8, 2.8), (-3.7, -2.9), (2.7, -3.9)):
        p.bolt(frame((0, 0, -5.9), X, Y), x, y, 0, .45, "Detail")
    for d, r in ((315, .34), (135, .28)):
        braid(p, [at(d, 3.9, -6.0), at(d + 6, 4.6, -4.6), at(d + 3, 3.9, -2.0), at(d, 2.8, -.5)], r)

    # rust and scratches
    for k, (d, r, lift) in enumerate(((20, 4.4, .45), (105, 5.6, .6), (160, 4.2, .35), (200, 5.9, .5), (345, 4.6, .35), (50, 4.6, -.3), (190, 4.4, -.3), (320, 5.6, -.4))):
        f = on(d, r, lift)
        rust(p, (lambda f: lambda u, v: f @ V(((u - .5) * 2.2, (v - .5) * 2.0, 0)))(f), .5, .5, .3, .3, k, lift=.14)
    chips(p, 20, 3, "Primary", .8)
    chips(p, 14, 5, "Secondary", .8)
    return b
