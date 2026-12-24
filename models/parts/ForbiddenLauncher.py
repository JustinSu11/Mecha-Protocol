"""Singularity Seed: a launcher without a barrel, five thick rings that float in a line on beams of light, with one burning grenade hung in the middle.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from contextlib import contextmanager

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.remake import linear
from mathutils import kdtree
from parts.WarlordLauncher2 import Gun

GRADE = "Forbidden"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#242136",  # black violet steel
    "Secondary": "#5733a8",  # violet enamel
    "Accent": "#d6b06a",  # gold
    "Hardware": "#0f0f15",
    "Detail": "#7d7a92",
    "Copper": "#94723e",  # old gold
    "Glow": "#f0e6ff",
}
GLOW = "#f0e6ff"
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10400
V = Vector

# What each point of the light looks like. `Rig.tint` fills it, and `tinted` reads it.
TINTS, TREE = [], [None]


def hex_(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (1, 3, 5))


def blend(colors, t):
    """A color on the way through these, 0 to 1."""
    t = min(max(t, 0.0), 0.9999) * (len(colors) - 1)
    a, b, u = colors[int(t)], colors[int(t) + 1], t - int(t)
    return tuple(i + (j - i) * u for i, j in zip(a, b))


def tinted(glow):
    paint = linear(glow)

    def shade(at, _normal):
        if TREE[0] is None:
            TREE[0] = kdtree.KDTree(len(TINTS))
            for i, (co, _) in enumerate(TINTS):
                TREE[0].insert(co, i)
            TREE[0].balance()
        color = TINTS[TREE[0].find(at)[1]][1]
        code = "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in color)
        return tuple(min(1, a / b) for a, b in zip(linear(code), paint))

    return shade


SHADES = {"Glow": tinted(GLOW)}

DEEP, NIGHT, VIOLET, LILAC, HOT = (hex_(c) for c in ("#1d0f38", "#36187a", "#7038e0", "#b790ff", "#f0e6ff"))
DEEP2 = hex_("#5a28c4")


def sky(at, scale_=0.55):
    """A window full of violet clouds."""
    n = 0.5 + 0.9 * noise.noise(V(at) * scale_) + 0.4 * noise.noise(V(at) * scale_ * 2.6)
    return blend([NIGHT, VIOLET, VIOLET, VIOLET, LILAC], n * 0.9)


class Rig(Gun):
    """The layers of a Forbidden launcher along y: `k` is all that is left far away, `o` only shows close up."""

    def __init__(self, name, colors, meshes, z0=0.0):
        self.b = Remake(name, (14, 28, 14), colors, meshes)
        self.z0 = z0
        self.k = self.b.node("keep", soft=0)
        self.m = self.b.main
        self.m.bevel = 0
        self.o = self.b.node("orn", soft=0, ornament=True)
        TINTS.clear()
        TREE[0] = None

    @contextmanager
    def tint(self, color):
        """The light that is built inside gets this color, or what the function says for each of its points."""
        start = [(q, len(q.mesh["Glow"].verts)) for q in (self.k, self.m, self.o)]
        yield
        for q, n in start:
            verts = q.mesh["Glow"].verts
            verts.ensure_lookup_table()
            for v in verts[n:]:
                TINTS.append((v.co.copy(), color(v.co) if callable(color) else color))

    def bolt(self, at, way, r=0.2, ch="Detail", q=None):
        """A six-sided bolt, with a dark washer if it is big enough to see one."""
        at, way = V(at), V(way).normalized()
        self.husk(q or self.o, ch, at - way * 0.08, at + way * r * 0.8, [(0, r), (1, r * 0.8)], 6, end=True)
        if r > 0.15:
            self.husk(q or self.o, "Hardware", at - way * 0.08, at + way * r * 0.25, [(0, r * 1.5), (1, r * 1.35)], 8, end=True)

    # Flat pieces

    def skin(self, q, ch, rows, start=False, end=False):
        """Rings of points joined to an open tube. Its ends stay open where another piece hides them."""
        bm = q.mesh[ch]
        made = [[bm.verts.new(p) for p in row] for row in rows]
        n = len(made[0])
        for low, top in zip(made, made[1:]):
            for i in range(n):
                bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
        if start:
            bm.faces.new(made[0][::-1])
        if end:
            bm.faces.new(made[-1])

    def husk(self, q, ch, a, b, prof, sides=12, start=False, end=False):
        """Like `spun`, with open ends."""
        f, long = along(a, b), (V(b) - V(a)).length
        self.skin(q, ch, [[f @ V((math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, t * long)) for i in range(sides)] for t, r in prof], start, end)

    def prism(self, q, ch, f, outline, h, z=0.0):
        """A plain slab without chamfers: the cheapest plate."""
        q.loft(ch, f, [[(p[0], p[1], z) for p in outline], [(p[0], p[1], z + h) for p in outline]])

    def trimmed(self, f, outline, t=0.4, lip=0.13, ch="Primary", rim="Accent", c=0.14, q=None, flat=False):
        """A black plate in a thin gold tray, so its edge shines. A `flat` one lies on armor, so it needs no back."""
        q = q or self.k
        if flat:
            at = lambda d, z: [f @ V((p[0], p[1], z)) for p in inset(outline, d)]
            self.skin(q, rim, [at(-lip, -0.05), at(-lip, t * 0.62)], end=True)
            self.skin(q, ch, [at(0, t * 0.5), at(0, t - c), at(c, t)], end=True)
            return
        self.prism(q, rim, f, inset(outline, -lip), t * 0.62)
        q.slab(ch, f @ Matrix.Translation((0, 0, -0.18)), outline, t + 0.18, c)

    def rimmed(self, q, f, outline, z, wide=0.16, high=0.2, ch="Accent"):
        """A thin gold frame on the edge of an outline."""
        a, b = outline, inset(outline, wide)
        self.skin(q, ch, [[f @ V((p[0], p[1], h)) for p in s] for s, h in ((a, z - 0.05), (a, z + high), (b, z + high), (b, z - 0.05))])

    def window(self, f, outline, z=0.0, tone=sky, frame_=None, stars=5, seed=1):
        """A window that light shows through, in a gold frame, with stars in it."""
        with self.tint(tone):
            bm = self.k.mesh["Glow"]
            edge = [bm.verts.new(f @ V((p[0], p[1], z + 0.15))) for p in outline]
            top = bm.verts.new(f @ V((sum(p[0] for p in outline) / len(edge), sum(p[1] for p in outline) / len(edge), z + 0.2)))
            for i, v in enumerate(edge):
                bm.faces.new((v, edge[(i + 1) % len(edge)], top))
            bm.faces.new(edge[::-1])
        self.rimmed(frame_ or self.k, f, inset(outline, -0.08), z, 0.14, 0.32)
        dice = random.Random(seed)
        mid = sum((V((p[0], p[1])) for p in outline), V((0, 0))) / len(outline)
        with self.tint(HOT):
            for _ in range(stars):
                p = mid.lerp(V(outline[dice.randrange(len(outline))]), dice.uniform(0.1, 0.72))
                r = dice.choice((0.05, 0.07, 0.11))
                self.prism(self.o, "Glow", f, [(p.x + r, p.y), (p.x, p.y + r), (p.x - r, p.y), (p.x, p.y - r)], 0.06, z + 0.17)

    def trace(self, f, pts, z, dots=(0, -1), w=0.09, ch="Accent"):
        """A thin gold line inlaid on a plate, with a stud at its ends. Only close up."""
        o = self.o
        pts = [V((p[0], p[1])) for p in pts]
        for a, b in zip(pts, pts[1:]):
            d = (b - a).normalized() * w / 2
            n = V((-d.y, d.x))
            o.loft(ch, f, [[tuple(p) + (h,) for p in (a - d - n, b + d - n, b + d + n, a - d + n)] for h in (z - 0.04, z + 0.07)])
        for i in dots:
            p = pts[i]
            self.husk(o, ch, f @ V((p.x, p.y, z - 0.03)), f @ V((p.x, p.y, z + 0.13)), [(0, w * 1.8), (1, w * 1.4)], 8, end=True)

    def nut(self, f, x, y, z, r=0.2, ch="Accent"):
        self.bolt(f @ V((x, y, z)), f.to_3x3() @ V((0, 0, 1)), r, ch)

    def vent(self, f, w, h, n, q=None):
        """A dark opening with thick slats."""
        q = q or self.k
        rows = [[f @ V((x, y, z)) for x, y in box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.15)] for z in (-0.05, 0.17)]
        self.skin(q, "Hardware", rows, end=True)
        step = h / (n + 0.6)
        for i in range(n):
            y = -h / 2 + step * (i + 0.8)
            q.slab("Detail", f @ Matrix.Translation((0, y, 0.1)), box(-w * 0.38, -step * 0.26, w * 0.38, step * 0.26), 0.24, 0.05)

    # Round pieces

    def hoop_(self, q, ch, prof, sides=16, turn=0.0):
        """A ring about the bore with a hole in it, from (y, r) points that go around its cross-section."""
        rows = [[tuple(self.at(turn + 360 * i / sides, r, y)) for i in range(sides)] for y, r in prof]
        q.loft(ch, FLAT, [*rows, rows[0]], caps=False)

    def seg(self, q, ch, y0, y1, r0, r1, mid, half, n=2, c=0.0):
        """A piece of a ring around the bore, angles in degrees."""
        prof = [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)] if c else [(y0, r0), (y0, r1), (y1, r1), (y1, r0)]
        q.loft(ch, FLAT, [[tuple(self.at(mid - half + 2 * half * i / n, r, y)) for y, r in prof] for i in range(n + 1)])

    def hose_(self, pts, r=0.3, ch="Detail", every=1.5, collar="Accent", sides=6, smooth=2):
        """A hose with a collar on both ends and at least every `every` studs."""
        path = pipe(self.k, ch, pts, r, sides, smooth)
        gone = every
        for a, b in zip(path, path[1:]):
            gone += (b - a).length
            if gone >= every:
                gone = 0.0
                d = (b - a).normalized()
                spun(self.k if every > 1.2 else self.o, collar, a - d * 0.02, a + d * 0.38, [(0, r * 1.45), (1, r * 1.45)], sides)
        for a, b in ((path[0], path[1]), (path[-1], path[-2])):
            d = (b - a).normalized()
            spun(self.k, "Hardware", a - d * 0.2, a + d * 0.45, [(0, r * 1.75), (1, r * 1.6)], 6)
        # the braid, close up
        long = sum((b - a).length for a, b in zip(path, path[1:]))
        fine = curve([V(p) for p in pts], 6)
        for i in range(int(long / 0.34)):
            x = (i + 0.5) / int(long / 0.34) * (len(fine) - 1)
            a, b = fine[int(x)], fine[min(int(x) + 1, len(fine) - 1)]
            if (b - a).length > 0.01:
                at, d = a.lerp(b, x - int(x)), (b - a).normalized()
                spun(self.o, ch, at - d * 0.07, at + d * 0.07, [(0, r * 1.02), (0.5, r * 1.16), (1, r * 1.02)], 8)
        return path

    def ram(self, a, b, r=0.4, share=0.55):
        """A ram: dark barrel, gold gland, bright rod, and a knuckle at both ends."""
        k, o, a, b = self.k, self.o, V(a), V(b)
        d = (b - a).normalized()
        mid = a.lerp(b, share)
        spun(k, "Hardware", a, mid, [(0, r), (1, r)], 8)
        spun(k, "Accent", mid - d * 0.35, mid + d * 0.15, [(0, r * 1.25), (1, r * 1.25)], 8)
        spun(k, "Detail", mid, b, [(0, r * 0.6), (1, r * 0.6)], 6)
        for e, s in ((a, 1), (b, -1)):
            spun(k, "Accent", e - d * s * 0.15, e + d * s * 0.45, [(0, r * 1.2), (1, r * 1.2)], 6)
        for t in (0.25, 0.42, 0.58, 0.75):
            at = a.lerp(mid, t)
            spun(o, "Detail", at - d * 0.08, at + d * 0.08, [(0, r * 1.0), (0.5, r * 1.15), (1, r * 1.0)], 16)

    def grenade(self, a, b, r, tone, sides=12, nose="Secondary", case="Copper", base=True, sunk=False):
        """A fat grenade: gold case with a dark strap, a burning band, an enamel nose with a gold tip and gold ribs.
        Without a `base`, or `sunk` with all of its case, it sits in a socket that hides them."""
        k, o, a, b = self.k, self.o, V(a), V(b)
        d = (b - a).normalized()
        n = (b - a).length
        if base:
            self.husk(k, "Accent", a, a.lerp(b, 0.09), [(0, r * 0.92), (0.4, r * 1.06), (1, r * 1.06), (1, r * 0.98)], sides, start=True)
            self.husk(k, "Hardware", a, a - d * 0.16, [(0, r * 0.52), (1, r * 0.46)], 8, end=True)
        self.husk(k, case, a.lerp(b, 0.07), a.lerp(b, 0.56), [(0, r), (1, r), (1, r * 0.9)], sides)
        with self.tint(tone):
            self.husk(k, "Glow", a.lerp(b, 0.55), a.lerp(b, 0.63), [(0, r * 0.93), (1, r * 0.93)], sides)
        self.husk(k, nose, a.lerp(b, 0.62), b, [(0, r * 0.9), (0, r), (0.45, r * 0.88), (0.78, r * 0.55), (1, r * 0.28)], sides)
        self.husk(k, "Accent", b - d * n * 0.05, b + d * 0.16, [(0, r * 0.42), (0.6, r * 0.36), (1, r * 0.16)], 8, end=True)
        f = along(a, b)
        # close up: turned grooves, the primer, ribs down the nose, small studs
        for t in (0.47, 0.505) if sunk else (0.2, 0.235, 0.47, 0.505):
            self.husk(o, "Copper", a.lerp(b, t), a.lerp(b, t + 0.022), [(0, r * 0.98), (0.5, r * 1.045), (1, r * 0.98)], 20)
        for i in range(0 if sunk else 12):
            q = f @ Matrix.Rotation(TAU * i / 12, 4, "Z")
            m = frame(q @ V((r * 0.98, 0, n * 0.345)), q.to_3x3() @ V((0, 1, 0)), d)
            o.slab("Copper", m if (m.to_3x3() @ V((0, 0, 1))).dot(q.to_3x3() @ V((1, 0, 0))) > 0 else m @ Matrix.Rotation(math.pi, 4, "Y"), box(-0.26 * r / 1.8, -n * 0.05, 0.26 * r / 1.8, n * 0.05), 0.16, 0.05)
        if not sunk:
            spun(o, "Copper", a - d * 0.06, a + d * 0.12, [(0, r * 0.68), (1, r * 0.72)], 24)
            spun(o, "Accent", a - d * 0.32, a, [(0, r * 0.17), (1, r * 0.19)], 8)
        for i in range(6):
            u = V((math.cos(TAU * i / 6 + 0.2), math.sin(TAU * i / 6 + 0.2), 0))
            way = [f @ (u * r * w + V((0, 0, n * t))) for t, w in ((0.66, 1.0), (0.78, 0.94), (0.88, 0.7), (0.965, 0.42))]
            pipe(o, "Accent", way, 0.06, 4, 1)
            p = f @ (u * r * 0.86 + V((0, 0, -0.02)))
            self.husk(o, "Accent", p + d * 0.08, p - d * 0.1, [(0, r * 0.055), (1, r * 0.06)], 6, end=True)

    def bearing(self, r=4.3, wide=2.7):
        """The round black bearing in the middle of both sides, with a gold crown wheel."""
        k, o = self.k, self.o
        for s in (-1, 1):
            for ch, x0, x1, prof, sides in (
                ("Hardware", r, 5.5, [(0, 0.8), (1, 0.8)], 10),
                ("Accent", 5.2, 5.45, [(0, 0.8), (0, 0.97), (1, 0.97)], 14),
                ("Hardware", 5.4, 6.62, [(0, 0.7), (0, 1), (0.8, 1), (1, 0.88)], 14),
                ("Accent", 6.5, 6.78, [(0, 0.7), (1, 0.66)], 14),
                ("Hardware", 6.6, 6.93, [(0, 0.52), (1, 0.5)], 14),
                ("Accent", 6.8, 7, [(0, 0.31), (1, 0.25)], 8),
            ):
                self.husk(k, ch, (s * x0, 0, 0), (s * x1, 0, 0), [(t, q * wide) for t, q in prof], sides, end=True)
            f = face((s * 6.55, 0, 0), Y, Z, (s, 0, 0))
            for i in range(24):
                q = f @ Matrix.Rotation(TAU * i / 24, 4, "Z")
                self.prism(o, "Accent", q @ Matrix.Translation((wide * 0.68, 0, 0)), [(0, -0.14), (0.26, -0.07), (0.26, 0.07), (0, 0.14)], 0.18)
            for i in range(8):
                t = TAU * i / 8 + 0.39
                self.bolt(f @ V((math.cos(t) * wide * 0.59, math.sin(t) * wide * 0.59, 0.2)), (s, 0, 0), 0.14, "Detail")
            for i in range(16):
                q = Matrix.Rotation(TAU * i / 16 + 0.1, 4, "X")
                e = q @ V((0, 0, 1))
                o.slab("Detail", face(V((s * 5.92, 0, 0)) + e * (wide - 0.04), (1, 0, 0), q @ V((0, 1, 0)), e), box(-0.3, -0.2, 0.3, 0.2, 0.08), 0.14, 0.04)
                o.slab("Hardware", face(V((s * 5.92, 0, 0)) + e * (wide + 0.06), (1, 0, 0), q @ V((0, 1, 0)), e), box(-0.17, -0.09, 0.17, 0.09), 0.08, 0.02)

    def anchor(self, at):
        """A mesh of only kept shapes and ornaments keeps its ornaments in the far model, as torn bits. A small plain block that hides
        inside the core, of each such color, lets the far model drop them."""
        for ch in ("Hardware", "Detail", "Accent", "Primary", "Secondary"):
            self.m.slab(ch, Matrix.Translation(at), box(-0.4, -0.4, 0.4, 0.4), 0.7, 0.05)
        with self.tint(NIGHT):
            self.m.slab("Glow", Matrix.Translation(at), box(-0.4, -0.4, 0.4, 0.4), 0.7, 0.05)


# ---- the rings

# The middle of each ring, half its width, and its inner and outer radius. They stand evenly, with open air between them.
RINGS = [(-4.6, 0.7, 3.55, 4.65), (-0.25, 0.7, 3.55, 4.65), (4.1, 0.7, 3.55, 4.65), (8.45, 0.7, 3.55, 4.7), (12.8, 0.85, 3.75, 5.35)]
BEAMS = (45, 135, 225, 315)


def stone(g, n, deg):
    """One piece of a ring, like a stone of an arch: black, with gold lines around it, a window or a gold thorn."""
    k, o = g.k, g.o
    y, w, r0, r1 = RINGS[n]
    mouth, beam = n == 4, deg in BEAMS
    thorn = not beam and (n > 1 or deg % 180 == 90)  # not where the arms of the yoke pass
    half = math.tan(math.radians(20.6))
    wi, wo, cut = r0 * half, r1 * half, 0.42
    e = g.out(deg)
    t = V((-e.z, 0, e.x))
    shape = [(-wi, r0), (wi, r0), (wo, r1 - cut), (wo - cut, r1), (cut - wo, r1), (-wo, r1 - cut)]
    f = frame((0, y - w, 0), t, e)
    k.loft("Primary", f, [[(p[0], p[1], h) for p in inset(shape, d)] for d, h in ((0, 0), (0, 2 * w - 0.14), (0.14, 2 * w))])
    for at in (0.17, 2 * w - 0.31):
        # only where one can see it: over the crown and its two cut edges
        bm = k.mesh["Accent"]
        low, top = ([bm.verts.new(f @ V((p.x, p.y, h))) for p in inset(shape, -0.08)[2:]] for h in (at, at + 0.14))
        for i in range(3):
            bm.faces.new((low[i], low[i + 1], top[i + 1], top[i]))
    front, back = frame((0, y + w, 0), t, e), frame((0, y - w, 0), -t, e)
    crown = g.face(deg, r1, y)
    a, b = wo - cut - 0.2, w - 0.38
    if thorn:
        # a gold thorn in a black socket, swept to the front
        long = 1.45 if mouth else 1.0
        rows = [(-0.12, -0.75 * w, 0.55 * w, 0.44), (long * 0.45, -0.15 * w, 0.67 * w, 0.27), (long, 0.9 * w, 1.02 * w, 0.05)]
        g.skin(k, "Accent", [[crown @ V((x, v, h)) for x, v in ((-u, v0), (u, v0), (u, v1), (-u, v1))] for h, v0, v1, u in rows], True, True)
        o.slab("Hardware", crown, box(-0.62, -0.9 * w, 0.62, 0.72 * w, 0.2), 0.16, 0.05)
        for s in (-1, 1):
            for v in (-0.5, 0.5):
                g.nut(crown, s * (a - 0.12), v * 1.3 * b, 0.2, 0.13)
            o.slab("Primary", crown @ Matrix.Translation((s * (a - 0.12), 0, 0)), box(-0.24, -b - 0.02, 0.24, b + 0.02, 0.1), 0.2, 0.06)
    else:
        g.window(crown, box(-a, -b, a, b), 0, stars=4, seed=round(deg * 7 + y * 31) % 9973)
    lo, hi = r0 + 0.26, r1 - 0.36
    wl, wh = lo * half - 0.34, hi * half - 0.36
    slit = [(-wl, lo), (wl, lo), (wh, hi), (-wh, hi)]
    for side, plane, lit_ in ((1, front, n < 4), (-1, back, True)):
        if beam and lit_:
            # the gold cup that a beam comes out of
            at, way = V(plane @ V((0, (r0 + r1) / 2, 0))), V((0, side, 0))
            g.husk(k, "Accent", at - way * 0.05, at + way * 0.34, [(0, 0.56), (1, 0.44)], 5, end=True)
            for s in (-1, 1):
                g.trace(plane, [(s * 0.62, (r0 + r1) / 2), (s * (wi - 0.2), (r0 + r1) / 2)], 0, (0,), 0.08)
        else:
            g.window(plane, slit, 0, stars=3, seed=round(deg * 3 + y * 17 + side) % 9973, frame_=k if side > 0 or mouth else o)
        for s in (-1, 1):
            g.bolt(plane @ V((s * (wo - 0.36), r1 - 0.58, 0)), (0, side, 0), 0.13, "Accent")


def rings(g):
    k, o = g.k, g.o
    joint = lambda at: blend([VIOLET, LILAC], 0.5 + noise.noise(at * 0.7))
    for n, (y, w, r0, r1) in enumerate(RINGS):
        # what holds the pieces of a ring together: a hoop of light in their joints, clamped in dark steel
        with g.tint(joint):
            g.hoop_(k, "Glow", [(y - w + 0.4, r0 + 0.45), (y - w + 0.4, r1 - 0.5), (y + w - 0.4, r1 - 0.5), (y + w - 0.4, r0 + 0.45)], 8, 22.5)
        for i in range(8):
            deg = 45 * i
            stone(g, n, deg)
            g.seg(o, "Hardware", y - 0.3, y + 0.3, r0 + 0.1, r1 - 0.38, deg + 22.5, 1.7, 1)
            g.bolt(g.at(deg + 22.5, r1 - 0.42, y), g.out(deg + 22.5), 0.12, "Accent")
            # the inner side of a ring: a dark coil shoe with gold cheeks
            f = face(g.at(deg, r0, y), (-g.out(deg).z, 0, g.out(deg).x), Y, -g.out(deg))
            o.slab("Hardware", f, box(-0.72, -w + 0.16, 0.72, w - 0.16, 0.16), 0.14, 0.05)
            for s in (-1, 0, 1):
                o.slab("Detail" if s else "Accent", f @ Matrix.Translation((s * 0.42, 0, 0.1)), box(-0.13, -w + 0.3, 0.13, w - 0.3, 0.05), 0.12, 0.04)
    # four thick beams from ring to ring: all that holds them in a line
    for (y, w, r0, r1), (y2, w2, q0, q1) in zip(RINGS, RINGS[1:]):
        for deg in BEAMS:
            a, b = g.at(deg, (r0 + r1) / 2, y + w + 0.2), g.at(deg, (q0 + q1) / 2, y2 - w2 - 0.2)
            with g.tint(lambda at: blend([HOT, VIOLET, HOT], (at - a).length / (b - a).length)):
                g.husk(k, "Glow", a, b, [(0, 0.38), (0.5, 0.22), (1, 0.38)], 4)
    # the bore: a dark sleeve no deeper than the mouth ring, with gold rifling, and the lip of the mouth
    y, w, r0, r1 = RINGS[-1]
    g.skin(k, "Hardware", [[g.at(22.5 * i, r, u) for i in range(16)] for u, r in ((y - w - 0.06, r0 + 0.3), (y - w - 0.06, r0 - 0.24), (y + 0.4, r0 - 0.24), (y + 0.4, r0 + 0.1))])
    for i in range(16):
        g.seg(o, "Accent" if i % 2 else "Detail", y - w + 0.08, y - 0.1, r0 - 0.38, r0 - 0.24, 22.5 * i + 11.25, 1.8 if i % 2 else 3.4, 1)
    lip = lambda ch, u, long, q: g.skin(k, ch, [[g.at(22.5 * i, x, v) for i in range(16)] for v, x in ((u, r0 + 0.1), (u, q), (u + long, q), (u + long, r0 + 0.1))])
    lip("Accent", y + 0.4, 0.34, r0 - 0.3)
    with g.tint(VIOLET):
        lip("Glow", y + 0.02, 0.28, r0 - 0.34)


# ---- the burning seed


def seed(g):
    """The grenade: a white heart in a cracked violet shell, a black cup with short claws behind it, and flames that blow back."""
    k, o = g.k, g.o
    # the heart: white where the shell is open, violet at both ends
    line = [(2.6, 2.2), (4.2, 2.6), (5.6, 2.72), (7.0, 2.66), (8.4, 2.38), (9.6, 1.95), (10.7, 1.35), (11.45, 0.75), (11.9, 0.2)]
    at_ = lambda y: next(p[1] + (q[1] - p[1]) * (y - p[0]) / (q[0] - p[0]) for p, q in zip(line, line[1:]) if y <= q[0])
    with g.tint(lambda at: blend([VIOLET, LILAC, HOT, HOT, HOT, HOT, HOT, LILAC, VIOLET], (at.y - 2.6) / 9.6)):
        g.lathe(k, "Glow", line, 14)
    # the shell: thick violet scales in rows like on a hand grenade, light at their edges
    for row, (y0, y1, n, gap) in enumerate(((4.7, 5.95, 8, 4.6), (6.4, 7.55, 8, 5.0), (8.0, 9.1, 8, 6.2), (9.5, 10.6, 4, 17))):
        for i in range(n):
            deg = 360 * (i + 0.5 * (row % 2)) / n
            h = 180 / n - gap
            tone = lambda at: blend([LILAC, VIOLET, DEEP2], (math.hypot(at.x, at.z) - at_(at.y)) / 0.3)  # noqa: B023
            tops = [[tuple(g.at(deg + s * (h - 2.4), at_(u) + 0.3, u)) for s in (-1, 0, 1)] for u in (y0 + 0.2, y1 - 0.2)]
            foot = [[tuple(g.at(deg + s * h, at_(u) - 0.04, u)) for s in (-1, 0, 1)] for u in (y0, y1)]
            with g.tint(tone):
                bm = k.mesh["Glow"]
                (a, b), (c, d) = ([[bm.verts.new(v) for v in x] for x in half] for half in (tops, foot))
                for quad in (
                    *((a[j], b[j], b[j + 1], a[j + 1]) for j in (0, 1)),
                    *((c[j], a[j], a[j + 1], c[j + 1]) for j in (0, 1)),
                    *((b[j], d[j], d[j + 1], b[j + 1]) for j in (0, 1)),
                    (c[0], d[0], b[0], a[0]),
                    (a[2], b[2], d[2], c[2]),
                ):
                    bm.faces.new(quad)
    # the cup: black, a gold rim, and six short claws
    g.lathe(k, "Primary", [(1.5, 1.5), (1.7, 2.3), (2.6, 2.75), (3.4, 2.9), (3.4, 2.4)], 12)
    g.skin(k, "Accent", [[g.at(30 * i, q, u) for i in range(12)] for u, q in ((3.06, 2.7), (3.06, 3.06), (3.44, 3.06), (3.44, 2.45))])
    g.lathe(k, "Hardware", [(1.1, 0.9), (1.55, 1.7)], 8)
    for i in range(6):
        deg = 60 * i + 30
        claw = [(3.3, 2.82, 13), (4.0, 2.92, 9.5), (5.1, 2.98, 1.2)]
        shell_(k, "Accent", [(y, r - 0.4, r - 0.04, deg, h + 2.6) for y, r, h in claw], 1)
        shell_(k, "Primary", [(y - 0.1, r - 0.3, r + 0.1, deg, h) for y, r, h in claw], 1)
        g.bolt(g.at(deg, 3.0, 3.7), g.out(deg), 0.15, "Accent")
        g.bolt(g.at(deg + 30, 2.6, 2.45), g.out(deg + 30), 0.15, "Accent")
        o.slab("Hardware", g.face(deg, 2.42, 2.4), box(-0.5, -0.28, 0.5, 0.28, 0.1), 0.24, 0.05)
    # the tail: flames that blow back from the cup, long and short in turn
    for i in range(4):
        long, r0 = 3.4 if i % 2 else 2.5, 1.55
        way = [(1.75 - long * u, r0 + 0.5 * math.sin(u * 2.2) - 0.75 * u * u, 90 * i + 45 + 50 * u, 20 * (1 - u) ** 0.7 + 0.6) for u in (0, 0.3, 0.65, 1)]
        with g.tint(lambda at: blend([HOT, LILAC, VIOLET, VIOLET], (1.8 - at.y) / 3.4)):
            shell_(k, "Glow", [(y, r - 0.2, r + 0.2, a, h) for y, r, a, h in way], 1)
    # four short thick beams from the third ring hold it in the middle
    y, _, r0, _ = RINGS[2]
    for deg in BEAMS:
        a, b = g.at(deg, r0 + 0.05, y), g.at(deg, 2.5, y)
        with g.tint(HOT):
            g.husk(k, "Glow", a, b, [(0, 0.34), (1, 0.2)], 4)


# ---- the breech


def shell_(q, ch, stations, n=4):
    """A thick curved plate about the bore. Each station is (y, r_in, r_out, middle angle, half angle) in degrees."""
    made = []
    for y, ri, ro, mid, half in stations:
        angles = [math.radians(mid - half + 2 * half * i / n) for i in range(n + 1)]
        made.append([(math.cos(a) * ro, y, math.sin(a) * ro) for a in angles] + [(math.cos(a) * ri, y, math.sin(a) * ri) for a in reversed(angles)])
    q.loft(ch, FLAT, made)


def breech(g):
    k, o = g.k, g.o
    g.lathe(k, "Hardware", [(-12.4, 2.5), (-6.3, 2.5)], 8, 22.5)
    # the plate that sends out the first beams
    g.ring(k, "Primary", -6.9, -5.95, 3.15, 1.2, sides=8, c=0.25)
    g.ring(o, "Accent", -6.55, -6.3, 3.3, 2.4, sides=8, c=0.06)
    with g.tint(lambda at: blend([HOT, LILAC, VIOLET, NIGHT], math.hypot(at.x, at.z) / 2.0)):
        k.loft("Glow", FLAT, [[tuple(g.at(30 * i, r, y)) for i in range(12)] for r, y in ((1.6, -6.4), (1.45, -5.85), (0.55, -5.5))])
    # the thread of light that the seed hangs on
    with g.tint(lambda at: blend([HOT, LILAC, VIOLET, LILAC, HOT], (at.y + 5.6) / 6.8)):
        g.husk(k, "Glow", (0, -5.6, 0), (0, 1.2, 0), [(0, 0.75), (0.25, 0.36), (0.5, 0.28), (0.75, 0.36), (1, 0.8)], 6)
    for deg in BEAMS:
        a, b = g.at(deg, 2.55, -5.9), g.at(deg, 3.9, RINGS[0][0] - RINGS[0][1] - 0.1)
        spun(k, "Accent", g.at(deg, 2.5, -6.1), a.lerp(b, 0.2), [(0, 0.5), (1, 0.36)], 6)
        with g.tint(lambda at: blend([HOT, LILAC], 0.5)):
            spun(k, "Glow", a, b, [(0, 0.24), (1, 0.24)], 4)
    for i in range(8):
        g.bolt(g.at(45 * i, 2.75, -5.95), Y, 0.17, "Accent")
    # glowing slots of the engine between the grenades
    for y in (-11.4, -10.2, -9.0, -7.8):
        g.hoop_(o, "Detail", [(y - 0.16, 2.4), (y - 0.16, 2.72), (y + 0.16, 2.72), (y + 0.16, 2.4)], 16)
    for i in range(8):
        a = 45 * i + 22.5
        pipe(o, "Hardware", [g.at(a, 2.9, -12.2), g.at(a, 3.25, -11.2), g.at(a, 3.3, -8.4), g.at(a, 2.75, -6.8)], 0.26, 8, 3)
        for y in (-11.3, -10.3, -9.3, -8.3):
            g.husk(o, "Detail", g.at(a, 3.27, y - 0.12), g.at(a, 3.27, y + 0.12), [(0, 0.26), (0, 0.36), (1, 0.36), (1, 0.26)], 10)
        for y in (-10.8, -9.8, -8.8):
            g.husk(o, "Hardware", g.at(a, 3.27, y - 0.1), g.at(a, 3.27, y + 0.1), [(0, 0.26), (0.5, 0.33), (1, 0.26)], 10)


def feed(g):
    """Four fat grenades around the breech, each in two black and gold claws."""
    k, o = g.k, g.o
    for i in range(4):
        deg = 45 + 90 * i
        r, big = 5.25, 1.88
        a, b = g.at(deg, r, -13.35), g.at(deg, r, -5.75)
        g.grenade(a, b, big, lambda at: blend([VIOLET, LILAC], 0.6 + noise.noise(at)))
        for y0 in (-12.2, -9.95):
            f = frame(g.at(deg, r, y0), (-g.out(deg).z, 0, g.out(deg).x), g.out(deg))
            # the strap around the grenade
            arcs = [math.radians(t) for t in range(-130, 311, 40)]
            q = lambda rr, z: [(math.cos(t) * rr, math.sin(t) * rr, z) for t in arcs]
            k.loft("Hardware", f, [q(big + 0.24, 0), q(big + 0.24, 0.72)])
            g.prism(o, "Accent", f, [(math.cos(t) * (big + 0.3), math.sin(t) * (big + 0.3)) for t in arcs], 0.14, 0.08)
            g.prism(o, "Accent", f, [(math.cos(t) * (big + 0.3), math.sin(t) * (big + 0.3)) for t in arcs], 0.14, 0.5)
            # its foot on the breech and the lock on its outer side
            g.prism(k, "Primary", f, [(-1.0, 2.2 - r), (1.0, 2.2 - r), (1.25, 0.6 - big), (-1.25, 0.6 - big)], 0.6, 0.06)
            top = g.face(deg, r + big + 0.16, y0 + 0.36)
            g.trimmed(top, box(-0.66, -0.44, 0.66, 0.44), 0.34, 0.1, c=0.12, flat=True)
            g.nut(top, 0, 0, 0.34, 0.2)
            for s in (-1, 1):
                at = f @ V((s * (big + 0.2), 0, 0.36))
                g.bolt(at, f.to_3x3() @ V((s, 0, 0)), 0.17, "Accent")


def fins(g):
    """Above and below: a black blade with a window full of stars on both sides, swept back."""
    k, o = g.k, g.o
    for deg in (90, 270):
        e = g.out(deg)
        for s in (-1, 1):
            f = face((s * 0.52, 0, 0), Y, e, (s, 0, 0))
            m = 1 if f.col[0].y > 0 else -1
            shape = [(-7.4, 2.3), (-8.3, 4.3), (-10.4, 5.95), (-13.8, 6.8), (-13.0, 5.0), (-12.6, 2.3)]
            pts = [(y * m, r) for y, r in shape]
            pts = pts if m > 0 else pts[::-1]
            if s > 0:
                g.prism(k, "Accent", f, inset(pts, -0.1), 0.3, -0.67)
            k.slab("Primary", f @ Matrix.Translation((0, 0, -0.3)), pts, 0.36, 0.12)
            glass = [(-8.75, 3.7), (-10.5, 5.1), (-12.2, 5.6), (-11.9, 4.6), (-11.7, 3.7)]
            glass = [(y * m, r) for y, r in glass]
            g.window(f, glass if m > 0 else glass[::-1], 0.06, stars=14, seed=5 + s)
            for y, r in ((-8.2, 3.4), (-9.2, 4.6), (-12.9, 6.1), (-12.3, 3.1)):
                g.nut(f, y * m, r, 0.06, 0.17)
            g.trace(f, [(-8.6 * m, 3.15), (-11.6 * m, 3.15)], 0.06)
        k.slab("Hardware", g.face(deg, 2.2, -9.4), box(-0.95, -3.0, 0.95, 3.0), 0.75, 0.1)


def arms(g):
    """The yoke: two arms from the breech to the bearings. They carry the middle ring, and the other rings hang free."""
    k, o = g.k, g.o
    for s in (-1, 1):
        f = face((s * 4.85, 0, 0), Y, Z, (s, 0, 0))
        m = 1 if f.col[0].y > 0 else -1
        turn = lambda pts: [(y * m, z) for y, z in (pts if m > 0 else pts[::-1])]
        shape = turn([(-12.6, -0.95), (-11.8, -1.45), (-7.0, -1.35), (-3.4, -1.75), (0, -1.75), (0, 1.75), (-3.4, 1.75), (-7.0, 1.35), (-11.8, 1.45), (-12.6, 0.95)])
        g.trimmed(f, shape, 0.75, 0.12, c=0.2)
        g.window(f, turn([(-6.6, -0.55), (-3.5, -0.8), (-3.1, 0), (-3.5, 0.8), (-6.6, 0.55)]), 0.75, stars=9, seed=21 + s)
        g.vent(f @ Matrix.Translation((-9.2 * m, 0, 0.72)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 1.5, 3.0, 4)
        for y, z in ((-12.0, 0.75), (-7.2, 0.85), (-7.2, -0.85), (-12.0, -0.75)):
            g.nut(f, y * m, z, 0.75, 0.2)
        for z in (-1, 1):
            g.trace(f, [(-6.4 * m, z * 0.98), (-3.4 * m, z * 1.3), (-2.8 * m, z * 1.3)], 0.75)
            for i in range(12):  # cooling ribs on its upper and lower edge
                y = -11.6 + 0.72 * i
                edge = 1.44 - 0.02 * (y + 11.8) if y < -7 else 1.35 + 0.111 * (y + 7)
                o.slab("Detail" if i % 4 else "Accent", face((s * 5.2, y, z * (edge + 0.03)), Y, X, (0, 0, z)), box(-0.17, -0.24, 0.17, 0.24, 0.05), 0.2, 0.05)
        # the root of the arm, between two grenades
        k.slab("Hardware", face((s * 2.2, -10.0, 0), Y, Z, (s, 0, 0)), box(-1.9, -1.25, 1.9, 1.25), 2.8, 0.1)
        for y in (-11.2, -9.6):
            o.slab("Detail", face((s * 3.2, y, 0), Y, X, (0, 0, 1)) @ Matrix.Translation((0, 0, -1.4)), box(-0.4, -0.7, 0.4, 0.7, 0.1), 2.8, 0.06)
        # the middle ring sits on the bearing
        k.slab("Primary", face((s * 4.3, 0, 0), Y, Z, (s, 0, 0)), box(-1.5, -1.5, 1.5, 1.5, 0.5), 0.45, 0.1)


def well(g):
    """The back: a small black hole in a gold ring. Light runs into it in a swirl."""
    k, o = g.k, g.o
    y = -12.95
    g.ring(k, "Primary", y - 0.5, y + 0.9, 3.45, 2.3, sides=8, c=0.3)
    g.hoop_(k, "Accent", [(y - 0.3, 2.35), (y - 0.75, 2.4), (y - 0.75, 2.95), (y - 0.3, 3.05)], 16)
    k.loft("Hardware", FLAT, [[tuple(g.at(22.5 * i, 2.5, q)) for i in range(16)] for q in (y + 0.3, y + 0.05)])
    c = V((0, y - 0.05, 0))
    spun(k, "Hardware", c + V((0, 0.9, 0)), c - V((0, 0.92, 0)), [(0.45, 1.1), (0.7, 1.0), (0.87, 0.72), (0.97, 0.36), (1, 0.12)], 10)
    with g.tint(lambda at: blend([HOT, LILAC, VIOLET], (math.hypot(at.x, at.z) - 1.05) * 2.8)):
        g.hoop_(k, "Glow", [(y + 0.05, 1.0), (y - 0.22, 1.1), (y - 0.22, 1.32), (y + 0.05, 1.4)], 12)
    for i in range(5):
        way = [(1.3 + 1.05 * u, 72 * i + 110 * u, 0.2 * (1 - u) ** 0.6 + 0.05) for u in (0, 0.33, 0.66, 1)]
        with g.tint(lambda at: blend([LILAC, VIOLET, VIOLET, NIGHT], (math.hypot(at.x, at.z) - 1.2) / 1.1)):
            k.loft("Glow", FLAT, [[tuple(g.at(a, r - w, y + 0.1)), tuple(g.at(a, r - w, y - 0.12)), tuple(g.at(a, r + w, y - 0.12)), tuple(g.at(a, r + w, y + 0.1))] for r, a, w in way])
    for i in range(8):
        g.bolt(g.at(45 * i, 3.2, y - 0.5), (0, -1, 0), 0.17, "Accent")
    for i in range(24):
        f = frame(g.at(15 * i, 2.68, y - 0.72), (-g.out(15 * i).z, 0, g.out(15 * i).x), -g.out(15 * i))
        f = f if (f.to_3x3() @ V((0, 0, 1))).y < 0 else frame(g.at(15 * i, 2.68, y - 0.72), (g.out(15 * i).z, 0, -g.out(15 * i).x), -g.out(15 * i))
        o.slab("Hardware", f, box(-0.05, -0.2 if i % 3 else -0.28, 0.05, 0.2 if i % 3 else 0.28), 0.08, 0.02)


def build():
    g = Rig("ForbiddenLauncher", PAINTS, MESHES)
    rings(g)
    seed(g)
    breech(g)
    feed(g)
    fins(g)
    arms(g)
    well(g)
    g.bearing(4.6)
    g.anchor((0, -9.4, 0))
    return g.b
