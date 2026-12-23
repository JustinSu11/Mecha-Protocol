"""SiegeShield: eight thick keyed petals with stepped slabs on their backs, a ribbed dark dish and a blunt post."""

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
def rivet(q, at, out, r=.36, ch="Accent"):
    """The tier's huge domed rivet without its washer: half the triangles, so the light model keeps the domes."""
    at, n = Vector(at), Vector(out).normalized()
    spun(q, ch, at - n * .03, at + n * r * .95, [(0, r * 1.1), (.55, r * .9), (1, r * .3)], 8)


def build():
    b = Remake("SiegeShield", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(LOOK)

    def at(a, r, z):
        return V(math.cos(a) * r, math.sin(a) * r, z)

    def dz(z):  # the dish is drawn deeper than it is built: this makes it shallow, with its rim at z = 3.65
        return 3.65 - (3.95 - z) * .8

    def sweep(ch, prof, mid, half, n=2):
        """A piece of the dish: a section of (radius, height), swept around the axis."""
        rings = []
        for k in range(n + 1):
            a = mid - half + 2 * half * k / n
            rings.append([tuple(at(a, r, dz(z))) for r, z in prof])
        p.loft(ch, FLAT, rings)

    def on(a, r, z, slope, off=0.0):
        """A frame on the back of the dish, looking down and out. slope: the (dr, dz) of the back there."""
        dr, up = slope[0], slope[1] * .8
        out = V(math.cos(a) * up, math.sin(a) * up, -dr).normalized()
        return face(at(a, r, dz(z)) + out * off, (-math.sin(a), math.cos(a), 0), (math.cos(a) * dr, math.sin(a) * dr, up), out), out

    low, high = (1.85, .9), (1.75, 2.65)
    for i in range(8):
        a = TAU * i / 8
        h = math.radians(19.5)
        # the petal: a dark shell, a stepped outer slab on its back, a heavy lip
        sweep("Primary", [(2.2, -1.2), (4.7, -.05), (6.55, 2.75), (6.7, 3.3), (6.1, 3.45), (4.45, .9), (2.2, -.35)], a, h)
        sweep("Secondary", [(3.0, -1.4), (4.85, -.5), (6.62, 2.18), (6.45, 2.65), (4.6, -.02), (3.0, -.8)], a, h - .07)
        sweep("Secondary", [(6.2, 2.95), (6.95, 2.95), (7.0, 3.15), (7.0, 3.65), (6.75, 3.95), (6.15, 3.95), (6.0, 3.6)], a, h)
        sweep("Accent", [(5.0, -.3), (5.2, -.38), (5.55, .15), (5.35, .23)], a, h - .06)
        for k in (-1, 1):
            f, out = on(a + k * .16, 6.0, 1.24, high)
            rivet(p, at(a + k * .16, 6.0, dz(1.24)), out, .34)
        f, out = on(a, 4.0, -.92, low)
        p.slab("Primary", f, box(-.75, -.65, .75, .65, .2), .3, .1)
        rivet(p, f @ V(0, 0, .28), out, .32, "Detail")
        rivet(p, at(a, 6.45, dz(3.95)), Z, .34)
        if i % 2 == 0:
            f, out = on(a, 5.75, .9, high)
            scars(p, f, 2, .7, .35, .03, 5 + i)
        # dark inside, full of ribs
        sweep("Hardware", [(1.8, -.75), (4.4, .75), (6.1, 3.25), (5.95, 3.4), (4.25, 1.05), (1.8, -.35)], a, math.pi / 8 + .01)
        for k, (r1, z1) in ((0, (5.95, 3.45)), (1, (5.4, 2.6))):
            t = a + k * math.pi / 8
            pipe(p, "Primary", [at(t, 1.8, dz(-.15)), at(t, 4.3, dz(1.2)), at(t, r1, dz(z1))], .28 - k * .06, 6, 1)
    # two rings of rib around the inside
    for r, z in ((3.3, .7), (5.0, 2.2)):
        pipe(p, "Secondary", [at(TAU * i / 24, r, dz(z)) for i in range(25)], .2, 6, 1)

    # the emitter post, thick and blunt
    spun(p, "Hardware", (0, 0, -1.4), (0, 0, -.1), [(0, 2.4), (.8, 2.4), (1, 2.1)], 20)
    spun(p, "Primary", (0, 0, -.2), (0, 0, 5.7), [(0, 1.55), (1, 1.4)], 18)
    for z in (.9, 2.3, 3.7):
        keyring(p, (0, 0, z), Z, 2.0, .55, .55, 0, "Secondary", 0, 18)
    keyring(p, (0, 0, 4.85), Z, 2.15, .6, .7, 6, "Primary", 0, 18)
    f = frame((0, 0, 5.4), X, Y)
    p.slab("Secondary", f, poly(8, 2.3, TAU / 16), 1.0, .28)
    p.slab("Accent", f @ Matrix.Translation((0, 0, .95)), poly(8, 1.6, TAU / 16), .16, .04)
    p.slab("Primary", f @ Matrix.Translation((0, 0, 1.05)), poly(8, 1.35, TAU / 16), .4, .14)
    rivet(p, (0, 0, 6.4), Z, .62, "Detail")
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        buttress(p, at(a, 1.3, -.1), at(a, 3.4, -.1), Z, 1.7, .55)
        rivet(p, at(a - math.pi / 4, 1.6, 6.4), Z, .28)

    # the neck and the struts to the petals
    spun(p, "Primary", (0, 0, -5.5), (0, 0, -1.3), [(0, 2.7), (.2, 2.2), (.8, 2.2), (1, 2.6)], 20)
    keyring(p, (0, 0, -3.5), Z, 2.85, 1.0, .8, 8, "Secondary", 0, 24)
    for k in range(4):
        a = TAU * k / 4
        absorber(p, at(a, 5.4, -5.3), at(a, 5.0, .25), .6)
        p.slab("Primary", frame(at(a, 5.4, -5.75), at(a, 1, 0), at(a + math.pi / 2, 1, 0)), box(-.85, -.85, .85, .85, .35), .45, .14)
        a += math.pi / 4
        pipe(p, "Primary", [at(a, 2.2, -4.5), at(a, 4.5, .05)], .55, 8, 1)
        spun(p, "Hardware", at(a, 3.0, -3.07), at(a, 3.7, -1.73), [(0, .7), (.15, .85), (.85, .85), (1, .7)], 10)
        spun(p, "Detail", at(a, 3.25, -2.59), at(a, 3.45, -2.21), [(0, .95), (1, .95)], 10)

    # foot: two stepped slabs
    f = frame((0, 0, -7), X, Y)
    p.slab("Primary", f, poly(8, 6.9, TAU / 16), .8, .22)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, .75)), poly(8, 6.0, TAU / 16), .25, .05)
    p.slab("Secondary", f @ Matrix.Translation((0, 0, .95)), poly(8, 6.1, TAU / 16), .5, .16)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        rivet(p, at(a, 5.1, -5.55), Z, .48)
        rivet(p, at(a, 3.6, -5.55), Z, .36, "Detail")
    for k in range(8):
        a = TAU * k / 8
        g = face(at(a, 6.36, -6.6), (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0))
        p.slab("Accent", g, box(-1.8, -.13, 1.8, .13), .1, .03)
    return b
