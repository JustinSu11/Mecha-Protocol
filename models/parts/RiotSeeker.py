"""Riot seeker, "Hornet Nest". A police dart pod with a honeycomb of launch cells that hornets have moved into: their paper nest has burst out of a side panel and wraps the back of the body. The mech is at -x, the muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#1c57c4",
    Secondary="#8793a0",
    Accent="#f5bc12",
    Hardware="#14161b",
    Detail="#c3cad1",
    Ivory="#c4a672",
    Foam="#7c6040",
    Red="#d22a1e",
)
# Two hornets move in the game: one crawls on the nest and one hovers.
MESHES = meshes({"Accent.LampA": [("hornet1", None)], "Accent.Slide": [("hornet2", None)]})
GLOW = "#ff8c40"


def amber_light(co, no):
    """Shares of the glow. The eye is dim between its facets and has a bright pupil and a ring."""
    d = (co[0] - 1.2, co[1] - 8.52, co[2] + 1.55)
    far = math.sqrt(sum(v * v for v in d))
    if far < 1.4 and co[1] > 7.4:
        dim, bright = (0.14, 0.34, 0.7), (1, 1, 1)
        if far < 0.98:
            return dim
        a = max(0, (d[0] * 0.55 + d[1] * 0.8 + d[2] * 0.2) / far)
        k = min(1, a**14 + 0.5 * math.exp(-(((a - 0.78) * 9) ** 2)))
        low = (0.28, 0.6, 1)
        return tuple(low[i] + (bright[i] - low[i]) * k for i in range(3))
    return (1, 1, 1)


SHADES = {"Glow": amber_light}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("RiotSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    PX = -0.45
    R = 2.0
    PZ = 0.7
    A6 = R * math.sqrt(3) / 2
    rr = random.Random(5)

    def AXx(x, z=0.0):
        return Matrix.Translation((x, 0, z))

    AX = AXx(PX, PZ)

    def hexy(q, ch, prof, ax=AX):
        tube(q, ch, prof, 6, ax)

    def fr(k, r, y):  # a plane on face k of the pod: u along the gun, v across, grows outwards
        a = TAU * (k + 0.5) / 6
        e = V3((math.cos(a), 0, math.sin(a)))
        t = V3((-math.sin(a), 0, math.cos(a)))
        return face(V3((PX, y, PZ)) + e * r, Y, t, e)

    # ---- the pod: a slim dart tube in two riot blue drums, with a dark waist that shows the dart barrels
    def hexprof(ch, prof):
        hexy(p, ch, prof)

    AP = A6 - 0.22
    hexprof("Hardware", [(1.6, 0.3), (1.6, R - 0.25), (5.6, R - 0.25), (5.6, 0.3)])
    hexprof("Hardware", [(-6.6, 0.3), (-6.6, R - 0.25), (-2.2, R - 0.25), (-2.2, 0.3)])
    for k in range(6):
        for y0, y1 in ((2.0, 5.3), (-6.3, -2.6)):
            L = (y1 - y0) / 2
            ym = (y0 + y1) / 2
            f = fr(k, AP, ym)
            p.slab("Primary", f, box(-L, -0.82, L, 0.82, 0.24), 0.34, 0.1)
            for u in (-L + 0.25, L - 0.25):
                for v in (-0.58, 0.58):
                    p.bolt(f, u, v, 0.34, 0.11)
        f = fr(k, AP + 0.31, 3.65)
        if k in (0, 2, 3, 5):
            for i in range(3):
                u = -0.85 + i * 0.75
                p.slab(
                    "Accent",
                    f @ Matrix.Translation((u, 0, 0)),
                    [(-0.3, -0.56), (0.08, -0.56), (0.46, 0), (0.08, 0.56), (-0.3, 0.56), (0.08, 0)],
                    0.1,
                    0.02,
                )
        else:
            label(p, f, 2.0, 0.9, "Detail", 3, 20 + k)
        f = fr(k, AP + 0.31, -4.45)
        for i in range(4):
            p.slab("Hardware", f @ Matrix.Translation((-0.75 + i * 0.5, 0, 0)), box(-0.11, -0.5, 0.11, 0.5, 0.08), 0.1, 0.03)
    # the waist: a thin core, six dart barrels with collars, and two clamp rings
    hexprof("Hardware", [(-2.3, 0.2), (-2.3, 0.7), (1.7, 0.7), (1.7, 0.2)])
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        o = V3((PX + math.cos(a) * 1.2, 0, PZ + math.sin(a) * 1.2))
        spun(p, "Secondary" if k % 2 else "Detail", o + yv(-2.3), o + yv(1.7), [(0, 0.25), (1, 0.25)], 10)
        for y in (-1.75, 0.95):
            spun(p, "Hardware", o + yv(y), o + yv(y + 0.4), [(0, 0.27), (0.2, 0.36), (0.8, 0.36), (1, 0.27)], 10)
    for y in (-0.55, -0.15):
        hexprof("Accent", [(y, 0.7), (y, 1.02), (y + 0.18, 1.02), (y + 0.18, 0.7)])
    for y in (-2.45, 1.6):
        hexprof("Accent", [(y, R - 0.6), (y, R + 0.08), (y + 0.3, R + 0.08), (y + 0.3, R - 0.6)])
    # edge rails on the corners of both drums
    for k in range(6):
        a = TAU * k / 6
        e = V3((math.cos(a), 0, math.sin(a)))
        o = V3((PX, 0, PZ)) + e * (R - 0.16)
        for y0, y1 in ((2.1, 5.4), (-6.3, -2.6)):
            pipe(p, "Detail", [o + yv(y0), o + yv(y1)], 0.12, 8, 1)
    # ---- the front: a bezel and nineteen launch cells, darts waiting in most of them
    hexprof("Primary", [(5.2, R - 0.3), (5.2, R + 0.04), (5.45, R + 0.16), (6.0, R + 0.16), (6.25, R), (6.25, R - 0.3), (5.4, R - 0.4)])
    hexprof("Accent", [(6.2, R - 0.34), (6.2, R - 0.03), (6.45, R - 0.08), (6.45, R - 0.28)])
    for k in range(6):
        p.bolt(fr(k, A6 + 0.14, 5.75), 0, 0, 0, 0.16)
    hexprof("Hardware", [(5.2, 0.1), (5.2, R - 0.34), (5.45, R - 0.34), (5.45, 0.1)])
    CR = 0.31
    cells = []
    for q in range(-2, 3):
        for r in range(-2, 3):
            if abs(q + r) > 2:
                continue
            cells.append((1.5 * CR * q, math.sqrt(3) * CR * (r + q / 2)))
    b.spots["cells"] = [[PX + x, PZ + z] for x, z in cells]
    for i, (x, z) in enumerate(cells):
        ax = AXx(PX + x, PZ + z)
        hexy(p, "Accent", [(6.3, CR * 0.8), (6.3, CR * 0.99), (6.45, CR * 0.96), (6.45, CR * 0.8)], ax)
        hexy(p, "Hardware", [(5.4, CR * 0.8), (5.4, CR * 0.99), (6.32, CR * 0.99), (6.32, CR * 0.8)], ax)
        hexy(p, "Glow", [(6.0, 0.05), (6.0, CR * 0.8), (6.05, CR * 0.8), (6.05, 0.05)], ax)
        hexy(p, "Glow", [(6.36, CR * 0.62), (6.36, CR * 0.8), (6.42, CR * 0.8), (6.42, CR * 0.62)], ax)
        if i not in (1, 3, 8, 11, 13, 16):
            d = rr.uniform(-0.15, 0.15)
            c = V3((PX + x, 0, PZ + z))
            spun(p, "Secondary", c + yv(5.4), c + yv(6.45 + d), [(0, 0.11), (1, 0.11)], 8)
            spun(p, "Red", c + yv(6.3 + d), c + yv(6.8 + d), [(0, 0.17), (1, 0.16)], 10)
            spun(p, "Detail", c + yv(6.77 + d), c + yv(7.55 + d), [(0, 0.16), (0.25, 0.13), (1, 0.01)], 10)
    # ---- the back: a stepped cap with cooling slats
    hexprof("Primary", [(-7.3, R - 0.8), (-7.3, R - 0.45), (-7.0, R - 0.1), (-6.5, R), (-6.3, R - 0.15), (-6.3, R - 0.5)])
    hexprof("Accent", [(-7.55, R - 1.0), (-7.55, R - 0.75), (-7.25, R - 0.7), (-7.25, R - 1.05)])
    hexprof("Hardware", [(-7.25, 0.1), (-7.25, R - 0.75), (-6.6, R - 0.75), (-6.6, 0.1)])
    for k in range(4):
        p.slab("Secondary", face((PX, -7.25, PZ - 0.55 + k * 0.36), X, Z, (0, -1, 0)), box(-0.8, -0.08, 0.8, 0.08), 0.18, 0.03)
    # ---- four hornet-wing vanes at the back: blue blades with a yellow front edge and steel veins
    for ang, long_ in ((90, 3.25), (270, 4.5), (325, 3.6), (215, 3.5)):
        a = math.radians(ang)
        e = V3((math.cos(a), 0, math.sin(a)))
        n = V3((0, 1, 0)).cross(e)
        k = (long_ - 1.4) / 1.9
        outline = [
            (y, 1.4 + (v - 1.4) * k)
            for y, v in (
                (-7.3, 1.4),
                (-4.9, 1.4),
                (-6.2, 2.1),
                (-7.5, 2.9),
                (-8.8, 3.3),
                (-9.6, 3.2),
                (-9.8, 2.7),
                (-9.2, 2.3),
                (-8.0, 1.8),
            )
        ]
        f = frame(V3((PX, 0, PZ)) - n * 0.11, (0, 1, 0), e)
        p.slab("Primary", f, outline, 0.22, 0.05)

        def at_(y, v, side, e=e, n=n, k=k):
            return V3((PX, y, PZ)) + e * (1.4 + (v - 1.4) * k) + n * side

        pipe(
            p,
            "Accent",
            [at_(y, v, 0) for y, v in ((-4.9, 1.45), (-6.2, 2.1), (-7.5, 2.9), (-8.8, 3.3), (-9.6, 3.2), (-9.8, 2.75))],
            0.14,
            8,
            3,
        )
        for side in (-0.13, 0.13):
            for tip in ((-9.6, 2.9), (-9.0, 2.35), (-8.4, 3.0)):
                pipe(
                    p,
                    "Detail",
                    [at_(-6.0, 1.6, side), at_((tip[0] - 6.0) / 2, (tip[1] + 1.6) / 2 + 0.25, side), at_(tip[0], tip[1], side)],
                    0.045,
                    5,
                    3,
                )
        spun(p, "Hardware", at_(-6.9, 1.5, -0.25), at_(-6.9, 1.5, 0.25), [(0, 0.22), (0.2, 0.34), (0.8, 0.34), (1, 0.22)], 12)
    lug(p, (-3.6, -3.0, 0), (PX - R + 0.45, -3.0, 0), 1.25)
    # ---- the nest, half the pod's size, hung under its back: layer on layer of scalloped paper around a mouth that looks outwards
    NC = V3((0.55, -4.3, 0))
    NR = (2.7, 3.45, 2.95)
    NEW = V3((0.55, -3.9, -1.95))
    KN = 0.52

    def small(v):
        return NEW + (V3(v) - NC) * KN

    def pt(th, ph, k=0.0):
        k += 0.22 * math.sin(3 * ph + 2.3 * th) * math.sin(th) + 0.14 * math.sin(5 * ph - 4 * th) * math.sin(th)
        return NC + V3(((NR[0] + k) * math.cos(th), (NR[1] + k) * math.sin(th) * math.cos(ph), (NR[2] + k) * math.sin(th) * math.sin(ph)))

    def shingle(th0, th1, ph, w, ch, lift, seed, n=8, m=5):
        edge = []
        d = random.Random(seed)
        rings = []
        wob = d.uniform(0, 6)
        for i in range(n + 1):
            u = i / n * 2 - 1
            top, bot = [], []
            end = th0 + (th1 - th0) * (1 - 0.42 * u * u - 0.07 * abs(math.sin(u * 7 + wob)))
            for j in range(m + 1):
                v = j / m
                th = th0 + (end - th0) * v
                a = ph + u * w * (0.55 + 0.45 * min(1, v * 1.6))
                h = 0.02 + lift * v**1.7 * (1 - 0.25 * u * u) + 0.05 * math.sin(u * 9 + v * 6 + wob)
                top.append(tuple(pt(th, a, h)))
                bot.append(tuple(pt(th, a, h - 0.16)))
            rings.append(top + bot[::-1])
            edge.append(V3(top[-1]))
        p.loft(ch, F, rings)
        pipe(p, "Foam" if ch == "Ivory" else "Ivory", edge, 0.12, 5, 1)

    g = b.node("inner", (0, 0, 0), None, 0)
    before = [(bm, len(bm.verts)) for bm in list(p.mesh.values())]
    had = set(p.mesh.keys())
    TH = [(0.34, 0.9), (0.66, 1.25), (1.04, 1.65), (1.45, 2.05), (1.85, 2.45), (2.25, 2.85)]
    for row, (t0, t1) in enumerate(TH):
        n = max(4, int(TAU * math.sin((t0 + t1) / 2) * 3.4 / 3.0))
        for i in range(n):
            ph = TAU * (i + 0.5 * (row % 2)) / n + rr.uniform(-0.08, 0.08)
            shingle(
                t0 + rr.uniform(-0.05, 0.05),
                t1 + rr.uniform(-0.06, 0.06),
                ph,
                TAU / n * 0.66,
                "Ivory" if (row + (i % 3 == 0)) % 2 == 0 else "Foam",
                0.55 + rr.uniform(-0.1, 0.18),
                row * 40 + i,
            )
    for k, (th, r, ch) in enumerate(((0.40, 0.22, "Foam"), (0.33, 0.19, "Ivory"), (0.25, 0.16, "Foam"))):
        pipe(p, ch, [pt(th + 0.025 * math.sin(i * 1.9 + k), TAU * i / 24, 0.05 + 0.1 * k) for i in range(25)], r, 6, 2)
    tip = pt(0, 0, -0.55)
    spun(p, "Hardware", tip + V3((-0.45, 0, 0)), tip + V3((-0.2, 0, 0)), [(0, 1.35), (1, 1.35)], 16)
    combs = []
    for q in range(-1, 2):
        for r in range(-1, 2):
            if abs(q + r) > 1:
                continue
            y, z = 0.66 * q, 0.76 * (r + q / 2)
            spun(p, "Hardware", tip + V3((-0.3, y, z)), tip + V3((0.34, y, z)), [(0, 0.3), (0, 0.4), (1, 0.4), (1, 0.33), (0.3, 0.29)], 6)
            combs.append(((q + 1) * 3 + r + 1, tip + V3((0, y, z))))
    pipe(p, "Hardware", [pt(0.21, TAU * i / 24, -0.1) for i in range(25)], 0.24, 8, 1)
    rows = []
    for i in range(13):
        th = 0.36 + 2.3 * i / 12
        rows.append([tuple(small(pt(th, TAU * j / 32, -0.2))) for j in range(32)])
    g.loft("Glow", F, rows, False)
    # everything the nest added so far is drawn full size: shrink it to its place under the pod
    done = {id(bm): count for bm, count in before}
    for ch, bm in p.mesh.items():
        bm.verts.ensure_lookup_table()
        for v in bm.verts[done.get(id(bm), 0) :]:
            v.co = small(v.co)
    for index, spot in combs:
        h = b.node(f"comb{index}", tuple(small(spot)), None, 0)
        spun(h, "Glow", (-0.02, 0, 0), (0.1, 0, 0), [(0, 0.15), (1, 0.15)], 6)
    b.spots["mouth"] = list(small(pt(0, 0, 0.1)))
    b.spots["nest"] = list(NEW)
    # a paper stalk that hangs the nest from the pod, strips of paper that creep up over the blue drum, and bare comb beside them
    for y, r in ((-4.6, 0.34), (-3.4, 0.26)):
        spun(p, "Foam", (0.2, y, -1.35), (0.0, y, -0.5), [(0, r * 1.7), (0.5, r), (1, r * 1.5)], 10)
    for k, (y, lean) in enumerate(((-5.1, 0.5), (-4.0, -0.4), (-3.0, 0.25))):
        pts = [small(pt(1.55, 0.9, 0)), V3((PX + 2.05, y + lean, PZ - 0.55)), V3((PX + 1.85, y + lean * 1.8, PZ + 0.4 + 0.3 * k))]
        p.bent("Ivory" if k % 2 == 0 else "Foam", pts, [0.8, 0.55, 0.14], 0.14, Y, 0.03)
    for i, (y, z) in enumerate(((-2.95, -0.15), (-2.95, 0.3), (-3.34, 0.08), (-3.34, 0.53), (-3.73, -0.15), (-3.73, 0.3), (-4.12, 0.08))):
        at = V3((PX + R - 0.2, y, PZ + z - 0.35))
        spun(p, "Foam" if i % 3 else "Ivory", at, at + V3((0.3 + 0.08 * (i % 3), 0, 0)), [(0, 0.25), (1, 0.25), (1, 0.17), (0.2, 0.15)], 6)
    # ---- the head: a police sensor out in front of the darts on a jointed stalk, with two feelers
    EX, EY, EZ = 0.95, 8.15, -1.55
    stalk = [(PX + 0.5, 4.3, -0.9), (0.45, 5.5, -2.0), (0.85, 6.8, -1.9), (EX, EY - 0.85, EZ)]
    pipe(p, "Hardware", stalk, 0.34, 10, 5)
    for at, to in ((stalk[1], stalk[2]), (stalk[2], stalk[3])):
        a, c = V3(at), V3(to)
        spun(p, "Secondary", a, a.lerp(c, 0.3), [(0, 0.36), (0.2, 0.5), (0.8, 0.5), (1, 0.36)], 14)
        spun(p, "Accent", a.lerp(c, 0.55), a.lerp(c, 0.72), [(0, 0.36), (0.3, 0.44), (0.7, 0.44), (1, 0.36)], 12)
    spun(p, "Primary", (PX + 0.5, 3.5, -0.75), (PX + 0.5, 4.8, -0.95), [(0, 0.4), (0.2, 0.62), (0.8, 0.62), (1, 0.4)], 14)
    e = b.node("eye", (EX, EY, EZ), (0, 0, -0.6), 0.02)
    spun(e, "Hardware", (0, -0.85, 0), (0, -0.55, 0), [(0, 0.45), (1, 0.6)], 16)
    tube(e, "Primary", [(-0.7, 0.2), (-0.6, 0.72), (-0.25, 1.02), (0.35, 1.1), (0.55, 1.0), (0.55, 0.85), (0.2, 0.8), (-0.4, 0.2)], 28)
    tube(e, "Accent", [(0.4, 1.02), (0.4, 1.16), (0.68, 1.12), (0.68, 0.98)], 28)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        spun(
            e, "Detail", (math.cos(a) * 1.1, 0.1, math.sin(a) * 1.1), (math.cos(a) * 1.2, 0.1, math.sin(a) * 1.2), [(0, 0.14), (1, 0.1)], 8
        )
    spun(e, "Hardware", (0, 0.2, 0), (0, 1.42, 0), [(0, 0.92), (0.45, 0.88), (0.75, 0.62), (1, 0.1)], 24)

    def facet(d, r):
        d = V3(d).normalized()
        c = V3((0, 0.45, 0)) + d * 1.02
        spun(e, "Glow", c - d * 0.06, c + d * 0.06, [(0, r), (1, r * 0.8)], 6)

    # a lit ball under the facets, so that the eye stays lit on the plain model
    e.ball("Glow", (0, 0.45, 0), 0.95, 24)
    facet((0, 1, 0), 0.21)
    for n, th in ((6, 0.42), (12, 0.82), (16, 1.2)):
        for i in range(n):
            a = TAU * (i + 0.5 * (n == 12)) / n
            facet((math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)), 0.21 if n < 16 else 0.18)
    for s in (1, -1):
        pts = [V3((-0.3, 0.2, s * 0.95)), V3((-0.1, 0.75, s * 1.7)), V3((0.1, 1.45, s * 1.95))]
        P_ = pipe(e, "Detail", pts, lambda t: 0.11 - 0.05 * t, 7, 8)
        e.ball("Accent", tuple(P_[-1]), 0.2, 10)
        for k in (3, 6, 9):
            spun(e, "Hardware", P_[k], P_[k] + (P_[k + 1] - P_[k]).normalized() * 0.14, [(0, 0.17), (1, 0.17)], 8)
    b.spots["eye"] = [EX, EY, EZ]

    # ---- three metal hornets: head, thorax, a banded abdomen with a sting, six jointed legs. The wings are made of light in the effect
    def stand(pos, forward, up):
        f = V3(forward).normalized()
        u = V3(up)
        u = (u - f * u.dot(f)).normalized()
        return tuple(pos), tuple(Matrix((f.cross(u), f, u)).transposed().to_euler())

    def on_nest(th, ph, k):
        return V3(
            (
                NC[0] + (2.7 + k) * math.cos(th),
                NC[1] + (3.45 + k) * math.sin(th) * math.cos(ph),
                NC[2] + (2.95 + k) * math.sin(th) * math.sin(ph),
            )
        )

    crawl = small(on_nest(0.95, 1.26, 0.5))
    spots = [
        stand((-0.15, 3.3, 2.75), (0.1, 1, 0), (0, 0, 1)),
        stand(crawl, small(on_nest(0.95, 1.31, 0.5)) - crawl, crawl - small(on_nest(0.95, 1.26, -0.8))),
        stand((2.7, 0.9, -2.2), (-0.1, 1, 0), (-0.1, 0, 1)),
    ]
    for n in range(3):
        h = b.node(f"hornet{n}", spots[n][0], spots[n][1], 0.01)
        # wings, swept back, each on a vein
        for s in (1, -1):
            for k, (sweep, long_) in enumerate(((0.45, 1.15), (0.95, 0.85))):
                root = V3((s * 0.18, 0.2 - k * 0.14, 0.62))
                d = V3((s * math.cos(sweep), -math.sin(sweep), 0.22 - k * 0.1)).normalized()
                n_ = d.cross(V3((0, 0, 1))).normalized()
                h.bent("Ivory", [root + d * long_ * t for t in (0, 0.3, 0.65, 1)], [0.06, 0.26, 0.34, 0.12], 0.025, n_, 0.005)
                pipe(h, "Hardware", [root, root + d * long_ * 0.95], 0.028, 4, 1)
        h.ball("Hardware", (0, 0.52, 0.34), 0.27, 10)
        h.ball("Accent", (0, 0.12, 0.36), 0.32, 12)
        for s in (1, -1):
            spun(h, "Red", (s * 0.15, 0.62, 0.42), (s * 0.25, 0.74, 0.47), [(0, 0.11), (1, 0.06)], 8)
            pipe(h, "Hardware", [(s * 0.08, 0.72, 0.5), (s * 0.2, 1.0, 0.72), (s * 0.42, 1.12, 0.68)], 0.03, 4, 2)
            pipe(h, "Detail", [(s * 0.06, 0.72, 0.24), (s * 0.14, 0.92, 0.16), (s * 0.03, 0.98, 0.1)], 0.045, 5, 2)
            for k, y in enumerate((0.34, 0.12, -0.1)):
                dy = (1 - k) * 0.4
                pipe(h, "Hardware", [(s * 0.18, y, 0.28), (s * 0.55, y + dy * 0.5, 0.46), (s * 0.74, y + dy, 0.0)], 0.045, 5, 1)
        ab = [(-0.12, 0.34, 0.12), (-0.35, 0.31, 0.3), (-0.6, 0.27, 0.38), (-0.88, 0.22, 0.35), (-1.14, 0.17, 0.25), (-1.35, 0.12, 0.1)]
        for k, ((y0, z0, r0), (y1, z1, r1)) in enumerate(zip(ab, ab[1:])):
            spun(h, "Hardware" if k % 2 else "Accent", (0, y0, z0), (0, y1, z1), [(0, r0 * 0.82), (0.18, r0 * 1.05), (1, r1)], 12)
        spun(h, "Detail", (0, -1.33, 0.12), (0, -1.66, 0.05), [(0, 0.07), (1, 0.005)], 6)
    b.shine = dict(
        Primary=(0.35, 0.34),
        Secondary=(0.85, 0.34),
        Accent=(0.3, 0.36),
        Hardware=(0.45, 0.4),
        Detail=(0.85, 0.38),
        Ivory=(0, 0.9),
        Foam=(0, 0.9),
        Red=(0.25, 0.34),
    )
    chips(p, 24, 3, "Primary", 0.7)
    return b
