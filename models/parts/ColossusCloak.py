"""ColossusCloak, "Whiteout". A polar station's snow machine that its own blizzard has buried: one shell of its fan duct is still orange
steel with its nozzle ring, the other has turned into thick blocks of glacier ice. Behind the slit there is only driving snow and a marker pole.
The mech is at -z, the slit looks along y."""

from kit.cloak import radius
from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#1d5fb4",  # deep glacier ice
    Accent="#63aaf0",  # the pale broken faces of the ice
    Void="#0c2a5e",  # the old ice deep inside
    Secondary="#e8661a",  # polar orange
    Red="#c02a14",
    Foam="#e6eef8",  # packed snow
    Hardware="#20242f",
    Detail="#8f9bb0",
    Gold="#c89a45",  # brass nozzles
)
MESHES = {
    "Detail.LampA": [("pole", None)],
    "Primary": [("*", ("Primary", "Void", "Accent"))],
    "Secondary": [("*", ("Secondary", "Red"))],
    "Accent": [("*", ("Foam",))],
    "Hardware": [("*", ("Hardware", "Detail", "Gold"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#9fd4ff"
PLAIN = 9000


def surf(side, deg, z, lift=0.0):
    a = math.radians(deg)
    r = radius(z) + lift
    return Vector((side * math.cos(a) * r, math.sin(a) * r, z))


def out_of(p):
    return Vector((p.x, p.y, 0)).normalized()


def wall(q, ch, side, a0, a1, low, high, lift, thick, nu=8, nv=12, jag=0.0, seed=0):
    """A piece of a shell. low(u) and high(u) are its lower and upper edge, u from 0 to 1. `jag` breaks its faces like old ice."""
    d = random.Random(seed)
    grid = [[d.uniform(-1, 1) for _ in range(nu + 1)] for _ in range(nv + 1)]
    rings = []
    for j in range(nv + 1):
        outer, inner = [], []
        for i in range(nu + 1):
            u = i / nu
            z = low(u) + (high(u) - low(u)) * j / nv
            deg = a0 + (a1 - a0) * u
            edge = i in (0, nu) or j in (0, nv)
            rough = grid[j][i] * jag * (0.4 if edge else 1.0)
            if jag:
                deg += 0 if i in (0, nu) and j % 2 else grid[(j * 3) % (nv + 1)][i] * jag * 3.0 * (1 if i in (0, nu) else 0.6)
            outer.append(tuple(surf(side, deg, z, lift + thick / 2 + rough)))
            inner.append(tuple(surf(side, deg, z, lift - thick / 2 + rough * 0.3)))
        rings.append(outer + inner[::-1])
    q.loft(ch, FLAT, rings)


def at_shell(side, deg, z, lift):
    """A frame that lies on a shell and looks outwards: x across, y up."""
    p = surf(side, deg, z, lift)
    o = out_of(p)
    up = (surf(side, deg, z + 0.2, lift) - surf(side, deg, z - 0.2, lift)).normalized()
    w = up.cross(o).normalized()
    return face(p, w, up, w.cross(up) if w.cross(up).dot(o) > 0 else up.cross(w))


def arcline(side, a0, a1, z, lift, n=16):
    zz = z if callable(z) else (lambda _u: z)
    return [surf(side, a0 + (a1 - a0) * i / n, zz(i / n), lift) for i in range(n + 1)]


def blob(q, ch, at, size, seed=0, lumps=0.1):
    """A soft heap of packed snow."""
    place = Matrix.Translation(at) @ Matrix.Diagonal((*size, 1))
    for v in bmesh.ops.create_icosphere(q.mesh[ch], subdivisions=3, radius=1)["verts"]:
        d = v.co.normalized()
        k = 1 + lumps * noise.noise(d * 1.9 + Vector((seed, 0, 0))) * 2
        v.co = place @ Vector((d.x * k, d.y * k, max(d.z, -0.35) * k))


# The orange shell: the half of the snow gun's duct that still shows its steel.
PANELS = ((-63, -34), (-31.5, -2), (0.5, 30), (32.5, 63))


def top_of(deg):
    return 6.35 - 1.5 * (abs(deg) / 63) ** 2


def steel(p, side=1):
    for k, (a0, a1) in enumerate(PANELS):
        hi = lambda u, a0=a0, a1=a1: top_of(a0 + (a1 - a0) * u)
        lo = lambda u: -4.75
        wall(p, "Secondary", side, a0, a1, lo, hi, -0.25, 0.42)
        # a pressed plate on each panel, with a shadow gap around it
        wall(p, "Secondary", side, a0 + 4, a1 - 4, lambda u: -1.7, lambda u, f=hi: f(u) - 1.05, 0.03, 0.26)
        # white livery band across the upper part
        wall(p, "Foam", side, a0 + 1, a1 - 1, lambda u: 2.35, lambda u: 3.3, 0.22, 0.14, nv=3)
        mid = (a0 + a1) / 2
        for z in (-1.25, 1.75, top_of(mid) - 1.45):
            for da in (-8.5, 8.5):
                p.rivet(at_shell(side, mid + da, z, 0.17), 0, 0, 0, 0.17)
        # warning chevrons along the foot
        for i in range(4):
            a = a0 + 2 + (a1 - a0 - 4) * i / 4
            f = at_shell(side, a + 3.2, -3.85, -0.02)
            p.slab("Hardware", f, [(-0.55, -0.55), (0.05, -0.55), (0.55, 0.55), (-0.05, 0.55)], 0.14, 0.03)
    # flanges between the panels, bolted
    for deg in (-32.7, -0.7, 31.2):
        pipe(p, "Hardware", [surf(side, deg, z, -0.02) for z in (-4.8, -2, 0.5, 3, top_of(deg) - 0.1)], 0.3, 6, 3)
        for z in (-3.0, -0.8, 1.2, 4.0):
            f = at_shell(side, deg, z, 0.2)
            p.slab("Detail", f, box(-0.3, -0.3, 0.3, 0.3, 0.12), 0.18, 0.05)
            p.bolt(f, 0, 0, 0.16, 0.18)
    # the two hoops of the duct
    for z, r in ((-4.75, 0.42), (-2.3, 0.3)):
        pipe(p, "Hardware", arcline(side, -64, 64, z, -0.05), r, 8, 3)
        for i in range(9):
            p.bolt(at_shell(side, -54 + 13.5 * i, z, r - 0.1), 0, 0, 0, 0.19)
    pipe(p, "Hardware", arcline(side, -64, 64, lambda u: top_of(-64 + 128 * u), -0.2, 24), 0.36, 8, 3)
    # the nozzle ring of the gun runs up both edges of the slit, with brass nozzles that spray into it
    for e in (-1, 1):
        deg = 66 * e
        pts = [surf(side, deg, z, -0.1) for z in (-4.9, -2.5, 0.0, 2.5, top_of(63) - 0.1)]
        pipe(p, "Detail", pts, 0.36, 10, 4)
        p.ball("Hardware", pts[-1], 0.46, 12)
        for i, z in enumerate((-3.6, -2.0, -0.4, 1.2, 2.8, 4.1)):
            base = surf(side, deg, z, -0.1)
            aim = (Vector((0, e * 2.0, z + 0.3)) - base).normalized()
            p.turned("Hardware", base - aim * 0.1, base + aim * 0.42, [(0, 0.46), (0.3, 0.46), (0.4, 0.38), (1, 0.36)], 6)
            p.turned("Gold", base + aim * 0.38, base + aim * 1.05, [(0, 0.27), (0.45, 0.3), (0.5, 0.2), (1, 0.13)], 10)
        for z in (-3.0, 0.4, 3.4):
            p.turned(
                "Gold", surf(side, deg, z - 0.14, -0.1), surf(side, deg, z + 0.14, -0.1), [(0, 0.4), (0.3, 0.5), (0.7, 0.5), (1, 0.4)], 12
            )
    # the control box on the flank: two gauges, a lever, a rating plate, a cable down to the foot
    f = at_shell(side, -16, 0.35, 0.0)
    p.slab("Hardware", f, box(-1.45, -1.55, 1.45, 1.55, 0.3), 0.62, 0.14)
    p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.6)), box(-1.25, -1.35, 1.25, 1.35, 0.24), 0.14, 0.05)
    for x in (-0.6, 0.6):
        gauge(p, f @ Matrix.Translation((x, 0.66, 0.72)), 0.5, "Gold", "Foam", 0.6 + x)
    label(p, f @ Matrix.Translation((0, -0.62, 0.78)), 1.9, 0.95, "Detail", 3, 5)
    boltring(p, f @ Vector((0, 0, 0.72)), f.to_3x3() @ Vector(X), f.to_3x3() @ Vector(Y), 1.55, 4, 0.14, TAU / 8)
    braid(p, [f @ Vector((0.5, -1.5, 0.3)), surf(side, -5, -2.6, 0.55), surf(side, -12, -4.5, 0.35)], 0.17, "Gold", "Hardware")
    # louvres that let the motor breathe
    for deg, z in ((15, 0.3), (46, 0.3)):
        p.vent(at_shell(side, deg, z, 0.14), 1.9, 2.2, 5)
    # anemometer and beacon on top of the duct
    foot = surf(side, -8, top_of(-8), -0.3)
    top = foot + Vector((0, 0, 0.55))
    p.turned("Hardware", foot - Vector((0, 0, 0.2)), top, [(0, 0.45), (0.3, 0.45), (0.4, 0.17), (1, 0.14)], 10)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        e = Vector((math.cos(a), math.sin(a), 0))
        tip = top + e * 0.9
        pipe(p, "Detail", [top, tip], 0.07, 6, 1)
        t = Vector((-e.y, e.x, 0))
        p.turned("Secondary", tip - t * 0.25, tip + t * 0.28, [(0, 0.05), (0.3, 0.24), (1, 0.34)], 14)
    p.ball("Detail", top, 0.2, 10)
    lamp = surf(side, 26, top_of(26) - 0.1, -0.2)
    p.turned("Hardware", lamp, lamp + Vector((0, 0, 0.4)), [(0, 0.48), (1, 0.4)], 12)
    p.turned("Glow", lamp + Vector((0, 0, 0.38)), lamp + Vector((0, 0, 0.9)), [(0, 0.3), (0.6, 0.28), (1, 0.08)], 12)
    for i in range(4):
        a = TAU * i / 4
        e = Vector((math.cos(a), math.sin(a), 0)) * 0.36
        pipe(p, "Detail", [lamp + e + Vector((0, 0, 0.35)), lamp + e * 0.7 + Vector((0, 0, 0.9)), lamp + Vector((0, 0, 1.0))], 0.06, 5, 2)
    # snow that has settled on the duct: on the rim and on the hoop
    for k, (a, b_) in enumerate(((-60, -30), (4, 22), (38, 62))):
        snowcap(p, side, a, b_, lambda u, a=a, b_=b_: top_of(a + (b_ - a) * u) + 0.05, -0.25, 0.6, k + 30)
    snowcap(p, side, -61, -26, lambda u: -4.45, -0.05, 0.5, 40)
    for deg, long in ((-52, 1.2), (-44, 0.8), (10, 0.9), (48, 1.3), (55, 0.8)):
        icicle(p, surf(side, deg, top_of(deg) - 0.2, 0.3), long, 0.2)
    # inside: dark lining, ribs and rails
    for k, (a0, a1) in enumerate(PANELS):
        wall(p, "Hardware", side, a0 + 1, a1 - 1, lambda u: -4.4, lambda u, a0=a0, a1=a1: top_of(a0 + (a1 - a0) * u) - 0.5, -0.55, 0.2)
    for z in (-1.4, 1.2, 3.6):
        pipe(p, "Detail", arcline(side, -56, 56, z, -0.75), 0.15, 6, 3)


def snowcap(q, side, a0, a1, edge, lift, thick, seed=0, n=18):
    """Snow that lies on an upper edge: a soft round roll with a few heaps in it, sagging over the edge."""
    rings = []
    for i in range(n + 1):
        u = i / n
        deg, z = a0 + (a1 - a0) * u, edge(u)
        k = max(0.1, math.sin(math.pi * (0.04 + 0.92 * u)) ** 0.35)
        heap = 1 + 0.45 * noise.noise(Vector((u * 3.7, seed * 1.3, 0.5))) * 2
        deep, high = (thick / 2 + 0.25) * k * heap, 0.55 * k * heap
        section = [(math.cos(TAU * j / 14), math.sin(TAU * j / 14)) for j in range(14)]
        rings.append([tuple(surf(side, deg, z + high * (y if y > 0 else 0.75 * y) + 0.1, lift + 0.1 + deep * x)) for x, y in section])
    q.loft("Foam", FLAT, rings)


def icicle(q, at, long, r):
    """A short, blunt icicle."""
    at = Vector(at)
    profile = [(0, r), (0.12, r * 1.15), (0.3, r * 0.72), (0.55, r * 0.66), (0.86, r * 0.38), (1, r * 0.18)]
    q.turned("Accent", at, at - Vector((0, 0, long)), profile, 12)


class Slab:
    """One block of glacier ice on a shell: a thick pale rim around old ice that gets darker the deeper it lies."""

    def __init__(self, side, a0, a1, low, high, lift, thick, seed):
        self.side, self.a0, self.a1, self.low, self.high = side, a0, a1, low, high
        self.lift, self.thick, self.d = lift, thick, random.Random(seed)
        # the outline of a broken block: corners knocked off, no edge quite straight
        corners = (
            (0.0, 0.07), (0.17, 0.0), (0.55, 0.03), (0.86, 0.0), (1.0, 0.1), (0.95, 0.4), (1.0, 0.68),
            (0.95, 0.93), (0.8, 1.0), (0.52, 0.93), (0.25, 1.0), (0.05, 0.9), (0.04, 0.62), (0.0, 0.35),
        )  # fmt: skip
        corners = [(u + self.d.uniform(-0.025, 0.025), v + self.d.uniform(-0.02, 0.02)) for u, v in corners]
        self.outline = []
        for i, (u, v) in enumerate(corners):
            u1, v1 = corners[(i + 1) % len(corners)]
            self.outline += [(u + (u1 - u) * j / 2, v + (v1 - v) * j / 2) for j in range(2)]
        self.wide = [self.d.uniform(0.5, 1.55) for _ in self.outline]

    def at(self, u, v, lift):
        deg = self.a0 + (self.a1 - self.a0) * u
        w = min(1.0, max(0.0, u))
        z = self.low(w) + (self.high(w) - self.low(w)) * v
        return surf(self.side, deg, z, self.lift + lift)

    def loop(self, f, lift, rough=0.0):
        made = []
        for (u, v), wide in zip(self.outline, self.wide, strict=True):
            g = 1 - (1 - f) * wide if f < 0.9 else f  # the rim is broad in one place and thin in the next
            made.append(tuple(self.at(0.5 + (u - 0.5) * g, 0.5 + (v - 0.5) * g, lift + self.d.uniform(-rough, rough))))
        return made

    def solid(self, q, ch, steps):
        rings = [self.loop(*step) for step in steps]
        q.loft(ch, FLAT, rings + rings[:1], caps=False)

    def build(self, q, layers=True):
        t = self.thick / 2
        # the pale rim, broad and rounded, then the walls that step down into the block
        rim = [(0.97, -t), (1.03, -t * 0.2), (1.02, t * 0.7), (0.95, t + 0.12, 0.09), (0.86, t + 0.06, 0.09), (0.78, 0.14), (0.78, -t)]
        self.solid(q, "Accent", rim)
        self.solid(q, "Primary", [(0.81, 0.24), (0.66, 0.1, 0.12), (0.52, 0.02, 0.1), (0.52, -0.35), (0.81, -0.35)])
        self.solid(q, "Void", [(0.54, 0.04), (0.3, -0.08, 0.08), (0.03, -0.04), (0.03, -0.4), (0.54, -0.4)])
        self.solid(q, "Void", [(0.8, -t), (0.03, -t), (0.03, -0.4), (0.8, -0.4)])
        d = self.d
        if layers:  # the years of snow in it, as wavy ledges
            for k, v0 in enumerate((0.23, 0.45, 0.7)):
                v0 += d.uniform(-0.04, 0.04)
                tilt, phase = d.uniform(-0.09, 0.09), d.uniform(0, 6)
                rings = []
                for i in range(13):
                    u = 0.11 + 0.78 * i / 12
                    v = v0 + tilt * (u - 0.5) + 0.025 * math.sin(u * 9 + phase)
                    big = 0.2 + 0.8 * math.sin(math.pi * i / 12)
                    section = ((-0.022, -0.1), (-0.016, 0.28 * big + 0.1), (0.014, 0.48 * big + 0.1), (0.06, -0.1))
                    rings.append([tuple(self.at(u, v + dv * big, lift)) for dv, lift in section])
                q.loft("Accent" if k == 2 else "Primary", FLAT, rings)
        # air that was trapped in it, rising in strings
        for _ in range(3):
            u, v = d.uniform(0.25, 0.75), d.uniform(0.1, 0.55)
            for i in range(5):
                r = 0.24 - 0.035 * i + d.uniform(-0.02, 0.02)
                q.ball("Accent", self.at(u + d.uniform(-0.06, 0.06), v + 0.075 * i, 0.1), r, 8)
        # cracks that run in from the rim
        for u, v, du, dv in ((0.1, 0.85, 0.075, -0.07), (0.92, 0.55, -0.085, -0.045)):
            pts = [self.at(u, v, t * 0.6)]
            for i in range(1, 6):
                pts.append(self.at(u + du * i + d.uniform(-0.035, 0.035), v + dv * i + d.uniform(-0.03, 0.03), 0.3 - 0.02 * i))
            pipe(q, "Accent", pts, lambda x: 0.085 * (1 - x) + 0.02, 4, 1)


def ice(p, q, side=-1):
    # five great blocks of ice where the slats were, at different depths, with cracks between
    slabs = (
        (-65, -31, lambda u: -4.9 + 0.3 * u, lambda u: 2.6 + 1.9 * u + 0.4 * math.sin(u * 9), -0.12, 1.45),
        (-28, 9, lambda u: -5.1, lambda u: 6.2 - 1.0 * u, -0.6, 1.7),
        (12, 41, lambda u: -5.0 + 0.2 * u, lambda u: 1.8 + 0.4 * u, -0.2, 1.5),
        (13, 38, lambda u: 2.4 + 0.6 * u, lambda u: 4.4 + 1.1 * math.sin(math.pi * u) ** 0.7 - 1.3 * u, -0.45, 1.3),
        (43, 58, lambda u: -4.8, lambda u: 2.4 - 1.4 * u, -0.55, 1.4),
    )
    made = []
    for k, (a0, a1, lo, hi, lift, thick) in enumerate(slabs):
        slab = Slab(side, a0, a1, lo, hi, lift, thick, k + 3)
        made.append(slab)
        slab.build(q, layers=hi(0.5) - lo(0.5) > 4)
        snowcap(p, side, a0 + 1, a1 - 1, lambda u, hi=hi: hi(u) - 0.12, lift, thick, k + 1)
        d = random.Random(k + 40)
        for u in ((0.22, 0.36, 0.71), (0.6, 0.8), (0.3,), (0.18, 0.55, 0.68), (0.5,))[k]:
            icicle(q, slab.at(u, 0.97, thick / 2 + 0.3), d.uniform(0.8, 1.7), d.uniform(0.2, 0.3))
    # where the big block has broken open, the orange duct is still frozen inside it, with a hose
    big = made[1]
    broken = [(0.3, 0.13), (0.5, 0.09), (0.74, 0.15), (0.68, 0.24), (0.76, 0.31), (0.55, 0.36), (0.47, 0.3), (0.28, 0.33), (0.35, 0.23)]
    for ch, lift, grow in (("Hardware", 0.34, 1.12), ("Secondary", 0.56, 1.0)):
        rings = [[tuple(big.at(0.51 + (u - 0.51) * grow, 0.22 + (v - 0.22) * grow, z)) for u, v in broken] for z in (-0.1, lift)]
        p.loft(ch, FLAT, rings)
    for u, v in ((0.36, 0.17), (0.66, 0.18), (0.66, 0.3), (0.37, 0.28)):
        p.ball("Detail", big.at(u, v, 0.6), 0.17, 8)
    pipe(p, "Foam", [big.at(u, 0.245, 0.6) for u in (0.33, 0.5, 0.7)], 0.16, 6, 2)
    braid(p, [big.at(0.45, 0.15, 0.4), big.at(0.34, 0.06, 1.25), big.at(0.7, 0.03, 0.7)], 0.2, "Gold", "Hardware")
    # an orange strap of the duct sticks out of the first block
    strap = ((0.95, 0.2, -0.1), (0.68, 0.24, 0.85), (0.36, 0.17, 0.8), (0.12, 0.22, 0.1))
    pipe(p, "Secondary", [made[0].at(u, v, lift) for u, v, lift in strap], 0.24, 8, 4)
    # cold light shines out of the cracks between the slabs
    for deg, z0, z1, lift in ((-29.5, -3.8, 3.8, -0.35), (10.5, -3.4, 4.6, -0.3), (42, -3.4, 2.6, -0.35)):
        pipe(
            p,
            "Glow",
            [surf(side, deg + (1.3 if i % 2 else -1.0), z0 + (z1 - z0) * i / 5, lift) for i in range(6)],
            lambda t: 0.06 + 0.26 * math.sin(math.pi * t),
            6,
            3,
        )
    pipe(
        p,
        "Glow",
        [surf(side, d, z, -0.45) for d, z in ((12, 2.25), (21, 2.6), (30, 2.95), (40, 3.5))],
        lambda t: 0.08 + 0.2 * math.sin(math.pi * t),
        6,
        2,
    )
    # this side had a nozzle ring too: it sticks out of the ice along the slit, frozen over
    for e, z_top in ((-1, 3.4), (1, 1.6)):
        deg = 66 * e
        pipe(p, "Detail", [surf(side, deg, z, -0.2) for z in (-4.9, -2.0, 0.8, z_top)], 0.32, 10, 4)
        p.ball("Hardware", surf(side, deg, z_top, -0.2), 0.42, 12)
        for i, z in enumerate((-3.6, -1.8, 0.0, 1.8) if e < 0 else (-3.6, -1.8, 0.0)):
            at_ = surf(side, deg, z, -0.2)
            aim = (Vector((0, e * 2.0, z + 0.3)) - at_).normalized()
            p.turned("Hardware", at_ - aim * 0.1, at_ + aim * 0.4, [(0, 0.44), (0.3, 0.44), (0.4, 0.36), (1, 0.34)], 6)
            p.turned("Gold", at_ + aim * 0.36, at_ + aim * 0.95, [(0, 0.26), (0.5, 0.28), (0.55, 0.18), (1, 0.12)], 10)
        for z, big in ((-4.3, 0.75), (0.9, 0.55)):
            blob(p, "Foam", surf(side, deg, z, -0.1), (big, big, big * 0.8), int(z * 7) + e)
    # the old control box shows where a slab has broken away
    f = at_shell(side, -48, 0.2, 0.55)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, -0.5)), box(-1.3, -1.3, 1.3, 1.3, 0.3), 1.05, 0.12)
    p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.53)), box(-1.1, -1.1, 1.1, 1.1, 0.22), 0.14, 0.05)
    gauge(p, f @ Matrix.Translation((0, 0.25, 0.64)), 0.6, "Gold", "Foam", 2.2)
    label(p, f @ Matrix.Translation((0, -0.7, 0.68)), 1.5, 0.55, "Detail", 2, 9)
    for x in (-0.85, 0.85):
        p.bolt(f, x, 0.85, 0.64, 0.17)
    blob(p, "Foam", f @ Vector((0, 1.35, 0.35)), (0.85, 0.95, 0.45), 9)
    # what is left of the machine: hoops, a bent orange flange on top and a corner of a panel at the foot
    for z in (-3.3, 1.0, 3.2):
        pipe(p, "Hardware", arcline(side, -62, 60, z, -1.15), 0.24, 8, 3)
        for deg in (-48, -6, 34):
            p.slab("Detail", at_shell(side, deg, z, -0.92), box(-0.3, -0.36, 0.3, 0.36, 0.1), 0.2, 0.05)
    wall(p, "Secondary", side, 28, 62, lambda u: -4.7, lambda u: -1.6 - 1.6 * u, 0.55, 0.34, 4, 4)
    pipe(p, "Hardware", arcline(side, 28, 62, lambda u: -1.6 - 1.6 * u, 0.62, 6), 0.18, 8, 2)
    for i in range(3):
        p.bolt(at_shell(side, 35 + 9 * i, -3.9, 0.73), 0, 0, 0, 0.22)
    pipe(p, "Secondary", [surf(side, d, z, 0.3) for d, z in ((-64, 1.6), (-54, 3.6), (-42, 4.7), (-33, 6.1))], 0.3, 8, 4)
    pipe(p, "Hardware", [surf(side, d, z, 0.65) for d, z in ((-58, -1.2), (-40, -2.3), (-20, -1.9), (-2, -3.0))], 0.22, 8, 5)
    for d, z in ((-58, -1.2), (-2, -3.0)):
        p.ball("Gold", surf(side, d, z, 0.65), 0.38, 10)


def base(p):
    # a sled: a steel deck on two runners with turned-up ends
    octo = lambda w, h, c: [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]
    p.slab("Hardware", frame((0, 0, -6.15), X, Y), octo(5.6, 5.2, 1.7), 0.6, 0.18)
    p.slab("Detail", frame((0, 0, -5.62), X, Y), octo(4.9, 4.5, 1.5), 0.3, 0.1)
    for s in (1, -1):
        run = [(s * 4.1, y, z) for y, z in ((-6.6, -5.35), (-5.9, -6.45), (-4.4, -6.7), (4.4, -6.7), (5.9, -6.45), (6.6, -5.35))]
        pipe(p, "Secondary", run, 0.3, 8, 5)
        p.ball("Hardware", run[0], 0.36, 10)
        p.ball("Hardware", run[-1], 0.36, 10)
        for y in (-3.8, 0, 3.8):
            p.turned("Hardware", (s * 4.1, y, -6.6), (s * 4.1, y, -6.05), [(0, 0.45), (0.3, 0.3), (0.7, 0.3), (1, 0.5)], 8)
        for y in (-3.4, -1.1, 1.1, 3.4):
            p.bolt(face((s * 5.62, y, -5.85), (0, s, 0), Z, (s, 0, 0)), 0, 0, 0, 0.2)
    for y in (-5.05, 5.05):
        stripes(p, face((0, y * 1.035, -5.86), X, Z, (0, 1 if y > 0 else -1, 0)), 5.0, 0.5, 8, "Secondary", "Hardware")
    # the fan motor and compressor under the chamber, with its floodlight ring that shines up into the snow
    z_ = lambda ch, prof, n=40: p.turned(ch, (0, 0, -5.4), (0, 0, 0), [((z + 5.4) / 5.4, r) for z, r in prof], n)
    z_("Hardware", [(-5.4, 2.7), (-5.0, 2.75), (-4.85, 2.35), (-3.9, 2.3), (-3.75, 2.65), (-3.45, 2.6), (-3.3, 2.1)])
    for i in range(20):
        a = TAU * i / 20
        e = Vector((math.cos(a), math.sin(a), 0))
        p.slab("Detail", face(e * 2.3 + Vector((0, 0, -4.38)), (-e.y, e.x, 0), Z, e), box(-0.14, -0.45, 0.14, 0.45, 0.06), 0.22, 0.05)
    p.turned("Glow", (0, 0, -3.34), (0, 0, -3.18), [(0, 1.75), (1, 1.65)], 32)
    p.loop("Detail", [(math.cos(TAU * i / 40) * 1.95, math.sin(TAU * i / 40) * 1.95, -3.1) for i in range(40)], 0.18, 8)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        e = Vector((math.cos(a), math.sin(a), 0))
        pipe(p, "Hardware", [e * 1.95 + Vector((0, 0, -3.1)), e * 0.55 + Vector((0, 0, -2.95))], 0.09, 6, 1)
        p.turned("Gold", e * 2.45 + Vector((0, 0, -3.5)), e * 2.45 + Vector((0, 0, -2.9)), [(0, 0.3), (0.5, 0.27), (1, 0.1)], 10)
    for s in (1, -1):  # hoses from the compressor to the nozzle ring and into the ice
        for t in (-1, 1):
            braid(p, [(s * 1.7, t * 1.75, -4.4), (s * 2.6, t * 3.8, -5.0), (s * 2.55, t * 5.2, -4.7)], 0.2, "Gold", "Hardware")
    # the blizzard has drifted against it: heaps of packed snow on the deck, deepest on the ice side
    for k, (at, size) in enumerate(
        (
            ((-4.0, 2.6, -5.35), (1.7, 2.0, 0.85)),
            ((-4.3, -1.0, -5.3), (1.5, 2.4, 1.15)),
            ((-3.2, -3.6, -5.45), (2.0, 1.5, 0.7)),
            ((-1.5, -4.0, -5.5), (1.4, 1.1, 0.5)),
            ((3.6, -3.4, -5.45), (1.5, 1.4, 0.55)),
            ((-2.6, 3.9, -5.5), (1.3, 1.2, 0.55)),
        )
    ):
        blob(p, "Foam", at, size, k)
    d = random.Random(5)
    for _ in range(9):
        a = d.uniform(0, TAU)
        p.boulder("Accent", (math.cos(a) * d.uniform(3.6, 5.0), math.sin(a) * d.uniform(3.4, 4.4), -5.3), (d.uniform(0.25, 0.55),) * 3)


def pole(q):
    """The marker pole of the station's flag line: orange and white, with its flag."""
    z = -3.2
    for i in range(9):
        h = 1.0
        q.turned("Foam" if i % 2 else "Secondary", (0, 0, z), (0, 0, z + h), [(0, 0.34), (0.06, 0.42), (0.94, 0.42), (1, 0.34)], 14)
        z += h
    q.turned("Hardware", (0, 0, -3.35), (0, 0, -2.85), [(0, 0.85), (0.5, 0.75), (1, 0.48)], 14)
    q.ball("Gold", (0, 0, 6.05), 0.45, 14)
    flag = [(0.3, 4.15), (1.5, 4.3), (2.75, 4.05), (2.35, 4.75), (2.85, 5.55), (1.5, 5.4), (0.3, 5.65)]
    q.slab("Red", frame((0, 0.06, 0), X, Z), flag, 0.12, 0.03)
    for y in (-0.09, 0.09):
        q.slab("Foam", frame((0, y, 0), X, Z), [(0.45, 4.72), (1.9, 4.75), (1.9, 5.05), (0.45, 5.08)], 0.04, 0.01)


def build():
    b = Remake("ColossusCloak", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    base(p)
    steel(p)
    ice(p, b.node("ice", soft=0))
    pole(b.node("pole", (0, 0, 0)))
    b.shine = dict(
        Primary=(0.25, 0.14),
        Accent=(0.15, 0.12),
        Void=(0.3, 0.2),
        Secondary=(0.45, 0.36),
        Red=(0.2, 0.5),
        Foam=(0.0, 0.82),
        Hardware=(0.7, 0.45),
        Detail=(0.9, 0.34),
        Gold=(0.95, 0.3),
    )
    return b
