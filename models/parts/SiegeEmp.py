"""SiegeEmp: three coils of thick iron bar, clamped by four heavy brackets on a thick column under a flat armored cap."""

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
# the three coils: outer radius, bottom, top, turns of bar
COILS = ((6.35, -4.6, -2.7, 32), (5.4, -1.2, .6, 28), (4.45, 2.1, 3.75, 22))


def rivet(q, at, out, r=.36, ch="Accent"):
    """The tier's huge domed rivet without its washer: half the triangles, so the light model keeps the domes."""
    at, n = Vector(at), Vector(out).normalized()
    spun(q, ch, at - n * .03, at + n * r * .95, [(0, r * 1.1), (.55, r * .9), (1, r * .3)], 8)


def build():
    b = Remake("SiegeEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(LOOK)

    def at(a, r, z):
        return V(math.cos(a) * r, math.sin(a) * r, z)

    def out(a, z, r):  # a face that looks away from the axis
        return face(at(a, r, z), (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0))

    # the core: a thick iron column with keyed bands in the gaps
    spun(p, "Primary", (0, 0, -5.6), (0, 0, 5.4), [(0, 2.3), (1, 2.1)], 18)
    for z in (-1.8, 1.45, 4.5):
        keyring(p, (0, 0, z), Z, 2.75, .55, .7, 6, "Secondary", math.pi / 4, 24)

    # windings of thick bar around a dark former
    for R, z0, z1, turns in COILS:
        spun(p, "Hardware", (0, 0, z0 + .3), (0, 0, z1 - .3), [(0, R - 1.75), (0, R - .4), (1, R - .4), (1, R - 1.75), (0, R - 1.75)], 24)
        loop = ((R - 1.9, z0 + .5), (R - .5, z0), (R, z0 + .5), (R, z1 - .5), (R - .5, z1), (R - 1.9, z1 - .5))
        w = TAU * R / turns * .29
        for i in range(turns):
            t = TAU * (i + .5) / turns
            if min(abs(math.remainder(t - k * math.pi / 2, TAU)) for k in range(4)) * R < 1.05:
                continue
            pts = [at(t + TAU / turns * .5 * (k / 6 - .5), r, z) for k, (r, z) in enumerate(loop + loop[:1])]
            pipe(p, "Secondary", pts, w, 5, 1)
        # feed arms from the core to the coil
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            p.slab("Primary", frame(at(a, 1.8, (z0 + z1) / 2 - .35), at(a, 1, 0), at(a + math.pi / 2, 1, 0)), box(0, -.45, R - 3.4, .45, .1), .7, .12)

    kept = b.node("keep_rivets", soft=0)  # the rivets on the clamp faces survive in the light model

    # four upright brackets: a heavy clamp around each coil, a ribbed insulator in every gap
    for k in range(4):
        a = k * math.pi / 2
        u, side = at(a, 1, 0), at(a + math.pi / 2, 1, 0)
        for n, (R, z0, z1, _) in enumerate(COILS):
            f = frame(side * .9, u, Z)  # a side view of the clamp, grows toward -side
            jaw = [(R - 2.2, z0 - .32), (R - .35, z0 - .32), (R + .15, z0 + .12), (R + .15, z1 - .12), (R - .35, z1 + .32), (R - 2.2, z1 + .32), (R - 2.2, z1), (R - .55, z1), (R - .1, z1 - .45), (R - .1, z0 + .45), (R - .55, z0), (R - 2.2, z0)]
            p.slab("Primary", f, jaw, 1.8, .14)
            zm, h = (z0 + z1) / 2, (z1 - z0) / 2
            g = out(a, zm, R + .08)
            p.slab("Secondary", g, box(-1.15, -h - .25, 1.15, h + .25, .4), .3, .1)
            p.slab("Accent", g @ Matrix.Translation((0, 0, .28)), box(-1.15, -.15, 1.15, .15), .1, .03)
            for x in (-.6, .6):
                for y in (-h * .58, h * .58):
                    rivet(kept, g @ V(x, y, .3), u, .29)
            scars(p, g @ Matrix.Translation((0, h * .2, 0)), 1, .3, .2, .3, 3 + k * 3 + n)
            top = frame(at(a, R - 1.0, z1 + .3), u, side)
            p.slab("Secondary", top, box(-.75, -.75, .75, .75, .3), .25, .08)
            rivet(p, at(a, R - 1.0, z1 + .55), Z, .3)
        # insulators: foot to coil, coil to coil, coil to cap
        for r, lo, hi in ((5.1, -5.6, -4.9), (4.3, -2.3, -1.55), (3.35, 1.0, 1.75), (2.8, 4.1, 5.4)):
            prof = [(0, .55), (.2, .8), (.4, .48), (.6, .8), (.8, .48), (1, .55)]
            spun(p, "Hardware", at(a, r, lo - .2), at(a, r, hi + .2), prof, 10)

    # the blunt cap
    spun(p, "Primary", (0, 0, 5.1), (0, 0, 6.15), [(0, 2.7), (.3, 3.5), (.8, 3.5), (1, 3.2)], 16)
    keyring(p, (0, 0, 5.65), Z, 3.75, .55, .5, 8, "Secondary", 0, 24)
    f = frame((0, 0, 6.1), X, Y)
    p.slab("Secondary", f, poly(8, 2.9, TAU / 16), .55, .18)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, .5)), poly(8, 1.9, TAU / 16), .12, .03)
    p.slab("Primary", f @ Matrix.Translation((0, 0, .55)), poly(8, 1.7, TAU / 16), .4, .14)
    for i in range(8):
        a = TAU * i / 8
        rivet(p, at(a, 2.3, 6.65), Z, .3)
    rivet(p, (0, 0, 7.0 - .25), Z, .65, "Detail")

    # foot: stepped slabs, buttress ribs up the core
    f = frame((0, 0, -7), X, Y)
    p.slab("Primary", f, box(-6.4, -6.4, 6.4, 6.4, 2.2), .8, .22)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, .75)), box(-5.7, -5.7, 5.7, 5.7, 2.0), .25, .05)
    p.slab("Secondary", f @ Matrix.Translation((0, 0, .95)), box(-5.8, -5.8, 5.8, 5.8, 2.1), .5, .16)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        rivet(p, at(a, 6.2, -5.55), Z, .48)
        buttress(p, at(a, 2.1, -5.55), at(a, 5.2, -5.55), Z, 1.5, .9)
        g = out(a - math.pi / 4, -6.55, 6.38)
        p.slab("Accent", g, box(-3.2, -.14, 3.2, .14), .12, .04)

    # cables from the foot up to each coil, between the brackets
    for (R, z0, _, _), deg in zip(COILS, (22, 135, 248)):
        a = math.radians(deg)
        p.slab("Primary", frame(at(a, 5.3, -5.6), at(a, 1, 0), at(a + math.pi / 2, 1, 0)), box(-.6, -.6, .6, .6, .25), .5, .14)
        high = [at(a, 5.3, -5.2), at(a + .12, min(6.3, R + .9), (z0 - 5) / 2 - .2), at(a + .2, R - .5, z0 - .1)]
        braid(p, high, .27, "Accent")
    return b
