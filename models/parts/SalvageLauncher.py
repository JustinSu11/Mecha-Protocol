"""Popcorn Maker: a salvaged bazooka with a fat tube of donor plates, a sea green hopper full of grenades and a hand crank.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import MAT, V, SEG, donor, ratchet, strap

GRADE = "Salvage"
MUZZLE = (0, 13.9, -2.4)
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#868c90", "Detail": "#d9dde0", "Gold": "#3b3d44"}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Gold"))],
    "Detail": [("*", ("Ivory", "Detail"))],
}
PLAIN = 9000


def E(deg):
    a = math.radians(deg)
    return V(math.cos(a), 0, math.sin(a))


class Gun:
    """The pieces that the three salvage launchers share. z is the height of the bore. Everything is clean and low and is
    kept whole in the game model."""

    def __init__(self, name, z):
        self.b = Remake(name, (14, 28, 14), PAINTS, MESHES)
        self.b.shine = dict(**MAT)
        self.p = self.b.node("keep", soft=0)
        self.p.bevel = 0
        self.p.slab = self.cheap
        self.z = z

    def cheap(self, ch, place, outline, depth, chamfer=0.09, both=False):
        """A thick plate with one cut edge: two rings, so that the whole gun stays in the game model."""
        pts = [Vector((x, y)) for x, y in outline]
        mid = sum(pts, Vector((0, 0))) / len(pts)
        small = min(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(2))
        k = 1 - 2 * min(chamfer * 1.6, small * 0.15) / max(small, 0.01)
        top = [mid + (p - mid) * max(k, 0.8) for p in pts]
        self.p.loft(ch, place, [[(p.x, p.y, 0) for p in pts], [(p.x, p.y, depth) for p in top]])

    def at(self, deg, y, r, x=0.0, z=None):
        return V(x, y, self.z if z is None else z) + E(deg) * r

    def face_at(self, deg, y, r, x=0.0, z=None):
        """A frame on a tube: u goes around, v along y."""
        n = E(deg)
        return face(self.at(deg, y, r, x, z), V(-n.z, 0, n.x), (0, 1, 0), n)

    def lathe(self, ch, prof, sides=16, x=0.0, z=None):
        z = self.z if z is None else z
        rings = [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof]
        self.p.loft(ch, FLAT, rings)

    def ring(self, ch, prof, sides=16, x=0.0, z=None):
        """A closed thick ring: its cross section as (y, r) points."""
        tube(self.p, ch, prof, sides, Matrix.Translation((x, 0, self.z if z is None else z)))

    def hoop(self, ch, y0, y1, r, ri, c=0.22, sides=16, x=0.0, z=None):
        self.ring(ch, [(y0, ri), (y0 + c * 0.3, r - c * 0.4), (y0 + c, r), (y1 - c, r), (y1, ri)] if r - ri > 1.2 else [(y0, ri), (y0 + c, r), (y1 - c, r), (y1, ri)], sides, x, z)

    def shell(self, ch, a0, a1, y0, y1, r0, r1, x=0.0, z=None, c=0.18):
        """A thick bent plate off a donor, from the angle a0 to a1."""
        z = self.z if z is None else z
        place = frame((x, 0, z), (1, 0, 0), (0, 0, 1))  # its third axis points back
        arc(self.p, ch, place, r0, r1, math.radians(a0), math.radians(a1), -y1, -y0, c, max(2, round((a1 - a0) / 24)))

    def bolt(self, at, n, r=0.32, ch="Detail"):
        a, n = V(*at), V(*n).normalized()
        f = along(a - n * 0.1, a + n * 0.24)
        bm = self.p.mesh[ch]
        low, top = [
            [bm.verts.new(f @ Vector((math.cos(TAU * i / 4) * r * k * 1.1, math.sin(TAU * i / 4) * r * k * 1.1, h))) for i in range(4)] for k, h in ((1, 0), (0.75, 0.34))
        ]
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
        bm.faces.new(top)

    def slab(self, ch, f, w, h, th, cut=0.3, c=0.09):
        if min(w, h) < 1.0:  # a small piece: a plain tapered block
            self.p.loft(ch, f, [[(x * k, y * k, z) for x, y in box(-w / 2, -h / 2, w / 2, h / 2)] for k, z in ((1, 0), (0.9, th))])
            return
        self.p.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, cut), th, c)

    def plate(self, f, w, h, th=0.35, slots=True, bolts=True):
        """The bare steel adapter plate of this grade: cut corners, new bolts, two old slots."""
        self.slab("Ivory", f, w, h, th, min(w, h) * 0.18)
        n = f.to_3x3() @ V(0, 0, 1)
        if bolts:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    self.bolt(f @ V(sx * (w / 2 - 0.45), sy * (h / 2 - 0.45), th), n, 0.27)
        if slots:
            for sx in (-1, 1):
                self.slab("Hardware", f @ Matrix.Translation((sx * w * 0.14, 0, th - 0.05)), 0.3, h * 0.45, 0.14, 0.1, 0.04)

    def flange(self, y0, y1, r, ri, x=0.0, z=None, n=5, turn=0.2):
        """Two halves of a joint: a steel ring with a dark seam and new bolts on both faces."""
        z = self.z if z is None else z
        m = (y0 + y1) / 2
        self.hoop("Ivory", y0, y1, r, ri, 0.15, 14, x, z)
        self.ring("Hardware", [(m - 0.08, r - 0.1), (m - 0.08, r + 0.05), (m + 0.08, r + 0.05), (m + 0.08, r - 0.1)], 14, x, z)
        for i in range(n):
            t = TAU * i / n + turn
            c = V(x + math.cos(t) * (r - 0.42), 0, z + math.sin(t) * (r - 0.42))
            self.bolt((c.x, y1 - 0.02, c.z), (0, 1, 0), 0.28)
            self.bolt((c.x, y0 + 0.02, c.z), (0, -1, 0), 0.28)

    def brace(self, a, b, side, gap=0.55):
        """A doubled bracket: two mismatched struts with a bolt through each end."""
        a, b, s = V(*a), V(*b), V(*side).normalized()
        for k, ch in ((0.5, "Ivory"), (-0.5, "Accent")):
            self.p.bent(ch, [a + s * gap * k, b + s * gap * k], [0.62, 0.62], 0.34, s)
        for e in (a, b):
            self.bolt(e + s * (gap * 0.5 + 0.25), s, 0.34)
            self.bolt(e - s * (gap * 0.5 + 0.25), -s, 0.34)

    def stencil(self, f, text, h, ch, z=0.0):
        """The donor machine's old number: solid strokes, with one scraped gap."""
        w, t = h * 0.58, h * 0.19
        step = w + t * 1.4
        x = -(len(text) * step - t * 1.4) / 2
        with self.p.readable(f):
            for n, digit in enumerate(text):
                bars = dict(
                    a=(0, h / 2 - t, w, h / 2), g=(0, -t / 2, w, t / 2), d=(0, -h / 2, w, -h / 2 + t),
                    f=(0, 0, t, h / 2), b=(w - t, 0, w, h / 2), e=(0, -h / 2, t, 0), c=(w - t, -h / 2, w, 0),
                )
                for i, k in enumerate(SEG[digit]):
                    x0, y0, x1, y1 = bars[k]
                    top = z + 0.12 + 0.012 * i  # no two faces in one plane
                    pieces = [(x0, x1)]
                    if n == len(text) - 1 and k == SEG[digit][0] and x1 - x0 > t:
                        pieces = [(x0, x0 + (x1 - x0) * 0.62), (x0 + (x1 - x0) * 0.62 + t * 0.35, x1)]
                    for a, b in pieces:
                        self.p.loft(ch, f, [[(u, v, d) for u, v in box(x + a, y0, x + b, y1)] for d in (z - 0.05, top)])
                x += step

    def louvres(self, f, w, n, step, ch="Hardware"):
        for i in range(n):
            self.slab(ch, f @ Matrix.Translation((0, (i - (n - 1) / 2) * step, 0)), w, step * 0.5, 0.18, 0.12, 0.05)

    def hose(self, pts, r=0.34, every=2.2, ch="Hardware"):
        """A hose with a steel sleeve every few studs and a nut at each end."""
        path = pipe(self.p, ch, pts, r, 6, 2)
        run = 0.0
        for a, b in zip(path, path[1:]):
            run += (b - a).length
            if run >= every:
                run = 0.0
                d = (b - a).normalized()
                spun(self.p, "Ivory", b - d * 0.28, b + d * 0.28, [(0, r * 1.45), (1, r * 1.45)], 8)
        for e, d in ((path[0], path[1] - path[0]), (path[-1], path[-2] - path[-1])):
            d = d.normalized()
            spun(self.p, "Ivory", e, e + d * r * 1.8, [(0, r * 1.75), (1, r * 1.55)], 6)

    def grenade(self, a, b, r, body="Secondary", nose="Primary", band="Accent"):
        """A fat grenade from its base a to its tip b."""
        a, b = V(*a), V(*b)
        f, long = along(a, b), (b - a).length
        for ch, prof in (
            ("Ivory", [(0, 1.0), (0.17, 1.0)]),
            (body, [(0.16, 0.93), (0.68, 0.93)]),
            (band, [(0.67, 1.02), (0.77, 1.02)]),
            (nose, [(0.76, 0.95), (0.91, 0.66), (1, 0.18)]),
        ):
            self.p.loft(ch, f, [[(math.cos(TAU * j / 11) * r * rr, math.sin(TAU * j / 11) * r * rr, t * long) for j in range(11)] for t, rr in prof])

    def bearing(self, plate_x, y=0.0, w=5.8, h=5.4, cap="Primary"):
        """The round black bearing in the middle of both sides, on a steel adapter plate at plate_x."""
        for s in (1, -1):
            f = face((s * plate_x, y, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
            self.plate(f, w, h, 0.6, False)
            spun(self.p, "Hardware", (s * (plate_x + 0.5), y, 0), (s * 6.8, y, 0), [(0, 2.55), (0.3, 2.55), (0.4, 2.15), (0.55, 2.15), (0.65, 2.55), (0.92, 2.55), (1, 2.25)], 12)
            spun(self.p, "Ivory", (s * 6.65, y, 0), (s * 6.93, y, 0), [(0, 1.75), (1, 1.6), (1, 1.15), (0, 1.05), (0, 1.75)], 12)
            spun(self.p, cap, (s * 6.6, y, 0), (s * 7.0, y, 0), [(0, 0.85), (0.7, 0.85), (1, 0.65)], 6)
            for i in range(4):
                t = TAU * i / 4 + 0.78
                self.bolt((s * 6.78, y + math.cos(t) * 2.08, math.sin(t) * 2.08), (s, 0, 0), 0.24)


def build():
    g = Gun("SalvageLauncher", -2.4)
    p, z = g.p, g.z

    # ---- the dark tube under everything, open and deep at the mouth
    g.ring("Hardware", [(-10.2, 2.45), (-10.2, 3.02), (13.9, 3.02), (13.9, 2.72), (4.0, 2.45)], 14)
    g.lathe("Hardware", [(3.9, 2.5), (4.3, 2.5)], 14)

    # ---- the mouth, off an orange machine: a thick ring, a steel lip and a deep bore
    g.ring("Primary", [(11.1, 3.0), (11.1, 3.9), (11.6, 4.45), (13.45, 4.45), (13.85, 4.05), (13.85, 3.0)], 14)
    g.ring("Ivory", [(13.55, 2.98), (13.55, 3.4), (14.0, 3.3), (14.0, 2.98)], 14)
    for i in range(8):
        g.bolt(g.at(45 * i + 22.5, 13.84, 3.72), (0, 1, 0), 0.31)
    g.hoop("Hardware", 12.0, 12.6, 4.58, 4.0, 0.12, 14)
    for a in (45, 135, 225, 315):
        g.plate(g.face_at(a, 12.3, 4.45), 1.7, 2.1, 0.3, False)
    g.flange(9.9, 11.2, 4.25, 3.0)

    # ---- the front: truck white half shells with a gap, a service hatch on each and a ratchet strap round them
    for a in (0, 90, 180, 270):
        g.shell("Secondary", a + 5, a + 85, 6.0, 9.9, 3.1, 3.85)
        f = g.face_at(a + 45, 7.6, 3.82)
        if a < 180:  # the old number of the truck, on both upper corners
            n, way = E(a + 45), V(0, 1 if a < 90 else -1, 0)  # a flat white panel with the number along the tube
            f = face(g.at(a + 45, 7.35, 3.7), way, n.cross(way), n)
            g.slab("Secondary", f, 2.9, 2.5, 0.35, 0.35)
            g.stencil(f, "47", 1.8, "Hardware", 0.35)
        else:
            g.slab("Secondary", f, 2.5, 1.7, 0.28, 0.35)
            for u in (-0.55, 0.0, 0.55):
                g.slab("Hardware", f @ Matrix.Translation((u, 0, 0.22)), 0.26, 1.1, 0.14, 0.08, 0.04)
    strap(p, [g.at(30 * i, 8.9, 3.98) for i in range(12)], (0, 1, 0), 0.85, 0.22)
    ratchet(p, g.at(68, 8.9, 4.08), E(158), E(68), 0.85)
    g.flange(4.6, 6.0, 4.15, 3.0, turn=0.6)

    # ---- the middle: sea green off a third machine, with its old number
    for a0, a1 in ((-52, 52), (64, 116), (128, 232), (244, 296)):
        g.shell("Accent", a0, a1, 1.6, 4.5, 3.1, 3.75)
    for a in (90, 270):
        f = g.face_at(a, 3.05, 3.72)
        g.louvres(f, 1.8, 3, 0.8)
    # an orange patch low on each side, under the bearings
    for a0, a1 in ((-64, -8), (188, 244)):
        g.shell("Primary", a0, a1, -2.7, 1.3, 3.3, 3.95)
        m = (a0 + a1) / 2
        for y in (-1.9, 0.5):
            g.bolt(g.at(m, y, 3.93), E(m), 0.34)

    # ---- the saddle that carries the bearings
    p.slab("Hardware", frame((0, 0, -2.8), (1, 0, 0), (0, 1, 0)), box(-4.4, -2.1, 4.4, 2.1, 0.5), 4.2, 0.2)
    g.hoop("Hardware", -3.3, 1.6, 3.55, 3.0, 0.15)
    g.bearing(4.3)
    g.plate(frame((0, -0.2, 1.4), (1, 0, 0), (0, 1, 0)), 6.4, 3.4, 0.35)
    g.plate(frame((0, -0.2, -2.8), (1, 0, 0), (0, -1, 0)), 6.4, 3.4, 0.35)
    for s in (1, -1):
        for y0, y1 in ((2.4, 5.0), (-2.4, -4.0)):
            g.brace((s * 4.45, y0, -1.7), (s * 3.3, y1, -3.4), (s * 0.85, 0, -0.5))

    # ---- the receiver: dark machinery clad in donor plates
    core = [(2.5, 3.6), (3.7, 2.4), (3.7, -2.8), (2.5, -4.1), (-2.5, -4.1), (-3.7, -2.8), (-3.7, 2.4), (-2.5, 3.6)]
    p.loft("Hardware", FLAT, [[(x * k, y, z + h * k) for x, h in core] for y, k in ((-10.2, 0.92), (-9.8, 1.0), (-3.3, 1.0), (-2.9, 0.92))])
    for s in (1, -1):
        f = face((s * 3.65, -6.6, z - 0.2), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        donor(p, "Primary", f, [(-3.5, -2.5), (-2.9, -3.1), (3.0, -3.1), (3.5, -2.4), (3.5, 2.2), (2.6, 2.9), (-3.5, 2.9)], 0.55)
        # a white door panel behind the wheel, and a row of louvres
        g.slab("Secondary", f @ Matrix.Translation((2.05, 0, 0.45)), 2.3, 4.6, 0.3, 0.5)
        g.louvres(f @ Matrix.Translation((2.05, -0.5, 0.7)), 1.6, 4, 0.75)
        g.bolt(f @ V(2.05, 1.75, 0.72), (s, 0, 0), 0.35)
        g.plate(f @ Matrix.Translation((-2.75, 0, 0.4)), 1.3, 4.8, 0.32, False)
        # the shoulder plates above and below, in the paint of the white truck
        for zz, dz in ((2.4, 1.0), (-2.8, -1.0)):
            n = V(s * 0.72, 0, dz * 0.7).normalized()
            mid = V(s * 3.1, -6.6, z + (3.0 if dz > 0 else -3.45))
            fs = face(mid, (0, 1, 0), n.cross(V(0, 1, 0)), n)
            donor(p, "Secondary", fs, box(-3.1, -0.85, 3.1, 0.85, 0.35), 0.4)
            for u in (-2.4, 2.4):
                g.bolt(fs @ V(u, 0, 0.38), n, 0.27)
    # the sump guard under it
    f = frame((0, -6.6, z - 4.05), (1, 0, 0), (0, -1, 0))
    donor(p, "Accent", f, box(-2.3, -3.2, 2.3, 3.2, 0.7), 0.5, 4, 3.4, 1.25)
    for x in (-1.85, 1.85):
        for y in (-2.3, 2.3):
            g.bolt(f @ V(x, y, 0.45), (0, 0, -1), 0.27)

    # ---- the crank on one side and its gear wheel on the other
    for s in (1, -1):
        cy, cz = -7.4, z
        spun(p, "Hardware", (s * 4.0, cy, cz), (s * 5.15, cy, cz), [(0, 2.05), (0.7, 2.05), (1, 1.8)], 14)
        for i in range(8):
            t = TAU * i / 8
            d = V(0, math.cos(t), math.sin(t))
            p.slab("Ivory", frame(V(s * 4.45, cy, cz) + d * 1.9, d.cross(V(1, 0, 0)), d), box(-0.3, 0, 0.3, 0.6, 0.12), 0.45, 0.08, both=False)
        spun(p, "Ivory", (s * 5.05, cy, cz), (s * 5.45, cy, cz), [(0, 1.35), (0.7, 1.35), (1, 1.1)], 14)
        for i in range(4):
            t = TAU * i / 4 + 0.6
            g.bolt((s * 5.42, cy + math.cos(t) * 0.9, cz + math.sin(t) * 0.9), (s, 0, 0), 0.24)
        spun(p, "Accent", (s * 5.3, cy, cz), (s * 6.38, cy, cz), [(0, 0.6), (0.8, 0.6), (1, 0.42)], 8)
    # the arm and its knob, on the right only
    hub, end = V(5.75, -7.4, z), V(5.75, -9.9, z - 2.5)
    p.bent("Primary", [hub + V(0, 0.4, 0.4), end + V(0, -0.3, -0.3)], [1.0, 0.85], 0.5, (0, 1, -1))
    spun(p, "Hardware", end - V(0.45, 0, 0), end + V(1.25, 0, 0), [(0, 0.5), (0.25, 0.5), (0.3, 0.68), (0.9, 0.68), (1, 0.5)], 10)
    spun(p, "Ivory", end + V(0.55, 0, 0), end + V(0.75, 0, 0), [(0, 0.76), (1, 0.76)], 10)

    # ---- the back: a flange, a sea green breech block with an orange clamp ring and a knob
    g.flange(-11.0, -9.8, 3.9, 2.2)
    g.lathe("Accent", [(-12.7, 2.5), (-12.3, 3.05), (-10.9, 3.05)], 14)
    g.hoop("Primary", -12.1, -11.45, 3.35, 2.8, 0.15, 14)
    for a in (45, 135, 225, 315):
        g.plate(g.face_at(a, -11.8, 3.15), 1.2, 1.7, 0.35, False)
        g.bolt(g.at(a, -11.8, 3.5), E(a), 0.3)
    g.lathe("Hardware", [(-13.95, 1.2), (-13.6, 1.9), (-13.0, 1.9), (-12.9, 1.4), (-12.6, 1.4)], 12)
    g.ring("Ivory", [(-13.98, 0.6), (-13.98, 1.25), (-13.7, 1.25), (-13.7, 0.6)], 12)

    # ---- hoses from the receiver to the front joint, low on both sides
    for s in (1, -1):
        g.hose([(s * 2.6, -3.3, z - 2.9), (s * 3.0, -1.0, z - 3.5), (s * 2.9, 2.0, z - 3.7), (s * 2.7, 4.8, z - 3.0)], 0.36)

    # ---- the hopper: an open basket of sea green plates on steel posts, full of grenades
    hy = -6.6
    z0, z1 = 1.0, 4.35
    p.slab("Hardware", frame((0, hy, z0 - 0.6), (1, 0, 0), (0, 1, 0)), box(-2.4, -2.9, 2.4, 2.9, 0.6), 1.0, 0.15)
    g.plate(frame((0, hy, z0 + 0.25), (1, 0, 0), (0, 1, 0)), 5.6, 6.8, 0.35, False)
    for axis, half_low, half_top, wide_low, wide_top in ((0, 2.6, 3.9, 2.4, 3.2), (1, 3.0, 4.1, 1.9, 2.8)):
        for s in (1, -1):
            out = V(s, 0, 0) if axis == 0 else V(0, s, 0)
            side = V(0, 1, 0) if axis == 0 else V(1, 0, 0)
            low = V(0, hy, z0 + 0.45) + out * half_low
            top = V(0, hy, z1) + out * half_top
            up = (top - low).normalized()
            n = side.cross(up)
            if n.dot(out) < 0:
                n = -n
            tall = (top - low).length
            f = face(low, side, up, n)
            wl, wt = wide_low, wide_top
            p.slab("Accent", f, [(-wl, 0), (wl, 0), (wt, tall - 0.5), (wt - 0.5, tall), (-wt + 0.5, tall), (-wt, tall - 0.5)], 0.45, 0.12)
            # the steel rim bar, a bolted stiffener and the old ribs
            g.slab("Ivory", f @ Matrix.Translation((0, tall - 0.2, 0.2)), wt * 2 + 0.3, 0.6, 0.5, 0.2)
            for u in (-wt + 0.55, wt - 0.55):
                g.bolt(f @ V(u, tall - 0.2, 0.68), n, 0.27)
            if axis == 0:
                g.stencil(f @ Matrix.Translation((0, tall * 0.42, 0)), "29", 2.1, "Secondary", 0.45)
            else:
                g.louvres(f @ Matrix.Translation((0, tall * 0.42, 0.4)), 2.3, 3, 0.8)
    for sx in (1, -1):
        for sy in (1, -1):
            rings = []
            for z, x, y, wx, wy in ((z0 + 0.45, 2.6, 3.0, 2.4, 1.9), (z1 - 0.4, 3.72, 3.96, 3.11, 2.71)):
                ring = [(x + 0.06, wx - 0.12), (x + 0.4, wx - 0.08), (wy - 0.08, y + 0.4), (wy - 0.12, y + 0.06)]
                ring = [(sx * a, hy + sy * b, z) for a, b in ring]
                rings.append(ring if sx * sy > 0 else ring[::-1])
            p.loft("Ivory", FLAT, rings)
            p.bent("Ivory", [V(sx * 2.3, hy + sy * 2.7, z0), V(sx * 3.45, hy + sy * 3.55, z1 - 0.15)], [0.7, 0.7], 0.55, (sx, -sy, 0))
            g.bolt((sx * 3.5, hy + sy * 3.6, z1 - 0.1), (0, 0, 1), 0.36)
    for i, (x, y) in enumerate(((0, 0), (2.2, 0.5), (-2.2, -0.4), (1.1, 2.3), (-1.3, 2.1), (1.2, -2.1))):
        top = 6.95 - (0, 0.5, 0.25, 0.7, 0.3, 0.45, 0.8)[i]
        g.grenade((x * 0.55, hy + y * 0.7, z0 + 0.5), (x * 1.08, hy + y * 1.05, top), 1.18)
    return g.b
