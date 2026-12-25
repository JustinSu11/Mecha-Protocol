"""Paint Can: a scrapyard bazooka with a cast barrel that steps thinner between fat hoops, a knob at the back, a swollen mouth
black with soot and two fat grenades strapped into a scrap trough.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, junk_look, strap, torn

GRADE = "Junk"
MUZZLE = (0, 13.9, -0.6)
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a"}
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9000


def E(deg):
    a = math.radians(deg)
    return V((math.cos(a), 0, math.sin(a)))


class Gun:
    """The pieces that the three junk launchers share. z is the height of the bore."""

    def __init__(self, name, z):
        self.b = Remake(name, (14, 28, 14), PAINTS, MESHES)
        junk_look(self.b)
        self.p = self.b.main
        self.p.bevel = 0
        self.k = self.b.node("keep", soft=0)
        self.z = z

    def at(self, deg, y, r):
        return V((0, y, self.z)) + E(deg) * r

    def face_at(self, deg, y, r):
        """A frame on the tube: u goes around, v along y."""
        n = E(deg)
        return face(self.at(deg, y, r), V((-n.z, 0, n.x)), (0, 1, 0), n)

    def lathe(self, ch, prof, sides=16, x=0.0, z=None, q=None):
        z = self.z if z is None else z
        rings = [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof]
        (q or self.k).loft(ch, FLAT, rings)

    def ring(self, ch, prof, sides=16, q=None):
        """A closed thick ring: its cross section as (y, r) points."""
        tube(q or self.k, ch, prof, sides, Matrix.Translation((0, 0, self.z)))

    def hoop(self, ch, y0, y1, r, ri, c=0.25, sides=16):
        self.ring(ch, [(y0, ri), (y0, r - c), (y0 + c, r), (y1, r - c * 0.3), (y1, ri)], sides)

    def sheet(self, ch, a0, a1, y0, y1, r, seed, holes=(), r1=None, th=0.34, jag=0.34, cell=1.45, fine=0.85):
        """A torn sheet bent round the tube, from the angle a0 to a1."""
        r1 = r if r1 is None else r1

        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            rr = r + (r1 - r) * v + 0.05 * math.sin(u * 8 + v * 7)
            return (math.cos(a) * rr, y0 + (y1 - y0) * v, self.z + math.sin(a) * rr)

        if holes:  # finer cells, so that a hole gets a ragged rim and doesn't look like a window
            cell = fine
            holes = [(u, v, hr * 1.15) for u, v, hr in holes]
        nu = max(3, round(math.radians(a1 - a0) * r / cell))
        nv = max(2, round((y1 - y0) / cell))
        torn(self.p, ch, P, nu, nv, th, holes=holes, jag=jag, seed=seed)

    def bolt(self, at, n, r=0.34, ch="Detail"):
        a, n = V(at), V(n).normalized()
        spun(self.p, ch, a - n * 0.12, a + n * 0.28, [(0, r), (1, r * 0.72)], 6 if r > 0.36 else 5)

    def rivets(self, y, r, angles, size=0.34):
        for a in angles:
            self.bolt(self.at(a, y, r), E(a), size)

    def weld(self, pts, r=0.2, ch="Detail"):
        pipe(self.p, ch, pts, lambda t: r * (1 + 0.3 * math.sin(t * 90)), 4, 1)

    def seam(self, y, r, a0, a1, rr=0.22):
        n = max(3, int((a1 - a0) / 27))
        self.weld([self.at(a0 + (a1 - a0) * i / n, y + 0.14 * math.sin(i * 2.3), r) for i in range(n + 1)], rr)

    def wire(self, y0, y1, r, turns, rr=0.17):
        a, b = V((0, y0, self.z)), V((0, y1, self.z))
        coil(self.k, "Detail", a, b, r, turns, rr, 4, 12)
        self.k.bent("Detail", [self.at(20, y1, r), self.at(34, y1 + 0.3, r + 0.55), self.at(52, y1 + 0.5, r + 0.6)], [0.32] * 3, 0.32, (0, 1, 0))

    def arc(self, ch, sect, a0=0, a1=360, n=16, jit=0.0, seed=1, out=None, q=None):
        """A ring, or a piece of one from a0 to a1: its cross section as (y, r) points. The points farthest out are dented by
        up to jit studs, and out(angle) takes a bite of that many studs."""
        d = random.Random(seed)
        top = max(r for _, r in sect)
        closed = a1 - a0 >= 360
        rows = []
        for i in range(n if closed else n + 1):
            a = a0 + (a1 - a0) * i / n
            dent = d.uniform(0, jit) + (out(a % 360) if out else 0)
            rows.append([self.at(a, y, r - (dent if r > top - 0.6 else 0)) for y, r in sect])
        bm = (q or self.k).mesh[ch]
        made = [[bm.verts.new(v) for v in row] for row in rows]
        m = len(sect)
        for i in range(n):
            lo, hi = made[i], made[(i + 1) % len(made)]
            for j in range(m):
                bm.faces.new((lo[j], hi[j], hi[(j + 1) % m], lo[(j + 1) % m]))
        if not closed:
            bm.faces.new(made[0])
            bm.faces.new(list(reversed(made[-1])))

    def shell(self, ch, a0, a1, prof, seed, holes=(), th=0.34, jag=0.34, cell=1.3):
        """A torn sheet from angle a0 to a1 that follows the (y, r) points of a profile."""

        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            t = min(max(v, 0), 0.9999) * (len(prof) - 1)
            i = int(t)
            (ya, ra), (yb, rb) = prof[i], prof[i + 1]
            s = t - i + (v - min(max(v, 0), 0.9999)) * (len(prof) - 1)
            r = ra + (rb - ra) * s
            return (math.cos(a) * r, ya + (yb - ya) * s, self.z + math.sin(a) * r)

        rr = max(r for _, r in prof)
        if holes:
            cell = 0.85
        nu = max(3, round(math.radians(a1 - a0) * rr / cell))
        nv = max(2, round((prof[-1][0] - prof[0][0]) / cell))
        torn(self.p, ch, P, nu, nv, th, holes=holes, jag=jag, seed=seed)

    def patch(self, ch, deg, y, r, w, h, turn=0.2, seed=3):
        """A crooked welded patch with fat rivets on three corners."""
        f = self.face_at(deg, y, r) @ Matrix.Rotation(turn, 4, "Z")
        d = random.Random(seed)
        pts = [(sx * w / 2 * d.uniform(0.82, 1.05), sy * h / 2 * d.uniform(0.82, 1.05)) for sx, sy in ((-1, -1), (0.1, -1.1), (1, -1), (1.1, 0.2), (1, 1), (-1, 1))]
        self.p.slab(ch, f, pts, 0.3, 0.09)
        n = f.to_3x3() @ V((0, 0, 1))
        for x, z in ((-0.62, -0.62), (0.62, -0.62), (0.62, 0.62)):
            self.bolt(f @ V((x * w / 2, z * h / 2, 0.3)), n)
        self.weld([f @ V((-w / 2 * 0.95, t * h / 2, 0.22)) for t in (-0.75, 0, 0.8)], 0.17)

    def bearing(self, saddle_r, cap="Accent"):
        """The round black bearing in the middle of both sides, on a bent scrap saddle."""
        p, k = self.p, self.k
        for s in (1, -1):
            f = face((s * (saddle_r - 0.45), 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
            p.slab("Secondary" if s > 0 else "Primary", f, [(-3.2, -2.5), (-2.2, -3.1), (2.6, -2.9), (3.3, -1.8), (3.0, 2.8), (-2.7, 3.1), (-3.3, 1.9)], 0.9, 0.2)
            spun(k, "Hardware", (s * saddle_r, 0, 0), (s * 6.75, 0, 0), [(0, 2.75), (0.35, 2.75), (0.42, 2.3), (0.62, 2.3), (0.69, 2.7), (0.93, 2.7), (1, 2.4)], 16)
            spun(k, "Detail", (s * 6.6, 0, 0), (s * 6.93, 0, 0), [(0, 2.0), (1, 1.85), (1, 1.4), (0, 1.3), (0, 2.0)], 16)
            spun(k, cap, (s * 6.6, 0, 0), (s * 7.0, 0, 0), [(0, 1.0), (0.7, 1.0), (1, 0.75)], 6)
            for y, z in ((-2.45, -2.15), (2.5, -2.05), (-2.45, 2.25), (2.35, 2.25)):
                self.bolt((s * (saddle_r + 0.45), y, z), (s, 0, 0))

    def grenade(self, a, b, r, body="Accent", nose="Secondary", band=True):
        """A fat grenade from its base a to its tip b: a dull case, a painted body, a band and a blunt nose."""
        a, b = V(a), V(b)
        f, long = along(a, b), (b - a).length
        skin = (
            ("Detail", ((0, 0.86), (0.2, 1.04), (0.22, 0.95))),
            (body, ((0.22, 0.95), (0.58, 0.95))),
            ("Hardware", ((0.58, 0.95), (0.6, 1.03), (0.66, 0.96)) if band else ((0.58, 0.95), (0.66, 0.96))),
            (nose, ((0.66, 0.96), (0.85, 0.7), (1, 0.16))),
        )
        for i, (ch, prof) in enumerate(skin):
            rings = [[(math.cos(TAU * j / 14) * r * rr, math.sin(TAU * j / 14) * r * rr, t * long) for j in range(14)] for t, rr in prof]
            bm = self.k.mesh[ch]
            made = [[bm.verts.new(f @ V(v)) for v in row] for row in rings]
            for low, high in zip(made, made[1:]):
                for j in range(14):
                    bm.faces.new((low[j], low[(j + 1) % 14], high[(j + 1) % 14], high[j]))
            if i == 0:
                bm.faces.new(list(reversed(made[0])))
            if i == len(skin) - 1:
                bm.faces.new(made[-1])

    def clamp(self, y, r, x, z, w=0.7, ch="Hardware"):
        """A collar round a pipe that runs along y, at (x, z)."""
        self.lathe(ch, [(y - w / 2, r * 0.8), (y - w / 2 + 0.12, r), (y + w / 2 - 0.12, r), (y + w / 2, r * 0.8)], 10, x, z, self.p)


def build():
    g = Gun("JunkLauncher", -0.6)
    p, k, z = g.p, g.k, g.z

    # ---- the dark core behind the sheets, open and deep at the mouth
    g.lathe("Hardware", [(-10.6, 3.2), (-9.8, 3.55), (-4.0, 3.55), (-3.6, 3.1), (2.6, 2.9), (3.1, 3.5), (5.9, 3.5), (6.4, 2.2)], 16)

    # ---- the breech: the fat cast end in rust sheets, one plate gone
    g.sheet("Primary", 8, 100, -9.9, -4.3, 3.98, 11, holes=[(0.6, 0.55, 0.13)])
    g.sheet("Primary", 108, 196, -9.9, -4.3, 3.98, 12)
    g.sheet("Primary", 282, 360, -9.9, -4.3, 3.98, 13)
    for i in range(4):  # the innards where the plate is gone
        y = -8.9 + i * 1.3
        g.ring("Detail" if i % 2 else "Accent", [(y, 3.3), (y, 3.95), (y + 0.55, 3.95), (y + 0.55, 3.3)], 14, p)
    spun(p, "Secondary", g.at(238, -9.9, 3.9), g.at(238, -4.0, 3.9), [(0, 0.45), (0.1, 0.6), (0.9, 0.6), (1, 0.45)], 8)
    for y in (-8.6, -5.6):
        spun(p, "Hardware", g.at(238, y, 3.9), g.at(238, y + 0.7, 3.9), ring(0.5, 0.85, 0.7, 0.14), 8)
    g.patch("Accent", 40, -6.4, 4.1, 2.8, 2.6, 0.22, 4)
    g.patch("Secondary", 150, -7.6, 4.1, 3.0, 2.5, -0.18, 5)
    g.patch("Secondary", 325, -6.6, 4.1, 2.4, 2.8, 0.3, 6)
    g.rivets(-9.1, 4.15, (20, 65, 120, 180, 295, 350))

    # ---- hoops: the steps of the cast barrel
    g.hoop("Hardware", -10.8, -9.5, 4.55, 3.2)
    g.hoop("Accent", -4.5, -3.3, 4.45, 3.0)
    g.hoop("Hardware", 1.9, 3.1, 4.4, 2.7)
    g.hoop("Accent", 6.3, 7.4, 4.45, 2.6)
    g.rivets(-10.15, 4.5, range(0, 360, 60))
    g.rivets(-3.9, 4.4, range(22, 360, 60))
    g.rivets(2.5, 4.35, range(45, 360, 90))

    # ---- the middle that carries the bearings, and the thinner front
    g.sheet("Secondary", 25, 155, -3.3, 2.0, 3.45, 21)
    g.sheet("Secondary", 208, 335, -3.3, 2.0, 3.45, 22, holes=[(0.3, 0.5, 0.14)])
    g.seam(-2.9, 3.7, 40, 140)
    g.sheet("Primary", 4, 118, 3.1, 6.3, 3.95, 31)
    g.sheet("Primary", 128, 246, 3.1, 6.3, 3.95, 32, holes=[(0.45, 0.5, 0.15)])
    g.sheet("Accent", 256, 352, 3.2, 6.2, 3.95, 33)
    g.wire(3.6, 4.7, 4.15, 2)
    g.patch("Secondary", 90, 4.9, 4.15, 2.4, 2.2, -0.25, 7)

    # ---- the thin neck, then the swollen mouth: black with soot, dented and chipped at the rim
    g.arc("Hardware", [(7.2, 2.6), (7.2, 3.35), (10.5, 3.35), (10.5, 2.6)], n=16)
    chips = lambda a: 0.45 if 62 < a < 70 or 290 < a < 315 else 0
    mouth = [(10.3, 3.0), (10.5, 3.7), (11.5, 4.0), (13.0, 3.98), (13.9, 3.7), (13.9, 3.0), (13.2, 2.75), (6.3, 2.45), (6.3, 2.6)]
    g.arc("Hardware", mouth, n=16, jit=0.22, seed=5, out=chips)
    # a chipped iron rim, in two pieces
    for i, (a0, a1) in enumerate(((35, 170), (195, 285), (320, 372))):
        g.arc("Detail", [(13.45, 3.15), (13.5, 3.7), (13.98, 3.6), (13.98, 3.2)], a0, a1, max(3, (a1 - a0) // 22), 0.14, 7 + i)
    # torn collar sheets round the mouth, one piece missing
    for ch, a0, a1, y0, y1, lift, seed, holes in (
        ("Primary", 330, 446, 10.6, 13.6, 0.0, 91, ()),
        ("Accent", 78, 188, 10.9, 13.65, 0.16, 92, ((0.5, 0.55, 0.14),)),
        ("Secondary", 182, 290, 10.6, 13.55, 0.02, 93, ()),
    ):
        g.shell(ch, a0, a1, [(y0, 4.12 + lift), (11.6, 4.45 + lift), (y1, 4.36 + lift)], seed, holes, jag=0.24, cell=0.95)
        g.rivets(11.3, 4.55 + lift, (a0 + 22, a1 - 22), 0.38)
    for a in (83, 185):  # fat weld beads where they meet
        g.weld([g.at(a + 3 * math.sin(i * 2.1), 10.8 + i * 0.55, 4.82) for i in range(6)], 0.3)
    # one bent strap over them, and iron straps from the yellow hoop across the neck
    turn = (340, 23, 66, 111, 156, 201, 244, 284)
    g.k.bent("Detail", [g.at(a, 12.05 + 0.3 * math.sin(i * 1.7), 4.68 + 0.12 * (i % 2)) for i, a in enumerate(turn)], [0.8] * 8, 0.32, (0, 1, 0))
    g.bolt(g.at(284, 12.3, 4.85), E(284), 0.42, "Accent")
    for a in (105, 240, 355):
        g.k.bent("Detail", [g.at(a, 6.9, 4.5), g.at(a + 4, 8.2, 3.65), g.at(a + 6, 10.0, 3.6), g.at(a + 7, 11.2, 4.4)], [0.85] * 4, 0.32, E(a).cross(V((0, 1, 0))))
        g.bolt(g.at(a + 6, 9.6, 3.8), E(a + 6), 0.4, "Accent")
    g.wire(8.3, 9.3, 3.45, 2, 0.2)
    g.patch("Secondary", 60, 8.9, 3.45, 2.2, 2.2, 0.3, 24)
    g.patch("Primary", 180, 8.7, 3.45, 2.4, 2.2, -0.24, 25)

    # ---- the knob at the back
    g.lathe("Hardware", [(-13.95, 0.7), (-13.6, 1.45), (-13.0, 1.55), (-12.45, 1.0), (-11.9, 1.0), (-11.6, 2.3), (-10.7, 2.65)], 14)
    g.ring("Accent", [(-12.45, 0.9), (-12.45, 1.35), (-11.95, 1.35), (-11.95, 0.9)], 14)
    for a in (45, 135, 225, 315):
        p.bent("Secondary", [g.at(a, -12.0, 1.0), g.at(a, -11.55, 2.9), g.at(a, -10.6, 3.6)], [0.8, 0.9, 0.9], 0.45, V((0, 1, 0)).cross(E(a)))

    # ---- a gas bottle strapped under the barrel, its hose into the breech
    bz = z - 5.0
    g.lathe("Secondary", [(-8.4, 0.5), (-7.9, 1.15), (-7.4, 1.3), (-3.4, 1.3), (-2.9, 1.05), (-2.5, 0.5), (-1.9, 0.5)], 14, 0, bz)
    for y in (-7.0, -5.2, -3.7):
        g.clamp(y, 1.52, 0, bz, 0.55)
        p.slab("Hardware", frame((0, y, z - 4.0), (1, 0, 0), (0, 1, 0)), box(-0.55, -0.35, 0.55, 0.35, 0.1), 0.6, 0.1)
    g.lathe("Accent", [(-6.4, 1.38), (-5.9, 1.38)], 14, 0, bz, p)
    pipe(p, "Hardware", [(0, -2.0, bz), (0.6, -0.6, bz - 0.1), (1.8, 1.2, z - 4.2), (2.3, 2.5, z - 3.4)], 0.38, 6, 3)
    fitting(p, (0.6, -0.6, bz - 0.1), (0.6, 0.9, 0.2), 0.34, "Accent", "Detail")
    fitting(p, (2.25, 2.4, z - 3.5), (0.3, 0.6, 0.6), 0.34, "Detail", "Detail")

    # ---- two bent straps along the lower front
    for a in (228, 312):
        strap(p, [g.at(a, 0.4, 3.9), g.at(a, 3.0, 4.6), g.at(a + 4, 6.2, 4.55), g.at(a + 6, 8.8, 3.55)], 0.95, E(a).cross(V((0, 1, 0))), "Accent" if a < 270 else "Detail", 0.34)
        g.bolt(g.at(a, 3.0, 4.8), E(a))

    # a crooked hatch on the middle sheets, top and bottom
    g.patch("Accent", 90, 0.9, 3.65, 2.6, 1.7, 0.16, 8)
    g.patch("Primary", 270, -0.6, 3.65, 3.2, 2.8, -0.22, 9)

    g.bearing(4.0)

    # ---- the feed: two fat grenades in a scrap trough, strapped down, with a chute into the barrel
    gz = z + 5.55
    p.slab("Hardware", frame((0, -6.0, z + 3.4), (1, 0, 0), (0, 1, 0)), box(-1.6, -2.7, 1.6, 2.9, 0.4), 0.9, 0.2)
    p.slab("Secondary", frame((0, -6.0, z + 4.1), (1, 0, 0), (0, 1, 0)), [(-3.0, -3.0), (2.6, -3.2), (3.1, -0.6), (2.8, 3.0), (-2.7, 2.8), (-3.1, 0.4)], 0.45, 0.12)
    for x in (-1.45, 1.45):
        g.grenade((x, -9.3, gz), (x, -2.4, gz), 1.48, "Accent", "Primary")
    for y in (-8.1, -5.0):
        for s, ch in ((1, "Hardware"), (-1, "Hardware")):
            pts = [V((s * 3.0, y, z + 4.4)), V((s * 2.95, y, gz + 0.5)), V((s * 1.45, y, gz + 1.55)), V((0, y, gz + 0.9))]
            p.bent(ch, pts, [0.7] * 4, 0.34, (0, 1, 0))
            g.bolt((s * 3.1, y, z + 4.8), (s, 0, 0))
        g.bolt((0, y, gz + 1.0), (0, 0, 1), 0.42)
    # the fuse: a bent iron hook behind the grenades
    p.bent("Hardware", [V((0, -10.3, z + 4.2)), V((0, -11.0, z + 5.7)), V((0, -12.3, z + 6.2)), V((0, -12.7, z + 5.3))], [1.0, 0.8, 0.65, 0.4], 0.7, (1, 0, 0))
    spun(p, "Accent", g.at(90, -10.15, 4.0), g.at(90, -10.15, 5.2), [(0, 0.8), (0.6, 0.8), (1, 0.55)], 10)
    return g.b
