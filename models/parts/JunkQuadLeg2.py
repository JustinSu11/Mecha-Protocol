"""Radiator Leg: a four-legged mech's leg whose shin is seven cast radiator ribs on two rusty pipes over an open frame thigh.

The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270). The finish follows improvised vehicle armour
(https://en.wikipedia.org/wiki/Improvised_vehicle_armour): torn sheets, crooked patches, weld beads, wire and straps.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from parts.JunkQuadLeg import *  # noqa: F403
from parts.JunkQuadLeg import MESHES, PLAIN, point_

GRADE = "Junk"

ALONG = (ANKLE - KNEE).normalized()
FRONT = V((-ALONG.z, 0, ALONG.x))


def S(t, h=0.0, y=0.0):
    """A point of the shin: t studs below the knee, h in front of the bone."""
    return KNEE + ALONG * t + FRONT * h + SIDE * y


def side_prism(q, ch, corners, y, half, c=0.18):
    prism(q, ch, [(p.x, p.z) for p in corners], y - half, y + half, c)


# ---------------------------------------------------------------- thigh: two open frames


def thigh(b):
    p, k = b.node("thigh", soft=0), b.node("keepthigh", soft=0)
    hip(k, "Primary")
    top_a, top_c, low_a, low_c = (1.4, 3.3), (15.4, 2.5), (1.4, -1.5), (15.4, -1.4)

    def at(a, c, u, y):
        return T(a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u, y)

    for s, ch in ((1, "Primary"), (-1, "Accent")):
        y = s * 2.9
        for a, c in ((top_a, top_c), (low_a, low_c)):
            side_prism(p, ch, [T(a[0] - 0.4, a[1] - 0.75), T(c[0] + 0.3, c[1] - 0.75), T(c[0] + 0.3, c[1] + 0.75), T(a[0] - 0.4, a[1] + 0.75)], y, 0.6, 0.2)
        for u in (0.03, 0.5, 0.97):
            bar(k, "Detail", at(top_a, top_c, u, y), at(low_a, low_c, u, y), 0.65)
        for u, v in ((0.06, 0.48), (0.94, 0.52)):
            bar(k, "Hardware", at(top_a, top_c, u, y), at(low_a, low_c, v, y), 0.45)
        # Welded sleeves where the beams were spliced.
        for a, c, u in ((top_a, top_c, 0.28), (top_a, top_c, 0.73), (low_a, low_c, 0.27), (low_a, low_c, 0.74)):
            clamp(p, at(a, c, u, y), WAY, 1.05, "Detail", 0.9)
        # Gussets at the corners, bolted.
        for i, (a, c, u) in enumerate(((top_a, top_c, 0.5), (low_a, low_c, 0.5), (top_a, top_c, 0.96), (low_a, low_c, 0.04))):
            m = at(a, c, u, 0)
            side_prism(
                p,
                ("Secondary", "Accent" if s > 0 else "Primary")[i % 2],
                [m + WAY * -1.4 + RISE * -0.9, m + WAY * 1.2 + RISE * -1.1, m + WAY * 1.5 + RISE * 0.9, m + WAY * -0.9 + RISE * 1.2],
                s * 3.65,
                0.2,
                0.12,
            )
            for dx in (-0.6, 0.6):
                bolt(p, m + WAY * dx + SIDE * (s * 3.85), (0, s, 0), 0.4)
    # A torn sheet welded over one bay of each frame.
    for s, ch, u0, u1, seed in ((1, "Secondary", 0.08, 0.46, 21), (-1, "Primary", 0.54, 0.92, 22)):
        y = s * 3.45
        sheet_ = quad(at(low_a, low_c, u0, y), at(low_a, low_c, u1, y), at(top_a, top_c, u1, y), at(top_a, top_c, u0, y))
        torn(p, ch, sheet_, 6, 5, 0.34, holes=[(0.62, 0.42, 0.17)], jag=0.45, seed=seed)
        rust(p, sheet_, 0.25, 0.7, 0.16, 0.18, seed + 2, lift=0.24)
        for u, v in ((0.15, 0.15), (0.82, 0.85), (0.15, 0.82)):
            bolt(p, sheet_(u, v) + SIDE * (s * 0.17), (0, s, 0), 0.42)
        weld(p, sheet_(0.05, 0.98) + SIDE * (s * 0.2), sheet_(0.95, 0.98) + SIDE * (s * 0.2), 4, 0.26)
    # The pins through both frames, each with a sleeve in the middle.
    for t, h in ((2.2, 3.3), (8.4, 2.9), (14.7, 2.4), (2.6, -1.4), (14.4, -1.4)):
        a, c = T(t, h, -3.9), T(t, h, 3.9)
        bar(k, "Detail", a, c, 0.55)
        clamp(k, T(t, h, 0), SIDE, 0.95, "Accent" if t == 8.4 else "Secondary", 2.0)
        for s in (-1, 1):
            clamp(p, T(t, h, s * 3.9), SIDE * s, 0.9, "Detail", 0.6)
    wrap(p, T(8.4, 2.9, 1.3), T(8.4, 2.9, 2.6), 0.85, 3.0)
    # The bone inside, with hoses along it.
    side_prism(p, "Hardware", [T(1, -0.9), T(17, -0.9), T(17, 1.0), T(1, 1.0)], 0, 1.0)
    for t in (5.4, 11.6):
        side_prism(p, "Detail", [T(t, -1.2), T(t + 1.0, -1.2), T(t + 1.0, 1.35), T(t, 1.35)], 0, 1.3)
    hose(k, [T(1.5, 1.0, -1.0), T(6, 2.0, -1.6), T(11, 1.6, 1.6), T(15.8, 1.4, 1.2)], 0.45)
    # Two rams underneath.
    a, c = P(-16.9, -2.9), P(-3.4, 5.2)
    side_prism(p, "Hardware", [P(-18.0, -0.8), P(-15.8, -0.8), P(-16.0, -3.6), P(-17.8, -3.4)], 0, 1.6)
    for s in (-1, 1):
        ram(k, a + SIDE * (s * 1.2), c + SIDE * (s * 1.2), 0.65, "Secondary" if s < 0 else "Accent")
    m = a.lerp(c, 0.5)
    bar(k, "Hardware", m - SIDE * 1.4, m + SIDE * 1.4, 0.4)


# ---------------------------------------------------------------- shin: the radiator


# The cross section of a rib, (along the leg, out to the front), round from the middle of its back.
RIB = [(-0.2, -2.75), (-1.3, -2.0), (-1.3, 1.8), (-0.65, 2.75), (0.65, 2.75), (1.3, 1.8), (1.3, -2.0), (0.2, -2.75)]


class Rib:
    """One cast rib across the leg, now a torn, dented shell. `bend` = (y, studs): it is bent down the leg from y on."""

    def __init__(self, i, y0=-5.3, y1=5.3, tilt=0.0, bend=(0.0, 0.0), torn_end=None):
        self.t, self.h = -5.8 + i * 4.15, 3.85 - i * 0.14
        self.y0, self.y1, self.tilt, self.bend, self.torn_end = y0, y1, tilt, bend, torn_end
        self.seed = 300 + i

    def at(self, y, x, h):
        """y across the leg, x along it and h to the front, both from the middle of the rib."""
        by, k = self.bend
        kink = k * max(0.0, (y - by) / (self.y1 - by)) if k else 0.0
        return S(self.t + x + self.tilt * y / 5.5 + kink, self.h + h, y)

    def shell(self, q, ch, holes=(), split=None, ch2=None):
        """holes are (y, first side, last side) of the cross section; past `split` the sheet is of another color."""
        if split is not None:
            self.sheet_(q, ch, self.y0, split + 0.2, [h for h in holes if h[0] < split], 0)
            self.sheet_(q, ch2, split - 0.2, self.y1, [h for h in holes if h[0] > split], 1)
        else:
            self.sheet_(q, ch, self.y0, self.y1, holes, 2)

    def sheet_(self, q, ch, y0, y1, holes, which):
        d = random.Random(self.seed * 3 + which)
        ys = [y0, y1]
        for y, _, _ in holes:
            ys += [y - 1.2, y + 1.2]
        if not holes:
            ys.append((y0 + y1) / 2 + d.uniform(-0.8, 0.8))
        ys = sorted(ys)
        n, m = len(RIB) - 1, len(ys) - 1
        grid = []
        for i, (x, h) in enumerate(RIB):
            row = []
            for j, y in enumerate(ys):
                dent = 1.0 if i in (0, n) else d.uniform(0.84, 1.1)
                jy = 0.0
                end = -1 if y == self.y0 else 1 if y == self.y1 else 0
                if end:  # zigzag: every other point sticks out further
                    jy = -end * (d.uniform(0.0, 0.25) if i % 2 else d.uniform(0.6, 1.1))
                    if self.torn_end == end:
                        jy = -end * (d.uniform(0.0, 0.3) if i % 2 else d.uniform(1.8, 2.8))
                grow = 1.035 if which == 1 else 1.0
                row.append((y + jy, x * dent * grow, h * dent * grow))
            grid.append(row)
        drop = set()
        for y, i0, i1 in holes:
            j = ys.index(y - 1.2)
            drop |= {(i, j) for i in range(i0, i1)}
            for a, c in ((i, j + e) for i in range(i0, i1 + 1) for e in (0, 1)):  # a ragged rim
                gy, x, h = grid[a][c]
                grid[a][c] = (gy + d.uniform(-0.4, 0.4), x, h)

        def surface(u, v):
            u, v = min(max(u, 0.0), 1.0) * n, min(max(v, 0.0), 1.0) * m
            i, j = min(int(u), n - 1), min(int(v), m - 1)
            fu, fv = u - i, v - j
            a, b_, c, e = (V(grid[i][j]), V(grid[i + 1][j]), V(grid[i + 1][j + 1]), V(grid[i][j + 1]))
            y, x, h = a.lerp(b_, fu).lerp(e.lerp(c, fu), fv)
            return self.at(y, x, h)

        torn(q, ch, surface, n, m, 0.36, jag=0.0, seed=self.seed, drop=drop)

    def header(self, q, ch, s, cover=None):
        """The end plate, deep inside the torn shell, and on some ribs a crooked cover with one bolt left."""
        y = (self.y1 - 0.85) if s > 0 else (self.y0 + 0.85)
        rings = [[tuple(self.at(y + dy, x * 0.9, h * 0.9)) for x, h in RIB] for dy in (-0.2, 0.2)]
        q.loft(ch, FLAT, rings)
        if cover:
            out = SIDE * s
            c = [self.at(y + s * 0.5, x, h) for x, h in ((-1.0, -1.9), (0.9, -0.8), (0.7, 1.9), (-1.1, 1.2))]
            if s > 0:
                c = [c[1], c[0], c[3], c[2]]
            torn(q, cover, quad(*c), 2, 2, 0.3, jag=0.35, seed=self.seed + 7)
            bolt(q, self.at(y + s * 0.65, -0.3, 0.9), out, 0.5)
        else:
            bolt(q, self.at(y + s * 0.2, 0.3, 0.9), (0, s, 0), 0.55)

    def wrap_strap(self, q, ch, y, lean=0.6):
        """A strap all the way round the rib, its loose end sticking out."""
        pts = [self.at(y + lean * i / 9 - lean / 2, x * 1.17, h * 1.09) for i, (x, h) in enumerate(RIB)]
        q.bent(ch, pts + [self.at(y + lean, -0.7, -3.5)], [1.0] * (len(pts) + 1), 0.34, SIDE)
        for i in (2, 6):
            bolt(q, pts[i] + ALONG * (0.2 if i == 6 else -0.2), ALONG * (1 if i == 6 else -1), 0.4)

    def patch(self, q, ch, y, face_, w, seed, h=2.4, at=0.0):
        """face_: "front", "under" (towards the foot), "top" (towards the knee) or "back"."""
        if face_ == "front":
            patch(q, ch, self.at(y, at, 2.9), SIDE, -ALONG, w, h, seed, 2, False)
        elif face_ == "under":
            patch(q, ch, self.at(y, 1.47, at), SIDE, -FRONT, w, h, seed, 2, False)
        elif face_ == "top":
            patch(q, ch, self.at(y, -1.47, at), SIDE, FRONT, w, h, seed, 2, False)
        else:
            patch(q, ch, self.at(y, at, -2.9), SIDE, ALONG, w, h, seed, 2, False)

    def edge_patch(self, q, ch, y, w, seed, way_=1):
        """A torn sheet folded from the front over one edge of the rib."""
        pts = [(-0.9 * way_, 3.05), (0.7 * way_, 3.05), (1.6 * way_, 1.9), (1.6 * way_, -0.2)]
        ys = y - w / 2

        def surface(u, v):
            k = min(max(u, 0.0), 1.0) * 3
            i = min(int(k), 2)
            a, b_ = V((*pts[i], 0)), V((*pts[i + 1], 0))
            x, h, _ = a.lerp(b_, k - i)
            return self.at(ys + w * min(max(v, 0.0), 1.0) * 1.0, x, h)

        def turned(u, v):
            return surface(u, v) if way_ > 0 else surface(u, 1 - v)

        torn(q, ch, turned, 3, 3, 0.34, jag=0.5, seed=seed)
        out = ALONG * way_
        for v in (0.22, 0.78):
            bolt(q, turned(0.85, v) + out * 0.15, out, 0.42)
        bolt(q, turned(0.17, 0.5) + FRONT * 0.15, FRONT, 0.42)

    def bead_(self, q, y, lean=0.9):
        """A fat weld over the front and down both sides."""
        pts = [self.at(y + lean * (i - 4.5) / 9, x * 1.1, h * 1.04) for i, (x, h) in enumerate(RIB) if 0 < i < 9]
        pipe(q, "Detail", pts, lambda t: 0.33 * (1.0 + 0.35 * (round(t * 14) % 2)), 3, 2)


RIBS = (
    Rib(0, tilt=0.6),
    Rib(1, y1=4.9, tilt=-0.5, torn_end=1),
    Rib(2, tilt=0.2, bend=(-1.0, 1.7)),
    Rib(3, y0=-1.0, tilt=1.0, torn_end=-1),
    Rib(4, tilt=-0.9),
    Rib(5, tilt=0.8, bend=(0.0, -1.8)),
    Rib(6, tilt=-0.4),
)


def radiator(p, k):
    colors = ("Secondary", "Secondary", "Primary", "Secondary", "Secondary", "Accent", "Secondary")
    splits = {0: (1.4, "Primary"), 4: (-0.6, "Accent"), 6: (0.8, "Primary")}
    for i, (r, ch) in enumerate(zip(RIBS, colors)):
        # A hole of two studs in two of them, over a pipe.
        holes = {4: ((-1.95, 2, 5),), 6: ((-1.95, 2, 5),)}.get(i, ())
        r.shell(k, ch, holes, *splits.get(i, ()))
        for y, _, _ in holes:  # soot inside, so the hole reads black round the red pipe
            floor = [[tuple(r.at(y + dy, x, h)) for x, h in ((-1.2, 0.3), (1.2, 0.3), (1.2, -0.1), (-1.2, -0.1))[::-1]] for dy in (-1.5, 1.5)]
            k.loft("Hardware", FLAT, floor)
        for s in (-1, 1):
            if r.torn_end == s:  # the torn end is stuffed with scrap far inside
                y = (r.y1 - 3.0) if s > 0 else (r.y0 + 3.0)
                k.loft("Hardware", FLAT, [[tuple(r.at(y + dy, x * 0.9, h * 0.9)) for x, h in RIB] for dy in (-0.2, 0.2)])
            else:
                r.header(k, ch, s, {(0, 1): "Accent", (2, -1): "Accent", (4, 1): "Primary", (6, -1): "Primary"}.get((i, s)))
    r0, r1, r2, r3, r4, r5, r6 = RIBS
    # The top rib: a strap round it, a lip and a patch on its back.
    r0.wrap_strap(p, "Hardware", -2.3)
    r0.patch(p, "Primary", 1.6, "back", 5.0, 401, 2.3)
    r0.patch(p, "Accent", 2.6, "front", 2.8, 402)
    r0.patch(p, "Primary", -0.2, "top", 4.0, 403, 3.0)
    r0.patch(p, "Primary", 0.8, "under", 4.4, 404, 3.0, -0.6)
    band(p, [r0.at(-5.0, -1.5, -2.0), r0.at(-1.0, -0.9, -3.15), r0.at(4.6, -0.6, -3.1)], 0.9, ALONG, "Hardware")

    r1.patch(p, "Primary", -2.4, "front", 3.8, 62)
    r1.edge_patch(p, "Accent", 1.0, 3.0, 412)
    r1.patch(p, "Primary", -2.0, "under", 3.6, 413, 3.4, -0.6)
    r1.patch(p, "Primary", 0.4, "back", 4.2, 414, 2.2)

    r2.wrap_strap(p, "Accent", 1.7, -0.8)
    r2.patch(p, "Secondary", 0.6, "front", 3.0, 63)
    r2.patch(p, "Secondary", 0.0, "under", 4.0, 423, 3.4, -0.4)
    r2.bead_(p, -0.6, 0.8)

    r3.bead_(p, 1.0, 1.4)
    r3.edge_patch(p, "Primary", 3.4, 3.0, 432)
    r3.patch(p, "Primary", 1.4, "under", 3.6, 433, 3.4, -0.8)

    r4.patch(p, "Primary", 1.3, "front", 2.8, 64)
    r4.edge_patch(p, "Accent", 2.9, 3.0, 442, -1)
    r4.bead_(p, -4.0, -0.4)
    r4.patch(p, "Primary", -0.4, "under", 4.4, 443, 3.4, -0.6)

    r5.wrap_strap(p, "Hardware", -1.6, 1.0)
    r5.patch(p, "Secondary", 1.4, "front", 3.0, 65)
    r5.patch(p, "Primary", 2.6, "under", 3.8, 452, 3.4, -0.4)
    r5.bead_(p, -3.9, 0.7)

    r6.patch(p, "Primary", 0.9, "front", 2.4, 66)
    r6.edge_patch(p, "Accent", 2.6, 3.4, 462)
    r6.patch(p, "Primary", -2.2, "under", 4.4, 463, 3.6, -0.5)
    r6.patch(p, "Primary", 1.8, "back", 4.4, 464, 2.2)
    band(p, [r6.at(-0.2, 0.2, 3.15), r6.at(0.2, 1.75, 2.0), r6.at(0.5, 1.8, -2.0), r6.at(0.9, 0.2, -3.2)], 1.0, SIDE, "Hardware")
    # Lips along the lower edge of three ribs, hanging off at one end.
    for r, ch, y0, y1, drop_ in ((r0, "Accent", -4.6, 1.0, 0.9), (r4, "Hardware", -1.0, 4.8, 0.0), (r6, "Primary", -4.8, 4.0, 0.6)):
        band(p, [r.at(y0, 1.45, -2.2), r.at((y0 + y1) / 2, 1.5, -2.3), r.at(y1, 1.6 + drop_, -2.5)], 0.7, FRONT, ch, 0.45)


def shin(b):
    p, k = b.node("shin", soft=0), b.node("keepshin", soft=0)
    disc(k, KNEE, SIDE, 4.0, 2.75, "Accent", 6, 4)
    for x0, ch in ((-2.3, "Primary"), (1.7, "Secondary")):
        spun(p, ch, KNEE + SIDE * x0, KNEE + SIDE * (x0 + 0.7), ring(2.45, 3.03, 0.7, 0.12), 12)
    # The two pipes, with collars in every gap between the ribs.
    for s in (-1, 1):
        a, c = S(-7.0, 3.4, s * 3.3), S(22.0, 2.8, s * 3.3)
        bar(k, "Primary", a, c, 1.05, 8)
        for e, way_ in ((a, -ALONG), (c, ALONG)):
            clamp(k, e, way_, 1.45, "Accent", 1.0)
        for i in range(6):
            t = -3.8 + i * 4.15
            clamp(p, S(t, 3.4 - (t + 7) * 0.02, s * 3.3), ALONG, 1.4, "Detail" if (i + (s > 0)) % 2 else "Hardware", 0.7)
    radiator(p, k)
    # What holds the broken one's missing half: bare pipe, wrapped in wire, and the stub of a fin.
    wrap(p, S(6.0, 3.3, -3.3), S(7.6, 3.3, -3.3), 1.25, 3.5, 0.24)
    side_prism(p, "Primary", [S(5.6, 2.0), S(7.8, 2.0), S(7.2, 5.6), S(6.4, 4.8), S(5.9, 5.9)], -1.0, 0.35, 0.12)
    # The bone and the core behind the ribs, with cross ties, and the bracket from the knee.
    side_prism(p, "Hardware", [S(-4.0, -0.9), S(27.0, -0.9), S(27.0, 1.8), S(-4.0, 2.6)], 0, 1.0)
    for t in (-2.0, 2.2, 10.6, 14.6, 18.8, 23.0):
        side_prism(p, "Detail", [S(t, -1.2), S(t + 0.9, -1.2), S(t + 0.9, 2.2), S(t, 2.2)], 0, 1.35)
    for t in (0.2, 8.4, 16.8):
        bar(k, "Hardware", S(t, 0.8, -3.6), S(t, 0.8, 3.6), 0.55)
        for s in (-1, 1):
            clamp(p, S(t, 0.8, s * 1.9), SIDE, 0.85, "Accent", 0.8)
    # Clips and bolts down the back of the black bone.
    for t, ch in ((1.0, "Primary"), (6.4, "Accent"), (12.6, "Secondary"), (20.8, "Primary"), (25.4, "Accent")):
        side_prism(p, ch, [S(t, -1.35), S(t + 1.3, -1.35), S(t + 1.3, 0.2), S(t, 0.2)], 0, 1.2, 0.14)
        bolt(p, S(t + 0.65, -1.35), -FRONT, 0.45)
    for s, ch in ((1, "Accent"), (-1, "Primary")):
        side_prism(p, ch, [KNEE + V((-1.6, 0, 1.4)), S(-4.6, 2.4), S(2.0, 2.8), KNEE + V((-0.6, 0, -2.0))], s * 1.55, 0.3, 0.14)
        for t in (-2.4, 0.6):
            bolt(p, S(t, 1.7, s * 1.85), (0, s, 0), 0.42)
    # A plate low on the back, from another machine, with its patch.
    for s in (-1, 1):
        side_prism(p, "Primary" if s > 0 else "Accent", [S(16.0, -0.6), S(24.6, -0.9), S(24.0, 1.8), S(17.0, 2.2)], s * 1.7, 0.3, 0.14)
        for t, h in ((17.2, -0.1), (23.2, 0.9), (20.0, 0.4)):
            bolt(p, S(t, h, s * 2.0), (0, s, 0), 0.45)

    # The ram and two hoses on the inside of the bend.
    a, c = P(-2.0, 5.2), P(6.3, -7.6)
    for s in (-1, 1):
        ram(k, a + SIDE * (s * 1.7), c + SIDE * (s * 1.1), 0.62, "Accent" if s > 0 else "Primary")
        bar(k, "Hardware", c + SIDE * (s * 1.8), S(21.0, -0.3), 0.7)
    for t in (0.3, 0.64):
        m = a.lerp(c, t)
        bar(k, "Hardware", m - SIDE * 1.7, m + SIDE * 1.7, 0.45)
    bar(k, "Hardware", a.lerp(c, 0.64), S(13.0, -0.2), 0.55)
    hose(k, [P(-3.4, 8.6, 2.6), P(-0.6, 3.6, 3.0), P(3.0, -1.4, 2.4), P(7.6, -5.0, 1.4), P(10.6, -9.4, 1.4)], 0.45)
    bar(k, "Hardware", S(22.0, 2.0), CUFF + DOWN * 0.6, 1.3, 8)
    for s in (-1, 1):
        bar(k, "Hardware", S(21.6, 2.8, s * 3.3), CUFF + DOWN * 0.8 + SIDE * (s * 2.2), 0.8)
    cuff(k, 0.95)
    wrap(p, CUFF - DOWN * 1.3, CUFF - DOWN * 0.1, 1.55, 2.6, 0.26, "Accent")


# ---------------------------------------------------------------- foot: a stepped spike


def foot(b):
    p, k = b.node("foot", soft=0), b.node("keepfoot", soft=0)
    disc(k, ANKLE, SIDE, 3.0, 2.1, "Secondary", 5, 2)
    bar(k, "Hardware", CUFF + DOWN * 1.8, ANKLE, 1.7, 8)
    down = (TIP - ANKLE).normalized()

    def at(t):
        return ANKLE.lerp(TIP, t)

    spun(k, "Hardware", at(0.12), at(0.72), [(0, 1.55), (0.3, 1.55), (0.34, 1.95), (0.55, 1.95), (0.58, 1.35), (1, 0.95)], 10)
    spun(k, "Accent", at(0.31), at(0.45), [(0, 1.9), (0.2, 2.2), (0.8, 2.2), (1, 1.9)], 10)
    point_(k, TIP, (TIP - at(0.68)).length, 1.05)
    wrap(p, at(0.56), at(0.7), 1.3, 3.0, 0.24)
    # A torn guard in front of the spike, and a cheek on each side.
    guard = quad(at(-0.05) + V((2.3, -1.5, 0.6)), at(-0.05) + V((2.3, 1.5, 0.6)), at(0.6) + V((1.4, 0.6, 0)), at(0.6) + V((1.4, -0.6, 0)), (1, 0, 0), 0.6)
    torn(p, "Primary", guard, 4, 5, 0.36, jag=0.4, seed=81)
    bolt(p, guard(0.5, 0.25) + V((0.2, 0, 0)), (1, 0, 0.2), 0.45)
    rust(p, guard, 0.5, 0.6, 0.26, 0.16, 82, lift=0.24)
    for s, ch in ((1, "Secondary"), (-1, "Accent")):
        side_prism(p, ch, [P(12.0, -12.2), P(15.0, -12.4), P(15.6, -15.4), P(14.4, -16.8), P(12.6, -15.2)], s * 2.45, 0.25, 0.14)
        bolt(p, P(13.8, -13.6, s * 2.7), (0, s, 0), 0.45)


def build():
    b = Remake("JunkQuadLeg2", (40, 18, 43), JUNK, MESHES)
    junk_look(b)
    thigh(b)
    shin(b)
    foot(b)
    return b
