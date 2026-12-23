"""SalvageShield: a dish of six petals from three machines, spliced and strapped together, around a thick emitter post."""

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


# (radius, height) along the inside of a petal, from the hub to the rim
DISH = [(1.9, -1.0), (3.9, -0.45), (5.45, 0.7), (6.17, 1.95), (6.42, 3.4)]
THICK = 0.55


def build():
    b = Remake("SalvageShield", (14, 14, 14), PAINTS, MESHES)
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

    def normals():
        out = []
        for i in range(len(DISH)):
            (r0, z0), (r1, z1) = DISH[max(i - 1, 0)], DISH[min(i + 1, len(DISH) - 1)]
            d = math.hypot(r1 - r0, z1 - z0)
            out.append(((z1 - z0) / d, -(r1 - r0) / d))  # away from the inside of the dish
        return out

    N = normals()

    def sheet(ch, a0, a1, lo, hi, steps=6, first=0):
        """A piece of the dish between two angles, `lo` to `hi` studs out from its inside face."""
        rings = []
        for k in range(steps + 1):
            a = a0 + (a1 - a0) * k / steps
            line = [(r + nr * lo, z + nz * lo) for (r, z), (nr, nz) in zip(DISH, N)][first:]
            back = [(r + nr * hi, z + nz * hi) for (r, z), (nr, nz) in zip(DISH, N)][first:]
            rings.append([tuple(at(a, r, z)) for r, z in line + back[::-1]])
        p.loft(ch, FLAT, rings)

    def back(a, i, t, lift=0.0):
        """A frame on the outer face, between point i and i + 1 of the profile."""
        (r0, z0), (r1, z1) = DISH[i], DISH[i + 1]
        d = math.hypot(r1 - r0, z1 - z0)
        nr, nz = (z1 - z0) / d, -(r1 - r0) / d
        r, z = r0 + (r1 - r0) * t + nr * (THICK + lift), z0 + (z1 - z0) * t + nz * (THICK + lift)
        up = V(math.cos(a) * (r1 - r0), math.sin(a) * (r1 - r0), z1 - z0).normalized()
        return face(at(a, r, z), tang(a), up, V(math.cos(a) * nr, math.sin(a) * nr, nz))

    # ---- six petals, never two neighbors from one machine
    inks = {"Primary": "Hardware", "Secondary": "Hardware", "Accent": "Secondary"}
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Primary", "Secondary", "Accent")):
        m = D(90 + 60 * i)
        sheet(ch, m - D(25), m + D(25), 0, THICK)
        sheet("Hardware", m - D(21.5), m + D(21.5), -.16, .05)  # the dark liner
        # a bare rim flange with new bolts
        arc(p, "Ivory", FLAT, 6.15, 6.92, m - D(23.5), m + D(23.5), 3.1, 3.8, .14, 6, .85)
        for k in (-16, 0, 16):
            p.bolt(frame(at(m + D(k), 6.55, 3.7), X, Y), 0, 0, 0, .28, "Detail")
        if i % 2 == 0:  # numbers of the old owners
            text = ("47", "16", "8")[i // 2]
            digits(kept, back(m, 2, .12, .2), text, 1.9, inks[ch], i)
        else:  # pressed ribs from the old body
            for k in (-13, 13):
                p.bent(ch, [back(m + D(k), j, t, .06) @ V(0, 0, 0) for j, t in ((0, .5), (1, .2), (1, .9), (2, .5))], [.75] * 4, .34, tang(m), .12)
            g = back(m, 1, .55)
            p.slab("Ivory", g, box(-.85, -.7, .85, .7, .25), .22, .06)
            for x in (-.45, .45):
                p.bolt(g, x, 0, .2, .27, "Detail")

    # ---- bare steel splices over the six joints, and a dark rib along every joint inside
    for k in range(6):
        a = D(60 + 60 * k)
        for seg, t in ((0, .85), (2, .35)):
            g = back(a, seg, t)
            p.slab("Ivory", g, box(-.9, -.6, .9, .6, .25), .25, .07)
            for x in (-.5, .5):
                p.bolt(g, x, 0, .22, .27, "Detail")
        for a2, w in ((a, .7), (a + D(30), .42)):
            pts = [at(a2, r - nr * .28, z - nz * .28) for (r, z), (nr, nz) in zip(DISH, N)]
            p.bent("Hardware", pts, [w] * len(pts), .42, tang(a2))
        p.bolt(face(at(a, 5.3, .95), tang(a), Z, at(a, -1, .9)), 0, 0, 0, .28, "Ivory")
    ring_z = Matrix.Rotation(D(90), 4, "X")
    for r, z in ((3.15, -.38), (4.8, .56)):
        tube(p, "Ivory", [(-.18, r - .2), (-.18, r + .2), (.18, r + .2), (.18, r - .2)], 30, Matrix.Translation((0, 0, z)) @ ring_z)

    # ---- one long ratchet strap round all six
    pts = [at(TAU * i / 36, 6.82, 2.1) for i in range(36)]
    strap(p, pts, Z, .75, .15)
    ratchet(p, at(D(60), 6.72, 2.1), tang(D(60)), at(D(60), 1, 0), .6)

    # ---- the emitter post: ribbed, flanged, with a blunt cap
    spun(p, "Hardware", (0, 0, -1.6), (0, 0, 6.2), [(0, 1.35), (1, 1.35)], 16)
    for z in (0.0, .85, 3.5, 4.35):
        spun(p, "Hardware", (0, 0, z - .24), (0, 0, z + .24), [(0, 1.3), (.2, 1.85), (.8, 1.85), (1, 1.3)], 16)
    flange(p, (0, 0, 1.9), Z, 1.3, 2.35, .6, 8)
    spun(p, "Primary", (0, 0, 4.8), (0, 0, 5.9), [(0, 1.5), (.15, 1.8), (.85, 1.8), (1, 1.5)], 20)
    spun(p, "Ivory", (0, 0, 5.85), (0, 0, 7.0), [(0, 2.0), (.45, 2.0), (.8, 1.7), (1, 1.1)], 20)
    for k in range(4):  # guide rods from the flange up to the cap
        a = D(45 + 90 * k)
        spun(p, "Ivory", at(a, 1.75, 2.0), at(a, 1.75, 5.9), [(0, .24), (1, .24)], 8)

    # ---- the foot and the thick neck
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-4.3, -4.3, 4.3, 4.3, 1.3), .6, .14)
    p.slab("Ivory", frame((0, 0, -6.45), X, Y), box(-3.8, -3.8, 3.8, 3.8, 1.2), .4, .1)
    for x in (-3.0, 0, 3.0):
        for y in (-3.0, 0, 3.0):
            if x or y:
                p.bolt(frame((x, y, -6.05), X, Y), 0, 0, 0, .32, "Detail")
    spun(p, "Hardware", (0, 0, -6.2), (0, 0, -1.3), [(0, 2.4), (.2, 2.4), (.25, 1.9), (.8, 1.9), (.85, 2.55), (1, 2.55)], 16)
    for k, ch in enumerate(("Accent", "Secondary", "Primary", "Secondary")):  # a collar of four cut plates
        a = D(90 * k)
        g = face(at(a, 1.95, -3.7), tang(a), Z, at(a, 1, 0))
        p.slab(ch, g, box(-1.25, -1.55, 1.25, 1.45, .35), .45, .13)
        for x in (-.7, .7):
            p.bolt(g, x, -.7, .4, .27, "Detail")
    flange(p, (0, 0, -1.6), Z, 1.8, 3.1, .6, 10)

    # ---- struts from the neck to the petals: pistons and doubled brackets by turns
    for k in range(6):
        a = D(90 + 60 * k)
        foot, head = at(a, 3.3, -5.9), back(a, 1, .05, .15) @ V(0, 0, 0)
        if k % 2:
            p.piston(foot, head, .55, .42)
            for e_ in (foot, head):
                spun(p, "Ivory", e_ - tang(a) * .7, e_ + tang(a) * .7, [(0, .45), (1, .45)], 10)
        else:
            twin_bracket(p, foot, head, .6, tang(a), .27, "Ivory", "Primary" if k == 2 else "Accent")
    for s in (1, -1):  # cables up the neck
        braid(p, [(s * 2.6, -2.6, -6.0), (s * 3.3, -3.0, -4.6), (s * 2.6, -2.6, -2.4), (s * 1.7, -1.7, -1.7)], .27, "Ivory", "Hardware")

    for ch, n, seed in (("Primary", 14, 3), ("Secondary", 12, 5), ("Accent", 12, 8)):
        chips(p, n, seed, ch, .55)
    return b
