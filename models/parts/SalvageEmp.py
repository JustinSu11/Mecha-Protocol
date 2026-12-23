"""SalvageEmp: three coils of thick bar from three machines on one core, held by doubled brackets and guard plates."""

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
    b = Remake("SalvageEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    b.shine = dict(MAT)

    def bolt(f, x, y, z, r=0.3, channel="Detail"):  # a plain hex head, cheap enough to last in the game model
        r = max(r, 0.26)  # smaller ones are dropped from the game model
        m = f @ Matrix.Translation((x, y, z))
        rings = [[(math.cos(TAU * i / 6) * r * k, math.sin(TAU * i / 6) * r * k, h * r) for i in range(6)] for k, h in ((1.2, -0.1), (0.85, 1.0))]
        p.loft(channel, m, rings)

    p.bolt = bolt
    kept = b.node("keepnumbers", soft=0)  # the donor numbers have to show in the game too
    D = math.radians
    at = lambda a, r, z: V(math.cos(a) * r, math.sin(a) * r, z)
    tang = lambda a: V(-math.sin(a), math.cos(a), 0)
    up = lambda z0, z1, prof, ch, sides=28: spun(p, ch, (0, 0, z0), (0, 0, z1), prof, sides)

    # the foot: a dark plate, an adapter and a gearbox housing, bolted down
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.2, -5.2, 5.2, 5.2, 1.7), .6, .14)
    p.slab("Ivory", frame((0, 0, -6.45), X, Y), box(-4.7, -4.7, 4.7, 4.7, 1.5), .4, .1)
    for i in range(12):
        a = TAU * i / 12 + D(15)
        p.bolt(frame(at(a, 4.2, -6.08), X, Y), 0, 0, 0, .3, "Detail")
    p.slab("Accent", frame((0, 0, -6.1), X, Y), box(-3.2, -3.2, 3.2, 3.2, 1.1), .85, .2)
    # the thick core, ribbed
    up(-5.4, 6.0, [(0, 1.9), (1, 1.9)], "Hardware", 16)
    for z in (-4.3, -3.4, .0, .8, 3.7, 4.5):
        up(z - .22, z + .22, [(0, 1.8), (.2, 2.35), (.8, 2.35), (1, 1.8)], "Hardware", 16)
    for z in (-1.85, 2.0):
        flange(p, (0, 0, z), Z, 1.8, 2.9, .65, 8)

    # three windings of thick bar, each from another machine
    coils = [("Primary", 6.5, -4.85), ("Secondary", 5.5, -.8), ("Accent", 4.5, 3.0)]
    for i, (ch, R, z0) in enumerate(coils):
        r, turns, pitch = .34, 3.25, .64
        pts = [at(D(250) + TAU * k / 16, R - r, z0 + pitch * k / 16) for k in range(int(turns * 16) + 1)]
        pipe(p, ch, pts, r, 14, 1)
        z1 = z0 + pitch * turns
        for e, d in ((pts[0], pts[0] - pts[1]), (pts[-1], pts[-1] - pts[-2])):  # crimped bare ends
            d = d.normalized()
            spun(p, "Ivory", e - d * .25, e + d * .55, [(0, r * 1.25), (.7, r * 1.25), (1, r * .9)], 8)
        # bare steel ties that bind the turns
        for deg in ((0, 180) if i != 1 else (90, 270)):
            a = D(deg)
            g = face(at(a, R - .12, (z0 + z1) / 2), tang(a), Z, at(a, 1, 0))
            p.slab("Ivory", g, box(-.42, -(z1 - z0) / 2 - .5, .42, (z1 - z0) / 2 + .5, .2), .3, .07)
            for y in (-.75, .75):
                p.bolt(g, 0, y, .27, .28, "Detail")
        # the form it is wound on, and four arms to the core
        tube(p, "Hardware", [(-.9, R - 1.45), (-.9, R - .8), (.9, R - .8), (.9, R - 1.45)], 24,
             Matrix.Translation((0, 0, (z0 + z1) / 2)) @ Matrix.Rotation(D(90), 4, "X"))
        for k in range(4):
            a = D(45 + 90 * k)
            p.bent("Hardware", [at(a, 1.6, (z0 + z1) / 2), at(a, R - 1.0, (z0 + z1) / 2)], [1.0, .8], .6, tang(a))

    # four doubled upright brackets that step in with the coils, a porcelain insulator at each coil
    path = [(6.6, -6.2), (6.85, -5.4), (6.85, -2.6), (5.85, -1.3), (5.85, 1.3), (4.85, 2.5), (4.85, 5.0), (2.9, 6.05)]
    for k in range(4):
        a = D(45 + 90 * k)
        for side, ch in ((.42, "Ivory"), (-.42, "Primary" if k % 2 else "Accent")):
            o = tang(a) * side
            p.bent(ch, [at(a, rr, z) + o for rr, z in path], [.55] * len(path), .34, tang(a))
        for (_, R, z0) in coils:
            z = z0 + .95
            spun(p, "Secondary", at(a, R - .35, z), at(a, R + .1, z), [(0, .62), (.12, .72), (.88, .72), (1, .62)], 14)
            g = face(at(a, R + .45, z), tang(a), Z, at(a, 1, 0))
            p.slab("Hardware", g, box(-.85, -.65, .85, .65, .2), .2, .05)
            p.bolt(g, 0, 0, .17, .3, "Detail")
        p.slab("Hardware", frame(at(a, 6.2, -6.6), at(a, 1, 0), tang(a)), box(-1.0, -.95, .8, .95, .25), .7, .1)

    # guard plates cut from other machines, clamped over the windings, with what is left of their numbers
    guards = [(90, 6.5, -3.9, "Secondary", "24", "Hardware", 3.9), (270, 6.5, -3.9, "Accent", "", "Secondary", 3.6),
              (0, 5.5, .15, "Primary", "7", "Hardware", 3.2), (180, 5.5, .15, "Accent", "63", "Secondary", 3.4),
              (90, 4.5, 3.95, "Primary", "51", "Hardware", 3.0), (270, 4.5, 3.95, "Secondary", "8", "Hardware", 2.8)]
    for n, (deg, R, z, ch, text, ink, w) in enumerate(guards):
        a = D(deg)
        e = at(a, 1, 0)
        g = face(at(a, R - .2, z), tang(a), Z, e)
        donor(p, ch, g, box(-w / 2, -1.2, w / 2, 1.2, .45), .5)
        for s in (1, -1):
            strip = g @ Matrix.Translation((s * (w / 2 - .25), 0, .42))
            p.slab("Ivory", strip, box(-.3, -1.4, .3, 1.4, .15), .2, .05)
            for y in (-.9, .9):
                p.bolt(strip, 0, y, .18, .26, "Detail")
        if text:
            digits(kept, g @ Matrix.Translation((0, 0, .48)), text, 1.65, ink, n % 4)

    # the blunt cap: a flange, then a lid off a fourth hatch
    up(5.3, 6.1, [(0, 2.0), (.3, 2.9), (1, 2.9)], "Ivory")
    p.slab("Primary", frame((0, 0, 5.95), X, Y), box(-3.1, -3.1, 3.1, 3.1, 1.3), .7, .2)
    p.slab("Ivory", frame((0, 0, 6.55), X, Y), box(-1.5, -1.5, 1.5, 1.5, .6), .45, .1)
    for x in (-2.2, 2.2):
        for y in (-2.2, 2.2):
            p.bolt(frame((0, 0, 6.6), X, Y), x, y, 0, .3, "Detail")

    # cables from the foot to each coil, at the back and the sides
    for deg, R, z0, lift in ((250, 6.5, -4.85, 0), (205, 5.5, -.8, 0), (325, 4.5, 3.0, 0)):
        a = D(deg)
        braid(p, [at(a, 3.0, -5.3), at(a, R - 1.6 if R > 5.6 else 4.6, -5.0 if R > 5.6 else z0 - 2.4), at(a, R - .5, z0 - .15)], .27, "Ivory", "Hardware")
    # one ratchet strap round the housing
    loop = [(x, y, -5.62) for x, y in ((-3.35, -2.2), (-3.35, 2.2), (-2.2, 3.35), (2.2, 3.35), (3.35, 2.2), (3.35, -2.2), (2.2, -3.35), (-2.2, -3.35))]
    strap(p, loop, Z, .6, .16)

    for ch, n, seed in (("Primary", 14, 3), ("Secondary", 10, 5), ("Accent", 10, 8)):
        chips(p, n, seed, ch, .5)
    return b
