"""SalvageRamPlate: a wedge blade welded from panels of different machines, spliced along the ridge, on springs."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(PAINT)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 9500

def digits(q, f, text, h, ch, scraped=1):
    """The donor's stencil number. Whole bars (the game model drops anything under 0.6 studs), one of them scraped thin."""
    w, t = h * 0.6, h * 0.16
    x, k = -(len(text) * (w + 0.3) - 0.3) / 2, 0
    for c in text:
        bars = dict(a=(0, h / 2 - t, w, h / 2), g=(0, -t / 2, w, t / 2), d=(0, -h / 2, w, -h / 2 + t), f=(0, 0, t, h / 2), b=(w - t, 0, w, h / 2), e=(0, -h / 2, t, 0), c=(w - t, -h / 2, w, 0))
        for n, s in enumerate(SEG[c]):
            x0, y0, x1, y1 = bars[s]
            lift = 0.012 * n
            if k == scraped:
                y1 = y0 + (y1 - y0) * 0.5 if y1 - y0 < x1 - x0 else y1
            q.slab(ch, f, box(x + x0, y0, x + x1, y1), 0.1 + lift, 0.02)
            k += 1
        x += w + 0.3


def build():
    b = Remake("SalvageRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    b.shine = dict(MAT)

    def bolt(f, x, y, z, r=0.3, channel="Detail"):  # a plain hex head, cheap enough to last in the game model
        r = max(r, 0.26)  # smaller ones are dropped from the game model
        m = f @ Matrix.Translation((x, y, z))
        rings = [[(math.cos(TAU * i / 6) * r * k, math.sin(TAU * i / 6) * r * k, h * r) for i in range(6)] for k, h in ((1.2, -0.1), (0.85, 1.0))]
        p.loft(channel, m, rings)

    p.bolt = bolt
    kept = b.node("keepnumbers", soft=0)  # the donor numbers have to show in the game too
    surf = lambda x: 3.0 - abs(x) * 3.5 / 12  # y of the two front faces
    e = lambda d: V(d * 12, -3.5, 0).normalized()  # from the ridge out to a side
    n = lambda d: V(d * 3.5, 12, 0).normalized()

    def plane(d, s, z, lift):
        """A frame on one front face, s studs out from the ridge. `k` turns local x so that it points outwards."""
        g = face(V(0, 3, z) + e(d) * s + n(d) * lift, e(d), Z, n(d))
        return g, 1 if Vector(g.col[0][:3]).dot(e(d)) > 0 else -1

    def panel(d, ch, s0, s1, pts, ribs=0, holes=True):
        """A donor plate. `pts` are (s, z) on the face."""
        cs, cz = (s0 + s1) / 2, 1.3
        g, k = plane(d, cs, cz, -.9)
        outline = [(k * (s - cs), z - cz) for s, z in pts]
        if k < 0:
            outline.reverse()
        w = (s1 - s0) / 2
        donor(p, ch, g, outline, .9, ribs, w * 1.5, 2.1, ((-w + .7, -5.4), (w - .7, -5.4), (-w + .7, 2.0)) if holes else ())

    def seam(d, s, z0, z1, wide=1.1):
        """A bare steel splice with a row of new bolts."""
        g, k = plane(d, s, (z0 + z1) / 2, -.1)
        h = (z1 - z0) / 2
        p.slab("Ivory", g, box(-wide / 2, -h, wide / 2, h, .3), .45, .12)
        count = int(2 * h / 2.1)
        for i in range(count + 1):
            p.bolt(g, 0, -h + .5 + i * (2 * h - 1) / count, .4, .3, "Detail")

    # ---- the two faces: an orange hopper side and a white truck bed, their outer ends from other machines
    panel(-1, "Primary", .1, 8.4, [(.1, -5.1), (8.4, -5.1), (8.4, 7.5), (.1, 7.7)])
    panel(-1, "Secondary", 8.6, 12.5, [(8.6, -4.6), (12.5, -4.6), (12.5, 2.2), (8.6, 6.9)])
    panel(1, "Secondary", .1, 7.0, [(.1, -5.1), (7.0, -5.1), (7.0, 7.4), (.1, 7.4)])
    panel(1, "Accent", 7.2, 12.5, [(7.2, -4.8), (12.5, -4.8), (12.5, 2.4), (8.4, 7.7), (7.2, 7.7)])
    for d, s, top in ((-1, 8.5, 6.6), (1, 7.1, 7.1)):
        seam(d, s, -4.8, top)
    for d in (1, -1):
        seam(d, .55, -5.0, 7.3 if d > 0 else 7.6)
        # pressed ribs from the old body, above the ram
        for z, a, c in ((5.6, 1.5, 6.3), (3.9, 1.5, 6.3)):
            g, k = plane(d, (a + c) / 2, z, -.1)
            p.slab("Secondary" if d > 0 else "Primary", g, box(-(c - a) / 2, -.45, (c - a) / 2, .45, .4), .45, .2)
        # a steel kick plate with a bolt row across each face, above the lip
        g, k = plane(d, 6.2, -4.2, -.1)
        p.slab("Hardware", g, box(-5.6, -.55, 5.6, .55, .3), .3, .08)
        for i in range(7):
            p.bolt(g, -4.9 + i * 1.63, 0, .27, .3, "Detail")

    for d, s, z, text, ink, h in ((-1, 10.1, .2, "7", "Hardware", 3.0), (1, 9.65, .3, "26", "Secondary", 2.6), (-1, 4.2, -2.6, "", "", 0)):
        if text:
            g, k = plane(d, s, z, .02)
            digits(kept, g, text, h, ink, 2)

    # ---- the lip: a heavy bent edge off a sea green loader on one side, an orange one on the other
    for d, ch in ((-1, "Accent"), (1, "Primary")):
        g, k = plane(d, 6.25, -6.55, -1.0)
        p.slab(ch, g, box(-6.25, -1.4, 6.25, 1.4, .5), 1.65, .35)
        p.slab("Ivory", g @ Matrix.Translation((0, -.75, 1.55)), box(-5.9, -.42, 5.9, .42, .2), .28, .08)
        for i in range(8):
            p.bolt(g, -5.25 + i * 1.5, -.75, 1.8, .3, "Detail")
        for i in range(3):  # end blocks and raised pads
            p.slab(ch, g @ Matrix.Translation((-3.9 + i * 3.9, .6, 1.55)), box(-1.3, -.42, 1.3, .42, .25), .3, .1)

    # doubled brackets that tie each lip to the plates above it
    for d in (1, -1):
        for at_s, c2 in ((2.0, "Secondary"), (10.0, "Primary" if d < 0 else "Accent")):
            foot = V(0, 3, -5.7) + e(d) * at_s + n(d) * .85
            head = V(0, 3, -3.0) + e(d) * at_s + n(d) * .25
            twin_bracket(p, foot, head, .75, e(d), .25, "Ivory", c2)

    # the ridge lock: a plate over both splices at the top and at the bottom
    for z in (6.3, -5.0):
        p.slab("Hardware", face((0, 3.05, z), X, Z, Y), box(-.75, -.8, .75, .8, .3), .5, .14)
        p.bolt(face((0, 3.5, z), X, Z, Y), 0, 0, 0, .4, "Detail")

    # ---- two short blunt ram studs on bolted pads
    for d in (1, -1):
        x = d * 3.7
        g, k = plane(d, abs(x) * 1.04, 0, -.05)
        adapter(p, g, 4.4, 4.4, .45, .9, .3, (2, 2))
        y = surf(x)
        spun(p, "Hardware", (x, y - .5, 0), (x, y + .95, 0), [(0, 1.95), (.75, 1.95), (1, 1.7)], 14)
        spun(p, "Hardware", (x, y, 0), (x, 4.0, 0), [(0, 1.5), (.82, 1.5), (1, 1.15)], 16)
        spun(p, "Ivory", (x, 3.05, 0), (x, 3.5, 0), [(0, 1.5), (.15, 1.68), (.85, 1.68), (1, 1.5)], 16)

    # ratchet straps that hold the outer plates on
    for x, z_top, ch_side in ((-11.4, 2.65, -1), (11.4, 2.95, 1)):
        y = surf(x)
        loop = [(x, y + .16, -4.55), (x, y + .16, z_top), (x, y - 1.2, z_top), (x, y - 1.2, -4.55)]
        strap(p, loop, e(ch_side), .8, .18)
        ratchet(p, (x, y + .25, -2.3), Z, n(ch_side), .85)

    # ---- the dark frame behind: two bent beams, posts, and four push struts to the back plate
    for z in (3.8, -3.8):
        p.bent("Hardware", [(-11.4, surf(11.4) - 1.6, z), (0, surf(0) - 1.6, z), (11.4, surf(11.4) - 1.6, z)], [1.5, 1.5, 1.5], 1.1, Z, .2)
    for x in (-10.0, -5.6, 0, 5.6, 10.0):
        p.slab("Hardware", frame((x, surf(x) - 1.75, -5.6), X, Y), box(-.55, -.55, .55, .55, .2), 11.6 if abs(x) < 8 else 10.4, .15)
    p.slab("Hardware", face((0, -3.0, 0), X, Z, (0, -1, 0)), box(-7.6, -5.6, 7.6, 5.6, 1.4), .55, .14)
    for s, ch in ((1, "Accent"), (-1, "Primary")):  # two half plates of the back, seen from behind
        g = face((s * 3.6, -3.32, 0), X, Z, (0, -1, 0))
        donor(p, ch, g, box(-3.2, -4.9, 3.2, 4.9, 1.0), .45, 0)
        for x in (-2.4, 2.4):
            for z in (-4.0, 0, 4.0):
                p.bolt(g, x, z, .38, .3, "Detail")
    for x, z in ((-3.9, 1.8), (3.9, -1.8)):  # each half still has the old hub it was bolted to
        flange(p, (x, -3.74, z), Y, .9, 2.1, .46, 6)
    adapter(p, face((0, -3.4, 0), X, Z, (0, -1, 0)), 2.2, 9.0, .38, .5, .28, (2, 4))
    for sx in (-1, 1):
        for sz, z in ((1, 3.8), (-1, -3.8)):
            a, c = V(sx * 5.6, -3.0, z), V(sx * 5.6, surf(5.6) - 2.0, z)
            if sz > 0:
                p.piston(a, c, .85, .4)
            else:
                spring(p, a, c, .85, 3.5, .27, "Ivory", "Hardware")
            flange(p, a + V(0, .15, 0), Y, .6, 1.45, .4, 4)
        twin_bracket(p, (sx * 7.0, -3.05, 4.9), (sx * 9.2, surf(9.2) - 1.5, 6.0), .6, Z, .26, "Ivory", "Accent" if sx > 0 else "Primary")
        twin_bracket(p, (sx * 7.0, -3.05, -4.9), (sx * 9.6, surf(9.6) - 1.5, -6.2), .6, Z, .26, "Ivory", "Primary" if sx > 0 else "Secondary")
        braid(p, [(sx * 2.0, -3.0, 5.3), (sx * 3.0, -2.2, 6.6), (sx * 3.4, .2, 5.6), (sx * 3.2, .6, 4.2)], .3, "Ivory", "Hardware")

    for ch, count, seed in (("Primary", 30, 3), ("Secondary", 24, 5), ("Accent", 24, 8)):
        chips(p, count, seed, ch, .7)
    return b
