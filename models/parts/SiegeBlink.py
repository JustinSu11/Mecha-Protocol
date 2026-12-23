"""SiegeBlink: a jump gate of six thick slab segments, keyed together, held by two heavy clamps on shock absorbers."""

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
CZ = 1.0  # height of the gate's middle


def rivet(q, at, out, r=.36, ch="Accent"):
    """The tier's huge domed rivet without its washer: half the triangles, so the light model keeps the domes."""
    at, n = Vector(at), Vector(out).normalized()
    spun(q, ch, at - n * .03, at + n * r * .95, [(0, r * 1.1), (.55, r * .9), (1, r * .3)], 8)


def build():
    b = Remake("SiegeBlink", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(LOOK)
    ring_at = frame((0, 0, CZ), X, Z)  # local z runs along -y

    def at(a, r, y):
        return V(math.cos(a) * r, y, CZ + math.sin(a) * r)

    # the dark joint ring behind everything, it bounds the hole
    spun(p, "Hardware", (0, -1.15, CZ), (0, 1.15, CZ), [(0, 2.75), (.12, 2.6), (.88, 2.6), (1, 2.75), (1, 4.6), (0, 4.6), (0, 2.75)], 32)

    # six armored segments: a dark core, a stepped layer, a light outer slab front and back, a light cap on the rim
    for i in range(6):
        m = math.pi / 2 + i * math.pi / 3
        a0, a1 = m - math.radians(27.5), m + math.radians(27.5)
        arc(p, "Primary", ring_at, 3.0, 5.55, a0, a1, -1.45, 1.45, .2, 6)
        arc(p, "Secondary", ring_at, 5.35, 6.0, a0 + .09, a1 - .09, -1.75, 1.75, .2, 5)
        arc(p, "Accent", ring_at, 2.95, 3.3, a0 + .03, a1 - .03, -1.75, 1.75, .08, 5)
        for s in (-1, 1):
            z0, z1 = sorted((s * 1.4, s * 1.68))
            arc(p, "Hardware", ring_at, 3.55, 5.15, a0 + .06, a1 - .06, z0, z1, .06, 5)
            z0, z1 = sorted((s * 1.62, s * 2.05))
            arc(p, "Secondary", ring_at, 3.5, 5.2, a0 + .07, a1 - .07, z0, z1, .17, 5)
            for k in (-1, 1):
                rivet(p, at(m + k * .27, 4.35, s * 2.05), (0, s, 0), .32)
            # a raised keeper bar in the middle of each slab
            f = face(at(m, 4.35, s * 2.0), (-math.sin(m), 0, math.cos(m)), (math.cos(m), 0, math.sin(m)), (0, s, 0))
            p.slab("Primary", f, box(-.38, -1.05, .38, 1.05, .2), .4, .12)
            rivet(p, f @ V(0, 0, .4), (0, s, 0), .22, "Detail")
            # battle marks on the outer slabs
            g = face(at(m, 4.35, s * 2.1), (-math.sin(m), 0, math.cos(m)), (math.cos(m), 0, math.sin(m)), (0, s, 0))
            scars(p, g @ Matrix.Translation((.85 if i % 2 else -.85, 0, 0)), 2, .25, .45, 0, 11 + i * 3 + s)
        # a rib across the rim cap
        f = face(at(m, 5.7, 0), (-math.sin(m), 0, math.cos(m)), (0, 1, 0), (math.cos(m), 0, math.sin(m)))
        if i != 3:
            p.slab("Primary", f, box(-.55, -1.95, .55, 1.95, .25), .3, .1)
            for k in (-1, 1):
                rivet(p, f @ V(0, k * 1.25, .3), f.to_3x3() @ V(0, 0, 1), .27)

    # keyed blocks lock the joints at the top and bottom
    for deg in (60, 120, 240, 300):
        a = math.radians(deg)
        out = (math.cos(a), 0, math.sin(a))
        f = face(at(a, 5.45, 0), (-math.sin(a), 0, math.cos(a)), (0, 1, 0), out)
        keyblock(p, f, 1.5, 2.9, .45, "Primary")
        for s in (-1, 1):
            spun(p, "Hardware", at(a, 4.2, s * 1.3), at(a, 4.2, s * 1.85), [(0, .62), (.7, .62), (1, .45)], 8)
            rivet(p, at(a, 4.2, s * 1.85), (0, s, 0), .34, "Detail")

    # four short dark prongs into the hole
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        spun(p, "Hardware", at(a, 3.0, 0), at(a, 1.75, 0), [(0, .62), (.3, .62), (.34, .44), (.75, .4), (1, .18)], 10)
        spun(p, "Detail", at(a, 2.72, 0), at(a, 2.45, 0), [(0, .6), (.2, .68), (.8, .68), (1, .6)], 10)

    # the two clamps: a body outside the rim, jaws over both faces, slabs on the free side
    for s in (-1, 1):
        f = face((s * 5.45, 0, CZ), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Primary", f, box(-2.5, -1.9, 2.5, 1.9, .6), .75, .18)
        stack(p, f @ Matrix.Translation((0, 0, .72)), box(-2.25, -1.65, 2.25, 1.65, .55), ("Secondary", "Primary"), .36, .42, 0)
        for y in (-1.35, 1.35):
            for z in (-.75, .75):
                rivet(p, (s * 6.55, y, CZ + z), (s, 0, 0), .3)
        p.slab("Accent", f @ Matrix.Translation((0, 0, 1.45)), box(-1.6, -.14, 1.6, .14), .14, .04)
        scars(p, f @ Matrix.Translation((0, .75, 1.52)), 2, .8, .2, 0, 40 + s)
        for t in (-1, 1):
            j = face((s * 4.75, t * 2.05, CZ), (s, 0, 0), (0, 0, 1), (0, t, 0))
            p.slab("Primary", j, [(-1.05, -.8), (-.6, -1.25), (1.5, -1.6), (1.5, 1.6), (-.6, 1.25), (-1.05, .8)], .55, .16)
            p.slab("Secondary", j @ Matrix.Translation((0, 0, .55)), box(-.55, -.85, 1.2, .85, .3), .28, .1)
            for z in (-.45, .45):
                rivet(p, j @ V(.35, z, .83), (0, t, 0), .3)

    # foot: two layers of slab, stepped
    f = frame((0, 0, -7), X, Y)
    p.slab("Primary", f, box(-6.6, -5.4, 6.6, 5.4, 1.5), .85, .22)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, .8)), box(-5.9, -4.7, 5.9, 4.7, 1.3), .25, .05)
    p.slab("Secondary", f @ Matrix.Translation((0, 0, 1.0)), box(-6.0, -4.8, 6.0, 4.8, 1.35), .5, .16)
    for x in (-4.0, 4.0):
        for y in (-3.9, 3.9):
            rivet(p, (x, y, -5.5), Z, .46)
    for y in (-4.95, 4.95):
        p.slab("Accent", face((0, y * 1.085, -6.55), X, Z, (0, y, 0)), box(-4.6, -.14, 4.6, .14), .12, .04)

    # the saddle the gate sits in
    s0 = face((0, -2.45, 0), X, Z, (0, 1, 0))
    p.slab("Primary", s0, [(-3.6, -5.6), (3.6, -5.6), (3.0, -3.7), (1.8, -4.15), (-1.8, -4.15), (-3.0, -3.7)], 4.9, .25)
    for t in (-1, 1):
        g = face((0, t * 2.45, -4.85), X, Z, (0, t, 0))
        p.slab("Secondary", g, [(-2.6, -.6), (2.6, -.6), (2.2, .5), (-2.2, .5)], .3, .1)
        for x in (-1.5, 0, 1.5):
            rivet(p, (x, t * 2.75, -4.9), (0, t, 0), .3)
        for x in (-2.4, 2.4):
            buttress(p, (x, t * 2.6, -5.55), (x, t * 4.7, -5.55), Z, 2.2, .8)
    # shock absorbers carry the clamps
    for s in (-1, 1):
        for t in (-1, 1):
            absorber(p, (s * 5.75, t * 2.7, -5.1), (s * 5.55, t * 1.25, -.75), .58)
            p.slab("Primary", frame((s * 5.75, t * 2.7, -5.55), X, Y), box(-.85, -.85, .85, .85, .35), .5, .15)
        p.slab("Primary", frame((s * 5.6, 0, CZ - 2.35), X, Y), box(-.8, -1.8, .8, 1.8, .35), .55, .15)
        braid(p, [(s * 3.4, -3.6, -5.6), (s * 4.3, -3.4, -3.8), (s * 5.3, -1.8, -2.6), (s * 5.5, -.6, -1.4)], .26, "Accent")
    return b
