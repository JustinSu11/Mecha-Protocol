"""Party Popper: a street-built bazooka whose trumpet barrel opens in three cobalt steps, with one giant grenade deep in the
mouth, two more in a rack, coil-over dampers and polished side pipes.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V, look3

GRADE = "Street"
MUZZLE = (0, 13.9, 0)
# Cobalt, stripe white, heat-tinted bronze, dark machinery, chrome.
PAINTS = {"Primary": "#1f4fc4", "Secondary": "#eceef0", "Accent": "#a8743e", "Hardware": "#141519", "Detail": "#c2c8d0"}
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9500


def E(deg):
    a = math.radians(deg)
    return V(math.cos(a), 0, math.sin(a))


class Gun:
    """The clean low pieces that the three street launchers share. z is the height of the bore."""

    def __init__(self, name, z):
        self.b = Remake(name, (14, 28, 14), PAINTS, MESHES)
        look3(self.b)
        self.k = self.b.node("keep", soft=0)
        self.z = z

    def at(self, deg, y, r):
        return V(0, y, self.z) + E(deg) * r

    def face_at(self, deg, y, r):
        """A frame on the tube: u goes around, v along y."""
        n = E(deg)
        return face(self.at(deg, y, r), V(-n.z, 0, n.x), (0, 1, 0), n)

    # ---- round pieces along y

    def lathe(self, ch, prof, sides=16, x=0.0, z=None, turn=0.0):
        z = self.z if z is None else z
        self.k.loft(
            ch,
            FLAT,
            [[(x + math.cos(TAU * i / sides + turn) * r, y, z + math.sin(TAU * i / sides + turn) * r) for i in range(sides)] for y, r in prof],
        )

    def ring(self, ch, prof, sides=16, turn=0.0):
        """A closed thick ring: its cross section as (y, r) points."""
        rows = [[(math.cos(TAU * i / sides + turn) * r, y, self.z + math.sin(TAU * i / sides + turn) * r) for i in range(sides)] for y, r in prof]
        self.k.loft(ch, FLAT, rows + rows[:1], False)

    def skin(self, ch, prof, a0, a1, th=0.3, seg=4, lift=0.0):
        """A curved plate on the tube from angle a0 to a1, following the (y, r) points of a profile. r is its underside."""
        rings = []
        for y, r in prof:
            A = [a0 + (a1 - a0) * i / seg for i in range(seg + 1)]
            rings.append([self.at(a, y, r + lift + th) for a in A] + [self.at(a, y, r + lift) for a in reversed(A)])
        self.k.loft(ch, FLAT, rings)

    def twin(self, prof, mid, lift=0.24, wide=0.62, gap=0.34):
        """The twin white stripe along the tube."""
        r = sum(r for _, r in prof) / len(prof)
        w, g = math.degrees(wide / r), math.degrees(gap / r)
        for s in (1, -1):
            a, b = sorted((mid + s * g / 2, mid + s * (g / 2 + w)))
            self.skin("Secondary", prof, a, b, 0.18, 1, lift)

    def vband(self, y, r, deg=60, sides=12):
        """A chrome V-band clamp round the tube, with its T-bolt at the angle deg."""
        self.ring("Detail", [(y - 0.5, r - 0.25), (y - 0.3, r + 0.34), (y, r + 0.14), (y + 0.3, r + 0.34), (y + 0.5, r - 0.25)], sides)
        n = E(deg)
        t = V(-n.z, 0, n.x)
        c = self.at(deg, y, r + 0.55)
        for e in (-1, 1):
            spun(self.k, "Detail", c + t * e * 0.22, c + t * e * 0.62, [(0, 0.36), (1, 0.3)], 6)
        spun(self.k, "Accent", c - t * 0.85, c + t * 0.85, [(0, 0.17), (1, 0.17)], 6)

    # ---- small pieces

    def bolt(self, at, n, r=0.3, ch="Detail"):
        a, n = V(*at), V(*n).normalized()
        spun(self.k, ch, a - n * 0.1, a + n * 0.22, [(0, r), (1, r * 0.7)], 5)

    def bolts(self, y, r, angles, size=0.3, ch="Detail", n=None):
        for a in angles:
            self.bolt(self.at(a, y, r), n or E(a), size, ch)

    def collar(self, c, d, r, w=0.6, ch="Detail"):
        """A clamp round a pipe or a ram at c, which runs along d."""
        c, d = V(*c), V(*d).normalized()
        spun(self.k, ch, c - d * w / 2, c + d * w / 2, [(0, r), (1, r)], 6)

    def line(self, pts, r, ch="Detail", sides=6, smooth=3):
        return pipe(self.k, ch, pts, r, sides, smooth)

    def hose(self, pts, r=0.28, ends=("Accent", "Detail")):
        """A black hose with a hex fitting on both ends and a clamp in between."""
        P = self.line(pts, r, "Hardware", 6, 3)
        for a, b, ch in ((P[0], P[1], ends[0]), (P[-1], P[-2], ends[1])):
            d = (b - a).normalized()
            spun(self.k, ch, a - d * 0.1, a + d * 0.7, [(0, r * 1.7), (1, r * 1.7)], 6)
        for i in (len(P) // 2,):
            self.collar(P[i], P[i + 1] - P[i - 1], r * 1.5, 0.4)

    def tip(self, a, d, long, r):
        """The end of a polished pipe: chrome, a bronze heat tint, a rolled lip and a dark mouth."""
        a, d = V(*a), V(*d).normalized()
        e = a + d * long
        spun(self.k, "Detail", a, a + d * long * 0.45, [(0, r * 0.9), (1, r)], 10)
        spun(self.k, "Accent", a + d * long * 0.44, a + d * long * 0.8, [(0, r * 1.04), (1, r * 1.08)], 10)
        spun(self.k, "Detail", a + d * long * 0.78, e, [(0, r * 1.02), (0.5, r * 1.28), (0.9, r * 1.28), (1, r * 0.82), (0.6, r * 0.7)], 10)
        spun(self.k, "Hardware", e - d * 0.45, e + d * 0.06, [(0, r * 0.8), (1, r * 0.78)], 10)

    def coilover(self, a, b, R=0.66):
        """A damper: dark body, chrome rod, white spring, bronze collars and an eye at each end."""
        a, b = V(*a), V(*b)
        d = (b - a).normalized()
        long = (b - a).length
        spun(self.k, "Hardware", a, a + d * long * 0.55, [(0, R * 0.62), (1, R * 0.62)], 10)
        spun(self.k, "Detail", a + d * long * 0.5, b, [(0, R * 0.4), (1, R * 0.4)], 8)
        coil(self.k, "Secondary", a + d * long * 0.14, b - d * long * 0.14, R, max(4, int(long / (R * 2.3))), R * 0.3, 3, 6)
        for e in (a + d * long * 0.1, b - d * long * 0.1):
            spun(self.k, "Accent", e - d * 0.2, e + d * 0.2, [(0, R), (0.25, R * 1.3), (0.75, R * 1.3), (1, R)], 10)
        u = d.orthogonal().normalized()
        for e in (a, b):
            spun(self.k, "Detail", e - u * R * 0.8, e + u * R * 0.8, [(0, R * 0.45), (0.2, R * 0.65), (0.8, R * 0.65), (1, R * 0.45)], 8)

    def louvres(self, f, w, h, n, ch="Primary"):
        """A vented cover: a plate with dark mouths under raised slats and a bolt in each corner. f looks out, slots run along u."""
        k = self.k
        k.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.3, 0.09)
        step = (h - 0.8) / n
        x = w / 2 - 0.62
        for i in range(n):
            y = -h / 2 + 0.4 + step * (i + 0.5)
            k.slab("Hardware", f @ Matrix.Translation((0, y - step * 0.14, 0.24)), box(-x, -step * 0.3, x, step * 0.22), 0.16, 0.03)
            m = f @ Matrix.Translation((0, y + step * 0.16, 0.27)) @ Matrix.Rotation(math.radians(24), 4, "X")
            k.slab(ch, m, box(-x - 0.12, -step * 0.28, x + 0.12, step * 0.26), 0.2, 0.05)
        nn = f.to_3x3() @ V(0, 0, 1)
        for i in (-1, 1):  # two quarter-turn fasteners on a diagonal
            self.bolt(f @ V(i * (w / 2 - 0.34), i * (h / 2 - 0.34), 0.3), nn, 0.27)

    def drilled(self, f, outline, holes, hr=0.42, ch="Primary", depth=0.36):
        """A drilled cover: every hole has a chrome ring and a dark floor."""
        k = self.k
        k.slab(ch, f, outline, depth, 0.1)
        n = (f.to_3x3() @ V(0, 0, 1)).normalized()
        for x, y in holes:
            o = f @ V(x, y, depth)
            spun(k, "Detail", o - n * 0.08, o + n * 0.14, [(0, hr * 1.35), (1, hr * 1.15), (0.6, hr * 0.85)], 6)
            spun(k, "Hardware", o - n * 0.05, o + n * 0.23, [(0, hr * 0.9), (1, hr * 0.8)], 6)

    def grenade(self, a, b, r, body="Primary", nose="Secondary", sides=12, tip="Hardware"):
        """A fat grenade from its base a to its tip b: a bronze case, a band, a painted body and a blunt nose."""
        a, b = V(*a), V(*b)
        f, long = along(a, b), (b - a).length
        skin = (
            ("Accent", ((0, 0.86), (0.05, 1.0), (0.3, 1.0))),
            (body, ((0.3, 0.93), (0.56, 0.93))),
            ("Detail", ((0.56, 1.05), (0.64, 1.05))),
            (nose, ((0.64, 0.94), (0.84, 0.72), (0.95, 0.42))),
            (tip, ((0.95, 0.42), (1.02, 0.3))),
        )
        for ch, prof in skin:
            self.k.loft(ch, f, [[(math.cos(TAU * j / sides) * r * q, math.sin(TAU * j / sides) * r * q, t * long) for j in range(sides)] for t, q in prof])

    def bearing(self, root, flange="Primary"):
        """The round black bearing in the middle of both sides, at y = 0, z = 0, on a flange at x = +-root."""
        k = self.k
        for s in (1, -1):
            spun(k, flange, (s * (root - 0.6), 0, 0), (s * (root + 0.45), 0, 0), [(0, 3.25), (0.75, 3.25), (1, 2.9)], 14)
            spun(k, "Hardware", (s * (root + 0.3), 0, 0), (s * 6.75, 0, 0), [(0, 2.6), (0.3, 2.6), (0.38, 2.25), (0.58, 2.25), (0.66, 2.75), (0.92, 2.75), (1, 2.45)], 14)
            spun(k, "Detail", (s * 6.6, 0, 0), (s * 6.92, 0, 0), [(0, 2.05), (1, 1.9), (1, 1.45), (0, 1.35), (0, 2.05)], 14)
            spun(k, "Accent", (s * 6.6, 0, 0), (s * 7.0, 0, 0), [(0, 1.05), (0.7, 1.05), (1, 0.8)], 6)
            for i in range(4):
                t = TAU * (i + 0.5) / 4
                self.bolt((s * (root + 0.45), math.cos(t) * 2.9, math.sin(t) * 2.9), (s, 0, 0), 0.24)


def build():
    g = Gun("StreetLauncher", 0.0)
    k = g.k

    # ---- the dark tube under it all, open and deep from the mouth down to the giant grenade
    g.lathe("Hardware", [(-12.6, 2.4), (-4.6, 2.4), (-4.2, 2.45), (5.6, 2.45), (6.0, 2.4)], 10)
    g.ring("Hardware", [(3.0, 2.4), (3.0, 2.9), (3.8, 2.9), (4.0, 3.2), (9.4, 3.2), (9.4, 3.9), (13.3, 5.3), (13.3, 4.95), (9.4, 3.3), (6.8, 2.4)], 16)
    g.lathe("Hardware", [(6.4, 2.6), (7.1, 2.6)], 10)
    g.grenade((0, 7.1, 0), (0, 13.0, 0), 3.0, "Secondary", "Primary", tip="Detail")

    # ---- step one: the cobalt sleeve that carries the bearings
    S1 = [(-3.6, 2.6), (-3.2, 2.8), (2.0, 2.8), (2.4, 2.6)]
    for mid, half in ((90, 40), (270, 40), (0, 30), (180, 30)):
        g.skin("Primary", S1, mid - half, mid + half, 0.34, 3)
        for d in (-half + 8,):
            for y in (-2.9, 1.7):
                g.bolt(g.at(mid + d, y, 3.1), E(mid + d), 0.28)
    for mid in (90, 270):
        g.twin(S1, mid, 0.32)
    g.vband(-4.3, 2.85, 115)
    g.vband(3.1, 3.05, 62)

    # ---- step two: wider, with louvres on the flanks
    S2 = [(3.8, 3.75), (4.2, 4.15), (7.8, 4.4), (8.2, 4.15)]
    g.ring("Hardware", [(3.7, 3.0), (3.7, 3.75), (8.4, 4.15), (8.4, 3.0)], 16)
    for mid in (45, 135, 225, 315):
        g.skin("Primary", S2, mid - 40, mid + 40, 0.34, 3)
    for mid in (90, 270):
        g.twin([(3.9, 3.93), (4.2, 4.16), (7.8, 4.41), (8.1, 4.25)], mid, 0.33)
    for mid in (0, 180):
        for i in range(3):  # three bars that bridge the slot and lie whole on the shell at both ends
            y = 4.5 + i * 1.15
            g.skin("Detail", [(y, 4.52 + i * 0.08), (y + 0.5, 4.55 + i * 0.08)], mid - 11, mid + 11, 0.3, 2)
    # under each slot: a black port plate with two chrome hex ports, as on the breech
    for a in (212, 328):
        n = E(a)
        f = face(g.at(a, 6.05, 4.62), V(-n.z, 0, n.x), V(0, 1, 0) + n * 0.07, n - V(0, 0.07, 0))
        g.drilled(f @ Matrix.Translation((0, 0, -0.2)), box(-1.15, -1.55, 1.15, 1.55, 0.45), [(0, -0.68), (0, 0.68)], 0.46, "Hardware", 0.5)
        for u in (-0.8, 0.8):
            for v in (-1.15, 1.15):
                g.bolt(f @ V(u, v, 0.3), n, 0.22)
    for mid in (45, 135, 225, 315):
        g.bolts(4.7, 4.52, (mid - 26,), 0.3)
        g.bolts(7.4, 4.71, (mid,), 0.3)
    g.vband(8.75, 4.3, 118)

    # ---- step three: the flared trumpet and its thick chrome mouth
    g.ring("Primary", [(9.25, 4.1), (9.25, 4.7), (9.6, 4.95), (12.8, 6.05), (12.8, 5.5), (9.6, 3.8)], 16)
    for mid in (90, 270):
        g.twin([(9.7, 5.0), (12.6, 5.97)], mid, 0.06, 0.8, 0.45)
    for a in (22.5 + 45 * i for i in range(8)):
        n = E(a)
        k.bent("Detail", [g.at(a, 9.3, 4.85), g.at(a, 9.9, 5.22), g.at(a, 12.9, 6.22)], [0.6] * 3, 0.36, V(-n.z, 0, n.x))
    for a in (0, 180, 225, 315):
        for y, r in ((11.2, 5.48),):
            c, m = g.at(a, y, r + 0.03), (E(a) - V(0, 0.33, 0)).normalized()  # square to the sloping bell
            spun(k, "Detail", c - m * 0.15, c + m * 0.24, [(0, 0.75), (1, 0.62), (1, 0.48), (0, 0.45), (0, 0.75)], 8)
            spun(k, "Hardware", c - m * 0.15, c + m * 0.13, [(0, 0.5), (1, 0.5)], 8)
    g.ring("Detail", [(12.7, 5.3), (12.7, 6.2), (13.0, 6.55), (13.7, 6.55), (13.95, 6.25), (13.95, 5.25), (13.6, 4.95)], 14)
    g.ring("Accent", [(12.35, 5.7), (12.35, 6.32), (12.75, 6.45), (12.75, 5.9)], 14)
    g.bolts(13.9, 5.75, range(45, 360, 90), 0.34, "Hardware", (0, 1, 0))

    # ---- the breech: a dark block with louvred covers above and below and drilled covers on the flanks
    def octo(w, h, c, y):
        return [(x, y, z) for x, z in ((-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c))]

    k.loft("Hardware", FLAT, [octo(3.0, 3.2, 1.2, -12.4), octo(3.0, 3.2, 1.2, -4.8)])
    for y0, y1 in ((-12.6, -11.7), (-5.6, -4.62)):
        k.loft("Detail", FLAT, [octo(3.25, 3.45, 1.3, y0), octo(3.25, 3.45, 1.3, y1)])
    for s in (1, -1):
        g.louvres(face((0, -8.65, s * 3.05), (1, 0, 0), (0, 1, 0), (0, 0, s)), 4.0, 6.0, 3)
        for x in (-0.48, 0.48):  # the twin stripe over the slats' plate, on the rim beside them
            k.slab("Secondary", face((x, -11.95, s * 3.45), (1, 0, 0), (0, 1, 0), (0, 0, s)), box(-0.3, -0.5, 0.3, 0.5, 0.08), 0.18, 0.04)
        f = face((s * 2.85, -8.65, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        g.drilled(f, box(-2.95, -2.2, 2.95, 2.2, 0.8), [(-1.65, 0), (0, 0), (1.65, 0)], 0.55, "Primary", 0.55)
        for z in (1.25, -1.25):
            k.slab("Secondary", f @ Matrix.Translation((0, z, 0.5)), box(-2.4, -0.27, 2.4, 0.27, 0.1), 0.17, 0.04)
        for u in (-2.45, 2.45):
            for v in (-1.75, 1.75):
                g.bolt(f @ V(u, v, 0.55), (s, 0, 0), 0.26)

    # ---- the back: a drilled cobalt door, a polished nozzle with heat tint
    k.loft("Primary", FLAT, [octo(2.7, 2.9, 1.1, -12.95), octo(2.7, 2.9, 1.1, -12.5)])
    for a in range(45, 360, 90):
        g.bolt(g.at(a, -12.95, 2.25), (0, -1, 0), 0.28)
    g.lathe("Hardware", [(-13.2, 1.75), (-12.8, 1.75)], 16)
    g.tip((0, -12.9, 0), (0, -1, 0), 1.1, 1.6)

    # ---- two coil-over dampers on the upper shoulders, from the breech to the trumpet
    for a in (45, 135):
        g.coilover(g.at(a, -4.4, 4.6), g.at(a, 8.3, 5.8), 0.68)
        for y, r0, r1 in ((-4.4, 2.8, 4.8), (8.55, 4.0, 6.0)):
            n = E(a)
            k.bent("Hardware", [g.at(a, y, r0), g.at(a, y, r1)], [1.0, 0.8], 0.8, (0, 1, 0))

    # ---- two polished pipes low on the sides, clamped, out of the breech and into step two
    for a in (225, 315):
        pts = [g.at(a, 4.3, 3.5), g.at(a, 2.4, 4.3), g.at(a, -3.0, 4.3), g.at(a, -11.0, 4.5)]
        g.line(pts, 0.66, "Detail", 8, 2)
        g.tip(g.at(a, -10.9, 4.5), (0, -1, 0), 2.6, 0.76)
        for y, rr in ((1.6, 4.3), (-2.0, 4.3), (-7.6, 4.43)):
            g.collar(g.at(a, y, rr), (0, 1, 0), 0.9, 0.6, "Accent" if y == -7.6 else "Hardware")
            k.bent("Hardware", [g.at(a, y, 2.6), g.at(a, y, rr - 0.6)], [0.7, 0.7], 0.45, (0, 1, 0))

    # ---- braided lines on the lower flanks of the breech
    for s, a in ((1, -28), (-1, 208)):
        g.hose([g.at(a, -11.4, 3.3), g.at(a, -10.4, 4.6), g.at(a, -7.0, 4.5), g.at(a, -4.6, 4.5), g.at(a, -3.2, 3.6)], 0.3)

    g.bearing(3.8)

    # ---- the feed: two fat grenades in a rack on the breech, held by chrome bands
    k.slab("Hardware", frame((0, -6.6, 3.3), (1, 0, 0), (0, 1, 0)), box(-2.6, -3.4, 2.6, 3.0, 0.5), 0.7, 0.15)
    for x in (-1.45, 1.45):
        g.grenade((x, -10.2, 5.4), (x, -2.2, 5.4), 1.35, "Secondary", "Primary", sides=10)
    for y in (-8.7, -5.3):
        pts = [V(s * x, y, z) for s, x, z in ((-1, 2.85, 3.8), (-1, 2.95, 5.6), (-1, 2.2, 6.6), (-1, 1.0, 6.75), (1, 1.0, 6.75), (1, 2.2, 6.6), (1, 2.95, 5.6), (1, 2.85, 3.8))]
        k.bent("Detail", pts, [0.65] * len(pts), 0.32, (0, 1, 0))
        for x in (-2.9, 2.9):
            g.bolt((x, y, 4.3), (x, 0, 0), 0.28, "Accent")
        g.bolt((0, y, 6.85), (0, 0, 1), 0.34, "Accent")

    # ---- under step one and two: a drilled cover and a boost bottle
    g.drilled(g.face_at(270, -0.6, 3.0), box(-1.5, -2.3, 1.5, 2.3, 0.6), [(0, -1.1), (0, 1.1)], 0.55, "Hardware", 0.45)
    return g.b
