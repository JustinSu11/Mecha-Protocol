"""SalvageBlink: a jump gate ring bolted together from six ring segments of three donor machines, spliced with steel."""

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

CZ = 1.0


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
    b = Remake("SalvageBlink", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    b.shine = dict(MAT)

    def bolt(f, x, y, z, r=0.3, channel="Detail"):  # a plain hex head, cheap enough to last in the game model
        r = max(r, 0.26)  # smaller ones are dropped from the game model
        m = f @ Matrix.Translation((x, y, z))
        rings = [[(math.cos(TAU * i / 6) * r * k, math.sin(TAU * i / 6) * r * k, h * r) for i in range(6)] for k, h in ((1.2, -0.1), (0.85, 1.0))]
        p.loft(channel, m, rings)

    p.bolt = bolt
    kept = b.node("keepnumbers", soft=0)  # the donor numbers have to show in the game too
    ring_at = frame((0, 0, CZ), X, Z)  # local x, y lie in the ring, local z points back
    out = lambda a: V(math.cos(a), 0, math.sin(a))
    along_ = lambda a: V(-math.sin(a), 0, math.cos(a))
    at = lambda a, r, y=0.0: V(math.cos(a) * r, y, CZ + math.sin(a) * r)
    D = math.radians

    # dark core ring that shows in the joints
    tube(p, "Hardware", [(-1.35, 3.45), (-1.35, 5.45), (1.35, 5.45), (1.35, 3.45)], 36, Matrix.Translation((0, 0, CZ)))

    # six segments, never two neighbors of one donor
    donors = ["Secondary", "Primary", "Accent", "Secondary", "Accent", "Primary"]  # from 30 degrees on, every 60
    for i, ch in enumerate(donors):
        m = D(30 + 60 * i)
        # thick body of the casting
        arc(p, ch, ring_at, 3.55, 5.7, m - D(26), m + D(26), -1.65, 1.65, .28, 8, .9)
        # inner liner and outer band, a different make on each
        arc(p, "Hardware", ring_at, 3.25, 3.62, m - D(23), m + D(23), -1.15, 1.15, .1, 6)
        if i % 2:
            for y in (-.85, .85):  # two pressed ribs
                arc(p, ch, ring_at, 5.6, 5.98, m - D(20), m + D(20), y - .38, y + .38, .12, 6, .7)
        else:
            arc(p, ch, ring_at, 5.6, 5.9, m - D(18), m + D(18), -1.25, 1.25, .14, 6, .8)
            for k in (-11, 11):
                for y in (-.75, .75):
                    g = face(at(m + D(k), 5.88, y), along_(m + D(k)), Y, out(m + D(k)))
                    p.bolt(g, 0, 0, -.06, .16, "Detail")
        # face plates, front and back
        for s in (1, -1):
            z0, z1 = sorted((-s * 1.6, -s * 2.0))
            arc(p, ch, ring_at, 3.95, 5.35, m - D(19), m + D(19), z0, z1, .13, 6, .92)
            g = face(at(m, 4.65, s * 1.98), (-s, 0, 0), Z, (0, s, 0))
            gx = lambda a, r: ((at(a, r) - at(m, 4.65)).x * -s, (at(a, r) - at(m, 4.65)).z)
            for k in (-16.5, 16.5):
                x, z = gx(m + D(k), 4.9)
                p.bolt(g, x, z, -.03, .2, "Detail")
                x, z = gx(m + D(k), 4.25)
                if i in (0, 2, 4) or s < 0:  # old empty holes of the donor
                    spun(p, "Hardware", g @ V(x, z, -.02), g @ V(x, z, .07), [(0, .17), (1, .14)], 8)

    # half scraped numbers of the old owners
    for a, y, text, ch, seed in ((90, 2.0, "47", "Hardware", 12), (30, 2.0, "08", "Hardware", 9), (150, 2.0, "16", "Secondary", 4), (90, -2.0, "3", "Hardware", 2)):
        s = 1 if y > 0 else -1
        digits(kept, face(at(D(a), 4.65, y), (-s, 0, 0), Z, (0, s, 0)), text, 1.6, ch, seed % 5)

    # bare steel splices over the four open joints, front and back, and over the rim
    for a in (60, 120, 240, 300):
        a = D(a)
        for s in (1, -1):
            g = face(at(a, 4.65, s * 1.9), out(a), along_(a), (0, s, 0))
            adapter(p, g, 2.3, 1.55, .32, .34, .19, (2, 2))
        p.slab("Ivory", face(at(a, 5.68, 0), Y, along_(a), out(a)), box(-1.7, -.6, 1.7, .6, .3), .28, .08)
        for y in (-1.2, 1.2):
            p.bolt(face(at(a, 5.9, y), Y, along_(a), out(a)), 0, 0, 0, .2, "Detail")

    # ratchet straps round the two upper side segments
    for a in (D(43), D(137)):
        e = out(a)
        loop = [at(a, 3.05, -1.3), at(a, 3.05, 1.3), at(a, 3.7, 2.2), at(a, 5.5, 2.2), at(a, 6.02, 1.5), at(a, 6.02, -1.5), at(a, 5.5, -2.2), at(a, 3.7, -2.2)]
        strap(p, loop, along_(a), .7, .16)
    ratchet(p, at(D(43), 4.55, 2.27), out(D(43)), Y, .62)
    ratchet(p, at(D(137), 4.55, -2.27), out(D(137)), (0, -1, 0), .62)

    # two big clamps left and right: jaws front and back, a bridge outside, a draw bolt
    for s in (1, -1):
        e = V(s, 0, 0)
        for y in (1, -1):
            g = face((s * 5.0, y * 2.02, CZ), (-y, 0, 0), Z, (0, y, 0))
            p.slab("Hardware", g, box(-1.6, -1.35, 1.6, 1.35, .45), .55, .14)
            adapter(p, g @ Matrix.Translation((0, 0, .5)), 2.5, 1.9, .28, .35, .22, (2, 2))
        g = face((s * 5.75, 0, CZ), Y, Z, e)
        p.slab("Hardware", g, box(-2.45, -1.55, 2.45, 1.55, .4), .85, .18)
        p.slab("Primary" if s < 0 else "Accent", g @ Matrix.Translation((0, 0, .75)), box(-1.8, -1.15, 1.8, 1.15, .35), .42, .12)
        for y in (-1.35, 1.35):
            for z in (-.7, .7):
                p.bolt(g, y, z, 1.1, .2, "Detail")
        for z in (-1.7, 1.7):  # ears with a through bolt
            spun(p, "Ivory", (s * 5.9, -2.3, CZ + z), (s * 5.9, 2.3, CZ + z), [(0, .26), (1, .26)], 10)
            for y in (-1, 1):
                spun(p, "Detail", (s * 5.9, y * 2.25, CZ + z), (s * 5.9, y * 2.75, CZ + z), [(0, .45), (.7, .42), (1, .28)], 6)
        # doubled brackets down to the foot, one front one back
        for y, c2 in ((1.55, "Accent"), (-1.55, "Primary")):
            twin_bracket(p, (s * 6.2, y, -.45), (s * 4.9, y * 1.25, -5.85), .6, X, .3, "Ivory", c2)

    # four short dark prongs into the hole
    for a in (0, 90, 180, 270):
        a = D(a)
        spun(kept, "Ivory", at(a, 3.5), at(a, 2.95), [(0, .95), (.7, .95), (1, .7)], 10)
        spun(kept, "Hardware", at(a, 3.0), at(a, 2.5), [(0, .6), (.45, .56), (1, .34)], 8)

    # ---- the foot: a mounting plate, a saddle from a truck frame, an adapter on each side
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.6, -3.4, 5.6, 3.4, 1.1), .6, .14)
    p.slab("Ivory", frame((0, 0, -6.45), X, Y), box(-5.2, -3.0, 5.2, 3.0, .9), .4, .1)
    for x in (-4.0, -1.4, 1.4, 4.0):
        for y in (-2.5, 2.5):
            p.bolt(frame((0, 0, -6.05), X, Y), x, y, -.02, .27, "Detail")
    for s, ch in ((1, "Secondary"), (-1, "Accent")):  # saddle cheeks, a different donor front and back
        g = face((0, s * 1.75, 0), (-s, 0, 0), Z, (0, s, 0))
        p.slab(ch, g, [(-3.9, -6.2), (3.9, -6.2), (3.9, -5.0), (2.7, -3.7), (1.4, -4.3), (-1.4, -4.3), (-2.7, -3.7), (-3.9, -5.0)], .6, .14)
        for x in (-3.0, -1.0, 1.0, 3.0):
            p.bolt(g, x, -5.45, .55, .24, "Detail")
        adapter(p, g @ Matrix.Translation((0, -4.9, .55)), 1.5, 1.2, .22, .25, .15, (2, 2))
    p.slab("Hardware", frame((0, 0, -6.1), X, Y), box(-2.6, -1.75, 2.6, 1.75, .3), 1.35, .2)
    # cables from the foot up the back of the ring
    for s in (1, -1):
        braid(p, [(s * 2.2, -2.6, -6.1), (s * 3.3, -3.2, -4.6), (s * 3.9, -2.9, -2.6), (s * 3.55, -1.7, -1.2)], .26, "Ivory", "Hardware")

    for ch, n, seed in (("Primary", 18, 3), ("Secondary", 14, 5), ("Accent", 14, 8)):
        chips(p, n, seed, ch, .6)
    return b
