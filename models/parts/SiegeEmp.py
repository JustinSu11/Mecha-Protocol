"""SiegeEmp: three coils of thick iron bar, clamped by four heavy brackets on a thick column under a flat armored cap."""

from kit.kit import along, inset
from kit.remake import *  # noqa: F403
from kit.tier_siege import *  # noqa: F403
from parts.RiotEmp import low, turns

GRADE = "Siege"
PAINTS = dict(PAINT)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
PLAIN = 10500
# the three coils: outer radius, bottom, top, loops of bar on each side
COILS = ((6.35, -4.6, -2.7, 6), (5.4, -1.2, .6, 6), (4.45, 2.1, 3.75, 5))


def rivet(q, at, out, r=.36, ch="Accent"):
    """The tier's huge domed rivet without its washer: half the triangles, so the light model keeps the domes."""
    at, n = Vector(at), Vector(out).normalized()
    f = along(at - n * .03, at + n)
    bm = q.mesh[ch]
    low_, high = [[bm.verts.new(f @ Vector((math.cos(math.tau * i / 6) * r * k, math.sin(math.tau * i / 6) * r * k, h))) for i in range(6)] for k, h in ((1.1, 0), (.8, r * .65))]
    top = bm.verts.new(f @ Vector((0, 0, r * .98)))
    for i in range(6):
        bm.faces.new((low_[i], low_[(i + 1) % 6], high[(i + 1) % 6], high[i]))
        bm.faces.new((high[i], high[(i + 1) % 6], top))


def band(q, z, r, w, th, n, turn=0.0):
    """The tier's keyed band around the axis, with plain domes on its blocks."""
    spun(q, "Secondary", (0, 0, z - w / 2), (0, 0, z + w / 2), [(0, r - th), (0, r - .16), (.16 / w, r), (1 - .16 / w, r), (1, r - .16), (1, r - th), (0, r - th)], 16)
    wide, high = min(math.tau * r / n * .42, 1.25), w * 1.12
    for i in range(n):
        a = math.tau * i / n + turn
        e = Vector((math.cos(a), math.sin(a), 0))
        f = face(e * (r - .12) + Vector((0, 0, z)), Vector(Z).cross(e), Z, e)
        x, y = wide / 2, high / 2
        q.slab("Accent", f, [(-x, -y), (-x * .36, -y * .6), (x * .36, -y * .6), (x, -y), (x, y), (x * .36, y * .6), (-x * .36, y * .6), (-x, y)], .42, .08)


def build():
    b = Remake("SiegeEmp", (14, 14, 14), PAINTS, MESHES)
    # Everything is built low and clean and kept exactly as it is, so that nothing gets torn by taking triangles away.
    p = b.node("keep", soft=0)
    low(p)
    b.shine = dict(LOOK)

    def at(a, r, z):
        return V(math.cos(a) * r, math.sin(a) * r, z)

    def out(a, z, r):  # a face that looks away from the axis
        return face(at(a, r, z), (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0))

    # the core: a thick iron column with keyed bands in the gaps
    spun(p, "Primary", (0, 0, -5.6), (0, 0, 5.4), [(0, 2.3), (1, 2.1)], 14)
    for z in (-1.8, 1.45, 4.5):
        band(p, z, 2.75, .55, .7, 6, math.pi / 4)

    # windings of thick bar around a dark former
    for R, z0, z1, loops in COILS:
        spun(p, "Hardware", (0, 0, z0 + .3), (0, 0, z1 - .3), [(0, R - 1.75), (0, R - .4), (1, R - .4), (1, R - 1.75), (0, R - 1.75)], 24)
        # on each side from block to block
        edge_ = math.asin(1.22 / R)
        for q in range(4):
            a = q * math.pi / 2
            turns(p, "Secondary", (z0 + z1) / 2, R - 1.9, R, (z1 - z0) / 2, .65 if R > 5 else .6, a + edge_, a + math.pi / 2 - edge_, loops, inner=False)
        # feed arms from the core to the coil
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            p.slab("Primary", frame(at(a, 1.8, (z0 + z1) / 2 - .35), at(a, 1, 0), at(a + math.pi / 2, 1, 0)), box(0, -.45, R - 3.4, .45, .1), .7, .12)

    # four upright brackets: a heavy clamp around each coil, a ribbed insulator in every gap
    for q in range(4):
        a = q * math.pi / 2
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
                    rivet(p, g @ V(x, y, .3), u, .29)
            top = frame(at(a, R - 1.0, z1 + .3), u, side)
            p.slab("Secondary", top, box(-.75, -.75, .75, .75, .3), .25, .08)
            rivet(p, at(a, R - 1.0, z1 + .55), Z, .3)
        # insulators: foot to coil, coil to coil, coil to cap
        for r, lo, hi in ((5.1, -5.6, -4.9), (4.3, -2.3, -1.55), (3.35, 1.0, 1.75), (2.8, 4.1, 5.4)):
            prof = [(0, .55), (.2, .8), (.4, .48), (.6, .8), (.8, .48), (1, .55)]
            spun(p, "Hardware", at(a, r, lo - .2), at(a, r, hi + .2), prof, 8)

    # the blunt cap
    spun(p, "Primary", (0, 0, 5.1), (0, 0, 6.15), [(0, 2.7), (.3, 3.5), (.8, 3.5), (1, 3.2)], 16)
    band(p, 5.65, 3.75, .55, .5, 8)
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

    # cables: a red plug in a socket that you see whole, and a light grey hose into it
    def socket(a, r, half, plug, top=-5.05):
        """A socket that stands on the lowest step of the foot (-6.25) with a red plug in it."""
        p.slab("Primary", frame(at(a, r, -6.25), at(a, 1, 0), at(a + math.pi / 2, 1, 0)), box(-half, -half, half, half, .2), top + 6.25, .12)
        spun(p, "Accent", at(a, r, top), at(a, r, top + .45), [(0, plug), (.8, plug), (1, plug - .12)], 10)

    # the short lead at the front: from socket to socket outside the winding, high over the big rivet on the corner
    for deg in (31, 59):
        socket(math.radians(deg), 6.8, .5, .42)
    lead = [(31, 6.8, -4.8), (31.3, 6.9, -4.15), (34, 6.95, -3.7), (39, 6.98, -3.45), (45, 6.98, -3.38), (51, 6.98, -3.45), (56, 6.95, -3.7), (58.7, 6.9, -4.15), (59, 6.8, -4.8)]
    pipe(p, "Detail", [at(math.radians(d), r, z) for d, r, z in lead], .27, 6, 1)
    # the long hoses: their sockets stand outside the lowest winding, the hose rises from the plug in one curve
    for n, deg in ((1, 152), (2, 240)):
        R, z0 = COILS[n][:2]
        a = math.radians(deg)
        socket(a, 6.85, .55, .45)
        end = at(a, R - .6, z0 - .4)
        if n == 1:
            way = [(6.85, -4.8), (6.88, -3.9), (6.87, -3.1), (6.72, -2.45), (6.35, -1.95), (5.75, -1.7), (R - .6, z0 - .4)]
        else:
            way = [(6.85, -4.8), (6.88, -3.6), (6.75, -2.6), (6.35, -1.8), (6.0, -.8), (5.85, .2), (5.6, .95), (4.9, 1.5), (R - .6, z0 - .4)]
        pipe(p, "Detail", [at(a, r, z) for r, z in way], .27, 6, 2)
        p.slab("Primary", frame(end - V(0, 0, .05), at(a, 1, 0), at(a + math.pi / 2, 1, 0)), box(-.55, -.55, .65, .55, .2), .5, .1)
        spun(p, "Accent", end - V(0, 0, .45), end + V(0, 0, .05), [(0, .45), (1, .45)], 8)
    return b
