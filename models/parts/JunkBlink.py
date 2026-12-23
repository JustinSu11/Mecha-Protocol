"""JunkBlink: a jump gate made of six scraps of ring, clamped, welded and wired together."""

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
CZ = 1.0  # height of the gate's middle


def at(deg, r, y=0.0):  # a point on the gate: 0 degrees = +x, 90 = up
    a = math.radians(deg)
    return V((math.cos(a) * r, y, CZ + math.sin(a) * r))


def out(deg):
    return at(deg, 1) - at(0, 0)


def ring_face(a0, a1, r0, r1, y):
    return lambda u, v: at(a0 + (a1 - a0) * u, r0 + (r1 - r0) * v, y)


def ring_skin(a0, a1, r, y0, y1):
    return lambda u, v: at(a0 + (a1 - a0) * u, r, y0 + (y1 - y0) * v)


def on_face(deg, r, y, turn=0.0):  # a flat frame on the front (y > 0) or back of the gate
    tangent = out(deg + 90 + turn)
    return face(at(deg, r, y), tangent, out(deg + turn), (0, 1 if y > 0 else -1, 0))


def build():
    b = Remake("JunkBlink", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    junk_look(b)

    # the inner frame: a dark ring that carries the scraps, seen in the joints and where the plate is gone
    spun(p, "Hardware", at(0, 0, -1.25), at(0, 0, 1.25), ring(3.55, 4.25, 2.5, .2), 30)
    spun(p, "Hardware", at(0, 0, -.55), at(0, 0, .55), ring(5.0, 5.45, 1.1, .15), 30)
    for d in range(8, 360, 20):  # ribs
        pipe(p, "Detail", [at(d, 4.1, 1.0), at(d + 3, 5.3, .6)], .17, 5)
        pipe(p, "Detail", [at(d, 4.1, -1.0), at(d - 3, 5.3, -.6)], .17, 5)

    # six scraps: front, back and outer skin. No two from the same sheet, and the upper right front plate is gone
    front = ["Accent", "Primary", "Secondary", "Primary", "Secondary", "Primary"]
    front[0] = None
    back = ["Primary", "Secondary", "Primary", "Accent", "Primary", "Secondary"]
    skin = ["Secondary", "Primary", "Accent", "Secondary", "Primary", "Red"]
    for i in range(6):
        a0, a1 = 60 * i + 3.5, 60 * i + 56.5
        lift = (.0, .1, -.08, .06, .12, -.05)[i]
        if front[i]:
            torn(p, front[i], ring_face(a0, a1, 3.6, 5.85, 1.72 + lift), 10, 4, .36, jag=.3, seed=i + 3, holes=[(.7, .45, .14)] if i == 4 else ())
        torn(p, back[i], ring_face(a1, a0, 3.6, 5.85, -1.72 - lift), 10, 4, .36, jag=.3, seed=i + 13, holes=[(.3, .55, .15)] if i == 1 else ())
        torn(p, skin[i], ring_skin(a0 + 1, a1 - 1, 5.78 + lift * .5, 1.95, -1.95), 10, 4, .34, jag=.35, seed=i + 23)
        # inner lip of the hole
        torn(p, "Red" if i % 2 else "Hardware", ring_skin(a0 + 3, a1 - 3, 3.55, -1.6, 1.6), 8, 2, .24, jag=.3, seed=i + 33)

    # the open segment shows its winding and two hoses
    coil(p, "Accent", at(12, 4.7, .75), at(48, 4.7, .75), .62, 8, .13, 5, 12)
    pipe(p, "Detail", [at(6, 5.0, 1.0), at(20, 5.3, 1.8), at(36, 4.2, 1.9), at(55, 4.7, 1.0)], .2, 6)
    strap(p, [at(30, 3.4, 1.7), at(29, 4.8, 2.25), at(33, 6.0, 1.6)], .7, out(120), "Hardware", .28)

    # fat welds over the joints, on both faces
    for d in (60, 120, 240, 300):
        for y in (1.95, -1.95):
            weld(p, [at(d - 2, 3.8, y), at(d + 2.5, 4.4, y * 1.04), at(d - 1.5, 5.1, y), at(d + 1.5, 5.8, y * .98)], .24)
        weld(p, [at(d + 1, 5.95, -1.6), at(d - 2, 6.0, 0), at(d + 2, 5.95, 1.6)], .22)

    # crooked patches over patches
    patch(p, "Accent", on_face(148, 4.75, 2.1, 6), 2.6, 1.7, 5, .22)
    patch(p, "Primary", on_face(276, 4.8, 2.05, -5), 2.8, 1.8, 8, -.25)
    patch(p, "Secondary", on_face(272, 4.7, 2.4, -5), 1.5, 1.3, 9, .3)
    patch(p, "Secondary", on_face(88, 4.75, -2.1, 3), 2.7, 1.8, 11, -.18)
    patch(p, "Accent", on_face(322, 4.75, -2.1, 3), 2.2, 1.6, 12, .24)
    for d, y in ((78, 2.0), (102, 2.0), (206, 2.0), (330, 2.1), (45, -2.0), (170, -2.0), (255, -2.0)):
        p.bolt(on_face(d, 4.9, y), 0, 0, 0, .34, "Detail")

    # bent straps over the skin, wire round the top
    for d, ch in ((96, "Hardware"), (218, "Hardware"), (312, "Hardware")):
        strap(p, [at(d, 4.6, 2.1), at(d + 2, 5.85, 1.8), at(d - 3, 5.87, 0), at(d + 1, 5.85, -1.8), at(d, 4.6, -2.1)], .85, out(d + 90), ch, .26)
    for d0, n in ((68, 5), (190, 4)):  # wire lashed round the ring, turn by turn
        for k in range(n):
            d = d0 + 2.6 * k
            loop = [at(d, 3.35, 2.1), at(d, 5.9, 2.15), at(d + 1, 6.0, 0), at(d, 5.9, -2.15), at(d, 3.35, -2.1), at(d + 2, 3.3, 0), at(d + 2.6, 3.35, 2.1)]
            pipe(p, "Detail", loop, .13, 5, 1)

    # two big clamps, left and right, not a matching pair
    for side, ch, tall in ((1, "Primary", 1.45), (-1, "Secondary", 1.15)):
        X0 = side
        for y in (2.15, -2.15):
            f = face((X0 * 5.0, y, CZ), (1, 0, 0), (0, 0, 1), (0, 1 if y > 0 else -1, 0))
            p.slab(ch, f, box(-1.7, -tall, 1.9, tall, .55), .42, .1)
            for x, z in ((-1.1, -.65), (1.2, -.6), (1.2, .7), (-1.1, .7)):
                p.bolt(f, x, z * tall / 1.3, .42, .3, "Detail")
        p.slab("Hardware", face((X0 * 6.2, -2.2, CZ), (0, 0, 1), (0, 1, 0) if side < 0 else (0, -1, 0), (X0, 0, 0)), box(-tall * .75, -4.4 if side > 0 else 0, tall * .75, 0 if side > 0 else 4.4, .3), .75, .12)
        for y in (-1.1, 1.1):
            spun(p, "Detail", (X0 * 6.5, y, CZ), (X0 * 7.0, y, CZ), [(0, .5), (.7, .5), (1, .34)], 6)
        pipe(p, "Hardware", [(X0 * 3.7, 2.45, CZ), (X0 * 3.7, -2.45, CZ)], .34, 8, 1)

    # four short prongs into the hole, one bent
    for i, d in enumerate((45, 135, 225, 315)):
        bend = 7 if i == 2 else 0
        base, tip = at(d, 3.9), at(d + bend, 2.05)
        spun(p, "Hardware", base, base.lerp(tip, .45), [(0, 1.0), (.6, .9), (1, .68)], 8)
        spun(p, "Hardware", base.lerp(tip, .4), tip, [(0, .58), (.7, .46), (1, .3)], 8)
        spun(p, "Detail", base.lerp(tip, .86), tip.lerp(base, -.04), [(0, .47), (.6, .4), (1, .26)], 8)
        spun(p, "Detail", base.lerp(tip, .3), base.lerp(tip, .52), ring(.45, .78, .3, .08), 10)
        wire(p, base.lerp(tip, .62), base.lerp(tip, .86), .45, 2.5, .09)

    # mounting foot: a thick dark plate with scraps welded on, and a squat saddle for the ring
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.0, -3.2, 5.0, 3.2, 1.1), .9, .18)
    torn(p, "Secondary", flat_(face((-2.4, .1, -6.0), X, Y, Z), 4.7, 5.9), 8, 8, .26, jag=.35, seed=51)
    torn(p, "Primary", flat_(face((2.5, -.1, -5.92), (1, .06, 0), (-.06, 1, 0), Z), 4.6, 5.7), 8, 8, .26, holes=[(.7, .25, .11)], jag=.35, seed=52)
    for x, y in ((-4.0, -2.4), (-4.0, 2.4), (4.0, 2.4), (-1.0, 2.5), (1.4, -2.5)):
        p.bolt(frame((0, 0, -5.9), X, Y), x, y, .0, .42, "Detail")
    weld(p, [(-.1, -3.0, -5.75), (.2, -1, -5.7), (-.15, 1, -5.7), (.1, 3.0, -5.75)], .24)
    for y, ch, seed in ((2.05, "Primary", 61), (-2.05, "Accent", 62)):
        torn(p, ch, flat_(face((0, y, -5.0), X, Z, (0, 1 if y > 0 else -1, 0)), 4.8 if y > 0 else 4.0, 1.9), 9, 4, .34, jag=.35, seed=seed)
        for x in (-1.5, 1.5):
            p.bolt(face((x, y, -5.1), X, Z, (0, 1 if y > 0 else -1, 0)), 0, 0, .15, .32, "Detail")
    p.slab("Hardware", frame((0, 0, -6.3), X, Y), box(-2.2, -1.75, 2.2, 1.75, .5), 1.9, .2)
    # struts from the foot to the ring, one with a spring
    for x, d in ((-4.3, 222), (4.3, 318)):
        a, c = V((x, .2 if x > 0 else -.2, -6.2)), at(d, 5.6, 0)
        lug(p, a + V((0, -.7, .25)), a + V((0, .7, .25)), .55)
        pipe(p, "Detail", [a, c], .36, 8, 1)
        if x < 0:
            coil(p, "Accent", a.lerp(c, .15), a.lerp(c, .85), .62, 6, .14, 5, 12)
        else:
            pipe(p, "Hardware", [a.lerp(c, .1), a.lerp(c, .6)], .62, 8, 1)
    # cables from the foot to the clamps
    braid(p, [(3.0, -2.4, -5.9), (5.6, -3.0, -4.2), (5.9, -3.0, -1.6), (5.3, -2.5, .4)], .3)
    braid(p, [(-2.6, 2.6, -5.9), (-4.9, 3.1, -4.4), (-5.9, 2.9, -2.0), (-5.6, 2.4, .2)], .26)
    braid(p, [(-3.2, -2.4, -5.9), (-5.4, -2.9, -3.8), (-6.2, -2.2, -1.2), (-6.1, -.6, .3)], .22)

    # rust and scratches
    for k, (d, r, y) in enumerate(((75, 4.6, 1.93), (160, 5.2, 1.82), (232, 4.3, 1.9), (336, 4.5, 1.73), (20, 4.8, -1.9), (133, 4.4, -1.8), (210, 4.9, -1.85))):
        s = (lambda f: lambda u, v: f @ V(((u - .5) * 2.2, (v - .5) * 2.0, 0)))(on_face(d, r, y))
        rust(p, s, .5, .5, .3 + .06 * (k % 3), .3, k, lift=.24)
    chips(p, 24, 3, "Primary", .9)
    chips(p, 18, 5, "Secondary", .9)
    return b
