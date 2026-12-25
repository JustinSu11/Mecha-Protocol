"""Patchwork Leg: a junk mech leg, torn rust sheets strapped and welded on a dark girder frame, with rams behind.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward. JunkLeg2 and JunkLeg3 use the helpers of this script."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
PLAIN = 9000
MESHES = {
    f"{mesh}.{piece.title()}": [(piece, colors), ("keep" + piece, colors)]
    for piece in ("thigh", "shin", "foot")
    for mesh, colors in (
        ("Primary", ("Primary", "Red")),
        ("Secondary", ("Secondary",)),
        ("Accent", ("Accent",)),
        ("Detail", ("Detail", "Hardware")),
    )
}

HIP, KNEE, ANKLE = (-1.6, 19.4), (2.6, 1.0), (-2.6, -18.6)  # (y, z) of the drums
X = Vector((1, 0, 0))


def bolt(q, at, n, r=0.34, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.12, at + n * r * 1.1, [(0, r * 1.08), (1, r * 0.78)], 4)


def cyl(q, ch, a, b, r, sides=8):
    spun(q, ch, a, b, [(0, r), (1, r * 0.9)], sides)


def beam(q, ch, a, b, w, d, w1=None, d1=None):
    """A chamfered square girder from a to b, `w` half wide across the leg and `d` half deep."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    f = X.cross(u).normalized() if abs(u.x) < 0.9 else Vector((0, 1, 0))
    g = u.cross(f).normalized()
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.3
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + g * x + f * y for x, y in o])
    q.loft(ch, Matrix.Identity(4), rings)


def interp(rows, z, i):
    """A value of the profile rows (z, ...) at a height, rows from top to bottom. It runs on past both ends."""
    k = 0
    while k < len(rows) - 2 and z < rows[k + 1][0]:
        k += 1
    a, b = rows[k], rows[k + 1]
    return a[i] + (b[i] - a[i]) * (z - a[0]) / (b[0] - a[0])


class Sheet:
    """A torn sheet of scrap and what sits on it. u goes across and v down, both from 0 to 1."""

    def __init__(self, P, th=0.5):
        self.P, self.th = P, th

    def n(self, u, v):
        P = self.P
        return (P(u + 1e-3, v) - P(u - 1e-3, v)).cross(P(u, v + 1e-3) - P(u, v - 1e-3)).normalized()

    def at(self, u, v, h=0.0):
        """A point h studs above the outer face."""
        return self.P(u, v) + self.n(u, v) * (self.th / 2 + h)

    def frame(self, u, v, h=0.0, turn=0.0):
        n = self.n(u, v)
        right = self.P(u + 1e-3, v) - self.P(u - 1e-3, v)
        right = (right - n * right.dot(n)).normalized()
        return frame(self.at(u, v, h), right, n.cross(right)) @ Matrix.Rotation(turn, 4, "Z")

    def lay(self, q, ch, nu=7, nv=7, holes=(), jag=0.3, seed=1):
        torn(q, ch, self.P, nu, nv, self.th, holes=holes, jag=jag, seed=seed)
        return self

    def part(self, u0, v0, u1, v1, h):
        """A smaller sheet that lies on this one."""
        return Sheet(lambda u, v: self.at(u0 + (u1 - u0) * u, v0 + (v1 - v0) * v, h), 0.3)

    def bolts(self, q, *spots, h=0.0, r=0.34):
        for u, v in spots:
            bolt(q, self.at(u, v, h), self.n(u, v), r)

    def patch(self, q, ch, u0, v0, u1, v1, seed=2, skew=0.05):
        """A crooked patch, welded along one side and bolted at three corners."""

        def P(u, v):
            return self.at(u0 + (u1 - u0) * u + skew * (v - 0.5), v0 + (v1 - v0) * v - skew * (u - 0.5), 0.12)

        p = Sheet(P, 0.34).lay(q, ch, 3, 3, jag=0.25, seed=seed)
        p.bolts(q, (0.17, 0.17), (0.83, 0.17), (0.83, 0.83), r=0.32)
        seam(q, [p.at(-0.02, 0.12, -0.05), p.at(-0.02, 0.9, -0.05)], 0.22)
        return p

    def strap(self, q, v, u0=0.0, u1=1.0, width=0.9, slope=0.0, ch="Hardware"):
        """A bent strap across the sheet, bolted at both ends and once in between."""
        us = [u0 + (u1 - u0) * i / 5 for i in range(6)]
        pts = [self.at(u, v + slope * (u - 0.5), 0.14) for u in us]
        down = self.at(0.5, v + 0.02) - self.at(0.5, v - 0.02)
        q.bent(ch, pts, [width] * len(pts), 0.3, down)
        for i in (0, 2, 5):
            bolt(q, pts[i] + self.n(us[i], v) * 0.1, self.n(us[i], v), 0.34)

    def weld(self, q, spots, r=0.22):
        seam(q, [self.at(u, v, -0.04) for u, v in spots], r)

    def hatch(self, q, u, v, w, h, ch="Secondary", turn=0.0):
        """A lid on a dark frame, with a hinge and a latch."""
        f = self.frame(u, v, -0.08, turn)
        q.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2, 0.3), 0.36, 0.1)
        q.slab(ch, f @ Matrix.Translation((0, 0, 0.3)), box(-w / 2 + 0.3, -h / 2 + 0.3, w / 2 - 0.3, h / 2 - 0.3, 0.25), 0.3, 0.08)
        for x in (-w / 4, w / 4):
            cyl(q, "Detail", f @ Vector((x - 0.4, h / 2 - 0.1, 0.45)), f @ Vector((x + 0.4, h / 2 - 0.1, 0.45)), 0.32, 6)
        q.slab("Detail", f @ Matrix.Translation((-0.25, -h / 2 + 0.1, 0.4)), box(0, 0, 0.5, 1.0, 0.1), 0.4, 0.1)

    def louvre(self, q, u, v, w, h, slats=3, ch="Accent", turn=0.0):
        """A vent of slanted slats in a frame."""
        f = self.frame(u, v, -0.08, turn)
        q.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2, 0.25), 0.32, 0.08)
        step = (h - 0.4) / slats
        for i in range(slats):
            y = -h / 2 + 0.2 + step * i
            q.slab(ch, f @ Matrix.Translation((0, 0, 0.26)), box(-w / 2 + 0.3, y + step * 0.1, w / 2 - 0.3, y + step * 0.62), 0.34, 0.1)


def stay(q, sheet, u, v, x=None, y=None):
    """A stud that holds a sheet on the frame: from its inner face to x or y."""
    a = sheet.at(u, v, -sheet.th + 0.1)
    b = Vector((a.x if x is None else x, a.y if y is None else y, a.z))
    if (b - a).length > 0.3:
        cyl(q, "Hardware", a, b, 0.42, 5)


def front_sheet(rows, bulge=1.3, th=0.5):
    """rows: (z, y of the middle, half width)."""

    def P(u, v):
        z = rows[0][0] + (rows[-1][0] - rows[0][0]) * v
        k = 2 * u - 1
        return Vector((k * interp(rows, z, 2), interp(rows, z, 1) - bulge * k * k, z))

    return Sheet(P, th)


def back_sheet(rows, bulge=1.0, th=0.5):
    def P(u, v):
        z = rows[0][0] + (rows[-1][0] - rows[0][0]) * v
        k = 2 * u - 1
        return Vector((-k * interp(rows, z, 2), interp(rows, z, 1) + bulge * k * k, z))

    return Sheet(P, th)


def side_sheet(s, rows, bulge=0.4, th=0.45):
    """A sheet on the flank s (1 or -1). rows: (z, x from the middle, y of the middle, half depth)."""

    def P(u, v):
        z = rows[0][0] + (rows[-1][0] - rows[0][0]) * v
        k = 2 * u - 1
        return Vector((s * (interp(rows, z, 1) - bulge * k * k), interp(rows, z, 2) - s * k * interp(rows, z, 3), z))

    return Sheet(P, th)


def drum(q, k, y, z, half, r, cap="Accent", sides=12):
    """A joint across the leg: a black drum with two steel collars, and a bolted cap at each end. One bolt is missing."""
    spun(k, "Hardware", (-half, y, z), (half, y, z), [(0, r * 0.84), (0.06, r), (0.94, r), (1, r * 0.84)], sides)
    for s in (-1, 1):
        x = s * half * 0.56
        spun(k, "Detail", (x - 0.35, y, z), (x + 0.35, y, z), [(0, r * 0.98), (0.2, r * 1.1), (0.8, r * 1.1), (1, r * 0.98)], sides)
        cyl(k, cap, (s * (half - 0.2), y, z), (s * (half + 0.42), y, z), r * 0.66, sides)
        bolt(q, (s * (half + 0.4), y, z), (s, 0, 0), r * 0.22, "Hardware")
        for i in range(6):
            if i == 4 and s > 0:
                continue
            a = TAU * i / 6 + 0.4 * s
            bolt(q, (s * (half + 0.36), y + math.cos(a) * r * 0.46, z + math.sin(a) * r * 0.46), (s, 0, 0), 0.32)


def ram(q, k, a, b, r, band="Accent", clamps=(0.16, 0.38)):
    """A hydraulic ram: eyes at both ends, a dark cylinder with a gland, a steel rod and split clamps."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.56)
    spun(k, "Hardware", a, m, [(0, r), (0.9, r), (1, r * 0.85)], 8)
    cyl(k, band, m - u * 0.5, m + u * 0.4, r * 1.36, 6)
    cyl(k, "Detail", m, b, r * 0.66, 6)
    for t in clamps:
        p = a.lerp(b, t)
        cyl(k, "Detail", p - u * 0.4, p + u * 0.4, r * 1.3, 6)
    if (b - m).length > 3.5:
        p = m.lerp(b, 0.56)
        cyl(k, "Hardware", p - u * 0.55, p + u * 0.55, r * 1.05)
    for e in (a, b):
        cyl(k, "Hardware", e - X * r * 1.4, e + X * r * 1.4, r * 0.95)
        for s in (-1, 1):
            bolt(q, e + X * s * r * 1.35, X * s, 0.32)


def hose(q, k, pts, r=0.38, ch="Hardware", every=2.8):
    """A hose with a fitting on both ends and a clamp every few studs."""
    path = pipe(q, ch, [Vector(p) for p in pts], r, 5, 2)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(k, "Accent", e - d * 0.1, e + d * r * 2.4, r * 1.55, 6)
    done = 0.0
    for a, b in zip(path, path[1:]):
        done += (b - a).length
        if done > every and (b - path[-1]).length > 1.5:
            done = 0.0
            d = (b - a).normalized()
            cyl(k, "Detail", b - d * 0.35, b + d * 0.35, r * 1.5, 6)


def seam(q, pts, r=0.22):
    """A fat weld bead, built low: it swells at every second point."""
    pts = [Vector(p) for p in pts]
    path = [a.lerp(b, i / 2) for a, b in zip(pts, pts[1:]) for i in range(2)] + [pts[-1]]
    pipe(q, "Detail", path, lambda t: r * (1.25 if round(t * (len(path) - 1)) % 2 else 0.85), 4, 1)


def binding(q, a, b, R, turns=3.5, r=0.2, ch="Detail"):
    """Wire wound by hand round a joint or a girder, with a loose end."""
    coil(q, ch, a, b, R, turns, r, 3, 9)
    f = along(Vector(a), Vector(b))
    pipe(q, ch, [f @ Vector((R, 0, 0)), f @ Vector((R + 0.5, 0.3, -0.3)), f @ Vector((R + 0.5, 0.9, -0.9))], r, 4, 1)


def mount(q, k):
    """The turntable that hangs the leg on the body."""
    for x, y in ((2.6, 2.2), (-2.6, 2.2), (-2.6, -3.0), (2.6, -3.0)):
        bolt(q, (x, y, 24.6), (0, 0, 1), 0.32)
    spun(k, "Hardware", (0, -0.4, 24.85), (0, -0.4, 23.5), [(0, 4.3), (0.2, 4.7), (0.8, 4.7), (1, 4.2)], 14)
    spun(k, "Detail", (0, -0.4, 23.6), (0, -0.4, 22.5), [(0, 3.7), (0.3, 4.0), (1, 3.3)], 10)
    for i in range(7):
        t = TAU * i / 8 + 0.39
        d = Vector((math.cos(t), math.sin(t), 0))
        bolt(q, Vector((0, -0.4, 24.2)) + d * 4.55, d, 0.42)
    beam(q, "Hardware", (0, -0.6, 23.0), (0, -1.5, 20.4), 2.1, 1.7)
    seam(q, [(x, 3.35 - x * x * 0.14, 23.4) for x in (-2.6, -0.9, 0.9, 2.6)], 0.24)


def thigh_frame(q, k, girders=True):
    """The bones of the thigh: two girders, cross pins with collars, and the gusset blocks."""
    for x in (-1.9, 1.9):
        if girders:
            beam(q, "Hardware", (x, -1.4, 18.6), (x, 0.9, 11), 0.7, 1.2)
            beam(q, "Hardware", (x, 0.9, 11), (x * 0.9, 2.6, 2.6), 0.7, 1.2, 0.6, 0.9)
    for y, z, w in ((-0.7, 15.8, 3.0), (0.4, 12.0, 3.2), (1.3, 8.2, 3.0), (2.1, 4.6, 2.7)):
        cyl(q, "Detail", (-w, y, z), (w, y, z), 0.6, 8)
        cyl(q, "Red", (-0.8, y, z), (0.8, y, z), 1.0, 8)
        for x in (-w, w):
            cyl(q, "Hardware", (x - 0.35, y, z), (x + 0.35, y, z), 0.95, 6)
    beam(q, "Hardware", (0, -2.2, 17.4), (0, -0.6, 13.6), 1.4, 1.0)


def gearbox(q, k, a, b, w, d, fins=4, ch="Red"):
    """A block of machinery that fills the frame, with cooling ribs on both sides and a round cover."""
    a, b = Vector(a), Vector(b)
    beam(k, "Hardware", a, b, w, d, w * 0.85, d * 0.8)
    u = (b - a).normalized()
    for i in range(fins):
        p = a.lerp(b, (i + 0.6) / (fins + 0.2))
        beam(q, "Detail", p - u * 0.3, p + u * 0.3, w + 0.4, d * 0.92)
    m = a.lerp(b, 0.45)
    for s in (-1, 1):
        cyl(k, ch, m + X * s * (w - 0.1), m + X * s * (w + 0.65), d * 0.72, 10)
        bolt(q, m + X * s * (w + 0.65), X * s, d * 0.24, "Hardware")


def thigh(q, k):
    mount(q, k)
    drum(q, k, *HIP, 4.9, 2.8)
    for s in (-1, 1):  # cheeks of the yoke
        f = face((s * 4.35, -1.4, 21.4), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        q.slab("Red", f, [(-2.4, 2.0), (-1.4, -0.3), (1.6, -0.1), (2.8, 1.8)], 0.7, 0.16)
        bolt(q, (s * 5.1, -2.6, 22.6), (s, 0, 0))
        bolt(q, (s * 5.1, 0.0, 22.6), (s, 0, 0))
    thigh_frame(q, k)
    gearbox(q, k, (0, 2.3, 18.4), (0, 4.0, 5.4), 2.4, 2.2, 5, "Accent")
    # the front: two sheets with machinery in the gap between them
    top = front_sheet([(22.0, 2.9, 3.4), (17.0, 5.4, 5.1), (12.2, 6.1, 4.9)]).lay(q, "Primary", 8, 7, holes=[(0.74, 0.3, 0.12)], seed=3)
    low = front_sheet([(11.2, 6.0, 4.6), (8.6, 6.3, 4.3), (4.6, 5.3, 3.0)]).lay(q, "Primary", 7, 5, seed=4)
    top.patch(q, "Secondary", 0.1, 0.08, 0.48, 0.42, seed=5, skew=0.07)
    top.louvre(q, 0.67, 0.65, 3.0, 2.8, turn=-0.14)
    top.patch(q, "Accent", 0.12, 0.62, 0.4, 0.88, seed=6, skew=-0.09)
    top.strap(q, 0.51, 0.03, 0.97, 1.0, slope=0.07)
    top.weld(q, [(0.12, 0.02), (0.4, 0.03), (0.66, 0.01), (0.9, 0.02)])
    top.bolts(q, (0.9, 0.1), (0.93, 0.86), (0.07, 0.93), (0.56, 0.08), (0.52, 0.9))
    rust(q, top.P, 0.86, 0.3, 0.09, 0.1, 7, lift=0.31)
    low.patch(q, "Secondary", 0.34, 0.14, 0.92, 0.62, seed=8, skew=-0.08)
    low.strap(q, 0.78, 0.03, 0.97, 0.9, slope=-0.08)
    low.bolts(q, (0.1, 0.14), (0.14, 0.52), (0.92, 0.9), (0.1, 0.94))
    low.weld(q, [(0.08, 0.03), (0.3, 0.02)])
    rust(q, low.P, 0.18, 0.34, 0.1, 0.13, 9, lift=0.31)
    for x in (-2.6, 2.6):  # hinge posts over the gap
        cyl(k, "Hardware", (x, 4.7, 13.2), (x, 4.7, 10.2), 0.55, 8)
        cyl(k, "Accent", (x, 4.7, 12.3), (x, 4.7, 11.2), 0.85, 8)
    cyl(q, "Detail", (-2.6, 4.2, 11.7), (2.6, 4.2, 11.7), 0.5, 6)
    # one flank has a blue sheet and a yellow scrap, on the other the sheet is gone
    left = side_sheet(-1, [(19.0, 4.3, 0.8, 2.6), (13.0, 4.7, 1.6, 3.3), (6.4, 3.9, 2.6, 2.4)]).lay(q, "Secondary", 6, 8, holes=[(0.6, 0.72, 0.12)], seed=10)
    for u, v in ((0.5, 0.15), (0.5, 0.5), (0.5, 0.86)):
        stay(q, left, u, v, x=-1.9)
    stay(q, top, 0.3, 0.3, y=0.4)
    stay(q, low, 0.5, 0.5, y=2.0)
    left.patch(q, "Primary", 0.2, 0.34, 0.82, 0.58, seed=11, skew=0.1)
    left.strap(q, 0.2, 0.02, 0.98, 0.9, slope=0.1)
    left.louvre(q, 0.4, 0.82, 2.4, 2.0, turn=0.1)
    left.bolts(q, (0.12, 0.07), (0.88, 0.07), (0.9, 0.67), (0.1, 0.64), (0.85, 0.92))
    scrap = side_sheet(1, [(19.0, 4.1, 0.0, 2.4), (15.0, 4.4, 0.7, 2.6)]).lay(q, "Accent", 5, 3, jag=0.6, seed=12)
    scrap.bolts(q, (0.16, 0.24), (0.8, 0.22))
    scrap.strap(q, 0.6, 0.02, 0.98, 0.8, slope=-0.2)
    low_bit = side_sheet(1, [(9.4, 3.8, 2.0, 2.2), (5.4, 3.6, 2.4, 1.6)]).lay(q, "Primary", 4, 3, jag=0.5, seed=13)
    low_bit.bolts(q, (0.2, 0.3), (0.8, 0.3), (0.5, 0.75))
    stay(q, scrap, 0.5, 0.5, x=1.9)
    stay(q, low_bit, 0.5, 0.5, x=1.9)
    hose(q, q, [(2.6, 0.8, 18.0), (3.9, 1.8, 13.8), (3.4, 0.2, 9.6), (2.9, 2.6, 5.0)], 0.45)
    hose(q, q, [(2.6, 2.6, 16.6), (3.2, 3.2, 12.0), (3.0, 3.6, 8.0), (2.4, 3.4, 5.4)], 0.34, "Detail")
    # behind: a rust guard over the hip, a crossbar and two rams that don't match
    guard = back_sheet([(22.4, -3.9, 2.3), (19.8, -4.9, 2.7), (17.4, -4.6, 2.2)], 0.8).lay(q, "Primary", 5, 4, seed=14)
    guard.patch(q, "Accent", 0.2, 0.2, 0.7, 0.7, seed=15, skew=0.1)
    guard.bolts(q, (0.86, 0.2), (0.86, 0.8), (0.14, 0.82))
    cyl(k, "Secondary", (-3.0, -4.4, 16.6), (3.0, -4.4, 16.6), 0.85, 10)
    beam(q, "Hardware", (0, -4.4, 16.6), (0, -1.0, 17.4), 0.9, 0.7)
    for s, r, band in ((-1, 0.75, "Accent"), (1, 0.66, "Primary")):
        ram(q, k, (s * 1.8, -4.4, 16.4), (s * 1.8, -1.5, 4.2), r, band)
        beam(q, "Hardware", (s * 1.8, -1.5, 4.2), (s * 1.8, 1.8, 4.4), 0.55, 0.6)
    binding(q, (-2.9, -4.4, 16.6), (-2.3, -4.4, 16.6), 1.0, 3)
    q.bent("Hardware", [(-2.6, -2.9, 9.4), (0, -3.5, 9.6), (2.6, -2.9, 9.0)], [1.0, 1.0, 1.0], 0.34, (0, 0, 1))
    for x in (-1.8, 1.8):
        bolt(q, (x, -3.4, 9.45), (0, -1, 0))


def shin_frame(q, k):
    drum(q, k, *KNEE, 3.7, 2.55, "Primary")
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.7, 2.3, -0.4), (s * 1.5, -2.4, -17.6), 0.65, 1.0, 0.55, 0.8)
    beam(q, "Hardware", (0, 3.4, -3.0), (0, -0.6, -15.6), 0.9, 1.2)
    for y, z in ((1.6, -4.2), (0.4, -8.6), (-0.8, -12.8), (-1.8, -16.2)):
        cyl(q, "Detail", (-3.0, y, z), (3.0, y, z), 0.55, 6)
        cyl(q, "Red", (-0.98, y, z), (0.98, y, z), 1.0, 8)


def shin(q, k):
    shin_frame(q, k)
    binding(q, (-3.3, *KNEE), (-2.5, *KNEE), 2.75, 2.5, 0.22)
    cap = front_sheet([(4.8, 6.1, 1.7), (1.6, 7.3, 2.9), (-1.6, 6.3, 2.1)], 1.0, 0.7).lay(q, "Accent", 5, 5, jag=0.3, seed=20)
    cap.strap(q, 0.5, 0.0, 1.0, 0.9)
    cap.bolts(q, (0.24, 0.17), (0.76, 0.17), (0.25, 0.84), (0.75, 0.84))
    rust(q, cap.P, 0.7, 0.3, 0.12, 0.1, 21, lift=0.41)
    for x in (-1.5, 1.5):
        beam(q, "Hardware", (x, 2.9, 1.0), (x, 6.0, 1.4), 0.45, 0.8)
    gearbox(q, k, (0, 3.3, -3.6), (0, 1.3, -13.6), 2.4, 2.4, 4)
    gearbox(q, k, (0, -1.4, -3.0), (0, -2.4, -10.0), 1.3, 1.3, 3, "Secondary")
    fr = front_sheet([(-2.8, 5.6, 3.6), (-6.6, 6.5, 5.0), (-12.0, 4.7, 4.5), (-16.4, 2.2, 3.1)], 1.5).lay(q, "Primary", 8, 10, holes=[(0.26, 0.7, 0.1)], seed=22)
    fr.patch(q, "Secondary", 0.36, 0.1, 0.9, 0.42, seed=23, skew=-0.07)
    fr.hatch(q, 0.62, 0.66, 3.2, 3.0, "Accent", 0.16)
    fr.patch(q, "Red", 0.08, 0.16, 0.3, 0.45, seed=24, skew=0.1)
    fr.strap(q, 0.5, 0.02, 0.98, 1.0, slope=-0.09)
    fr.louvre(q, 0.45, 0.87, 3.2, 2.0, 2, "Secondary", -0.05)
    fr.weld(q, [(0.1, 0.02), (0.38, 0.03), (0.64, 0.01), (0.92, 0.02)])
    fr.bolts(q, (0.08, 0.08), (0.93, 0.5), (0.91, 0.86), (0.09, 0.9), (0.12, 0.56))
    rust(q, fr.P, 0.2, 0.84, 0.09, 0.07, 25, lift=0.31)
    for s, ch, seed in ((-1, "Primary", 26), (1, "Secondary", 27)):
        fl = side_sheet(s, [(-3.4, 3.7, 1.4, 2.2), (-7.4, 4.3, 1.4, 2.8), (-13.4, 3.6, -0.4, 1.8)]).lay(q, ch, 5, 7, holes=[(0.45, 0.62, 0.11)] if s > 0 else [], seed=seed)
        for v in (0.2, 0.7):
            stay(q, fl, 0.5, v, x=s * 1.6)
        fl.patch(q, "Accent" if s > 0 else "Secondary", 0.18, 0.14, 0.76, 0.4, seed=seed + 2, skew=0.09)
        fl.strap(q, 0.8 if s > 0 else 0.56, 0.02, 0.98, 0.9, slope=0.12 * s)
        fl.bolts(q, (0.14, 0.07), (0.86, 0.07), (0.86, 0.9), (0.16, 0.7))
        hose(q, k, [(s * 2.4, -0.6, -1.4), (s * 3.1, -2.6, -5.0), (s * 2.7, -2.4, -10.4), (s * 2.1, -2.8, -16.6)], 0.4, "Hardware" if s > 0 else "Detail")
    calf = back_sheet([(-1.8, -1.9, 2.3), (-6.0, -4.7, 3.3), (-11.6, -4.1, 2.2)], 1.1).lay(q, "Primary", 6, 6, holes=[(0.3, 0.34, 0.12)], seed=30)
    calf.patch(q, "Secondary", 0.36, 0.44, 0.9, 0.82, seed=31, skew=0.08)
    calf.strap(q, 0.3, 0.02, 0.98, 0.9)
    calf.louvre(q, 0.28, 0.66, 1.9, 2.2, 3, "Accent", 0.08)
    calf.bolts(q, (0.8, 0.1), (0.14, 0.9), (0.82, 0.92), (0.18, 0.1))
    for z in (-4.4, -9.6):
        cyl(q, "Hardware", (0, 0.2, z), (0, -3.6, z), 0.9, 8)
    cyl(k, "Accent", (-2.6, -3.3, -11.6), (2.6, -3.3, -11.6), 0.7, 8)
    for s in (-1, 1):
        ram(q, k, (s * 1.6, -3.3, -11.6), (s * 1.6, -4.7, -17.4), 0.6, "Accent" if s < 0 else "Secondary", clamps=(0.3,))
        beam(q, "Hardware", (s * 1.6, -4.7, -17.4), (s * 1.6, -2.2, -17.8), 0.5, 0.55)


def cleats(q, ys, half, x=0.0):
    """Welded bars under a sole, down to the ground."""
    for i, y in enumerate(ys):
        beam(q, "Red" if i % 2 else "Detail", (x - half, y, -24.82), (x + half, y + 0.25 * (i % 2), -24.82), 0.18, 0.36)


def toe(q, k, x, tip, ch, seed, patch_ch, hole=False):
    """A steel sole with a curved scrap of sheet over it."""
    beam(k, "Hardware", (x, -0.6, -24.4), (x, tip, -24.4), 2.2, 0.42, 1.6, 0.42)
    cleats(q, (0.6, 2.8, 5.0), 1.5, x)
    pipe(q, "Detail", [(x - 1.75, tip - 0.9, -24.2), (x - 1.0, tip + 0.1, -24.0), (x + 1.0, tip + 0.1, -24.0), (x + 1.75, tip - 0.9, -24.2)], 0.36, 5, 1)
    beam(q, "Hardware", (x * 0.6, -2.0, -21.6), (x, 2.6, -23.0), 1.3, 1.1)

    def P(u, v):
        a = math.pi * (0.03 + 0.94 * u)
        y = 0.2 + (tip - 0.2) * v
        return Vector((x - math.cos(a) * (2.35 - 0.6 * v), y, -24.1 + math.sin(a) * (3.4 - 2.4 * v)))

    cap = Sheet(P, 0.45).lay(q, ch, 6, 5, holes=[(0.7, 0.4, 0.12)] if hole else [], jag=0.22, seed=seed)
    cap.strap(q, 0.6, 0.04, 0.96, 0.9)
    cap.patch(q, patch_ch, 0.28, 0.1, 0.62, 0.45, seed=seed + 1, skew=0.1)
    cap.bolts(q, (0.3, 0.84), (0.7, 0.84), (0.12, 0.2), (0.88, 0.2))
    cap.weld(q, [(0.16, 0.0), (0.5, 0.01), (0.84, 0.0)])


def ankle_joint(q, k, cap="Accent"):
    drum(q, k, *ANKLE, 2.45, 2.0, cap, 12)
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.5, ANKLE[0], ANKLE[1]), (s * 2.4, 0.6, -23.4), 0.6, 1.0, 0.8, 1.3)


def foot(q, k):
    ankle_joint(q, k)
    toe(q, k, -2.95, 7.7, "Secondary", 41, "Primary", True)
    toe(q, k, 2.95, 7.0, "Primary", 44, "Accent")
    beam(k, "Hardware", (0, -1.0, -23.3), (0, 2.4, -23.3), 3.0, 1.1)
    cyl(k, "Accent", (-3.2, 1.4, -21.9), (3.2, 1.4, -21.9), 0.6, 8)
    plate = front_sheet([(-18.6, 0.6, 1.8), (-20.0, 2.4, 2.5), (-21.6, 3.8, 1.7)], 0.7, 0.55).lay(q, "Accent", 4, 4, jag=0.3, seed=47)
    plate.bolts(q, (0.22, 0.24), (0.78, 0.24), (0.5, 0.78))
    binding(q, (-0.9, -1.8, -20.9), (0.9, -1.8, -20.9), 1.7, 3)
    # the heel: a long block on its own sole, with a scrap on top
    beam(k, "Hardware", (0, -1.4, -24.4), (0, -7.0, -24.4), 2.2, 0.42, 1.5, 0.42)
    cleats(q, (-2.6, -4.4, -6.2), 1.3)
    beam(k, "Hardware", (0, -2.0, -24.2), (0, 0.4, -24.2), 1.6, 0.6)
    beam(q, "Hardware", (0, -1.8, -21.4), (0, -6.2, -23.4), 1.4, 1.3, 1.0, 0.8)

    def P(u, v):
        a = math.pi * (0.04 + 0.92 * u)
        return Vector((math.cos(a) * (2.3 - 0.6 * v), -2.4 - 4.8 * v, -23.9 + math.sin(a) * (2.6 - 1.6 * v)))

    heel = Sheet(P, 0.45).lay(q, "Primary", 6, 4, jag=0.25, seed=48)
    heel.strap(q, 0.5, 0.05, 0.95, 0.8)
    heel.bolts(q, (0.3, 0.2), (0.7, 0.2), (0.5, 0.84))


def build():
    b = Remake("JunkLeg", (12, 16, 50), JUNK, MESHES)
    junk_look(b)
    for piece, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node(piece, soft=0), b.node("keep" + piece, soft=0))
    return b
