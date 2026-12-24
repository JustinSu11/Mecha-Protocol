"""Grenadier: a long army bazooka with one wide open tube, a flared back and an open rack magazine that shows three fat grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V

GRADE = "Military"
MUZZLE = (0, 13.9, -1.0)
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 8950

Z0 = -1.0  # the bore
C8 = math.cos(math.pi / 8)


def E(deg):
    a = math.radians(deg)
    return V(math.cos(a), 0, math.sin(a))


def build():
    b = Remake("MilitaryLauncher", (14, 28, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    k = b.node("keep", soft=0)

    def ring8(ch, stations, ri):
        """An octagonal thick ring: (y, r) along the outside, ri inside."""
        def o(y, r):
            return [(math.cos(math.radians(22.5 + 45 * i)) * r, y, Z0 + math.sin(math.radians(22.5 + 45 * i)) * r) for i in range(8)]

        y0, y1 = stations[0][0], stations[-1][0]
        p.loft(ch, FLAT, [o(y, r) for y, r in stations] + [o(y1, ri), o(y0, ri), o(*stations[0])], False)

    def band(ch, y0, y1, r, ri, c=0.18):
        ring8(ch, [(y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c)], ri)

    def lathe(ch, prof, sides=16, x=0.0, z=Z0):
        p.loft(ch, FLAT, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    def face_at(deg, d, y):
        """A frame on the tube: u goes around, v goes along y."""
        return FR(E(deg) * d + V(0, y, Z0), E(deg), Y)

    def bolt(at, n, r=0.31, q=p):
        """A flush bolt. Those that draw a ring are kept whole in the far model."""
        a, n = V(*at), V(*n).normalized()
        spun(q, "Detail", a - n * 0.08, a + n * 0.16, [(0, r), (1, r * 0.75)], 6)

    def bolts(f, pts, z):
        n = f.to_3x3() @ V(0, 0, 1)
        for u, v in pts:
            bolt(f @ V(u, v, z), n)

    def plate(deg, d, y0, y1, w, ch="Primary", t=0.4, pad="Secondary", bolted=True):
        L = y1 - y0
        f = face_at(deg, d, (y0 + y1) / 2)
        c = min(w, L) * 0.22
        p.slab(ch, f, box(-w / 2, -L / 2, w / 2, L / 2, c), t, 0.14)
        if pad:
            p.slab(pad, f @ Matrix.Translation((0, 0, t - 0.05)), box(-w * 0.26, -L * 0.3, w * 0.26, L * 0.3, 0.25), 0.22, 0.08)
        if bolted:
            bolts(f, [(sx * (w / 2 - 0.42), sy * (L / 2 - 0.55)) for sx in (-1, 1) for sy in (-1, 1)], t)
        return f

    def latch(f, s=1.0):
        """A quick latch, big enough for the game model: base, lever and keeper along v."""
        p.slab("Hardware", f, box(-0.55 * s, -1.0 * s, 0.55 * s, 1.0 * s, 0.15), 0.22 * s, 0.05)
        p.slab("Detail", f @ Matrix.Translation((0, -0.35 * s, 0.18 * s)), box(-0.3 * s, -0.55 * s, 0.3 * s, 0.65 * s, 0.12), 0.34 * s, 0.1)
        spun(p, "Hardware", f @ V(-0.55 * s, 0.6 * s, 0.34 * s), f @ V(0.55 * s, 0.6 * s, 0.34 * s), [(0, 0.2 * s), (1, 0.2 * s)], 8)

    def eye(at, up, s=1.0):
        at, up = V(*at), V(*up).normalized()
        spun(p, "Hardware", at - up * 0.15, at + up * 0.35 * s, [(0, 0.55 * s), (0.7, 0.55 * s), (1, 0.4 * s)], 10)
        c = at + up * 0.75 * s
        p.loop("Detail", [c + V(0, 1, 0) * math.cos(TAU * i / 10) * 0.52 * s + up * math.sin(TAU * i / 10) * 0.52 * s for i in range(10)], 0.17 * s, 6)

    def number(f, z):
        """A bone white stencil "05" of plain boxes, which the far model keeps."""
        with k.readable(f):
            for x, segments in ((-0.95, "abcdef"), (0.15, "afgcd")):
                bars = dict(
                    a=(0.08, 1.22, 0.72, 1.45), g=(0.08, 0.61, 0.72, 0.84), d=(0.08, 0.0, 0.72, 0.23), f=(0.0, 0.76, 0.23, 1.38),
                    b=(0.57, 0.76, 0.8, 1.38), e=(0.0, 0.07, 0.23, 0.69), c=(0.57, 0.07, 0.8, 0.69),
                )
                for s in segments:
                    x0, y0, x1, y1 = bars[s]
                    pts = box(x + x0, y0 - 0.72, x + x1, y1 - 0.72)
                    k.loft("Accent", f, [[(u, v, h) for u, v in pts] for h in (z - 0.04, z + 0.07)])

    # ---- the tube: a dark core, open and deep at both ends
    band("Hardware", -10.2, 2.4, 2.75, 1.9, 0.05)
    hoop(p, "Hardware", 2.4, 13.9, 2.5, 2.95, 0.05, 20, FLAT @ Matrix.Translation((0, 0, Z0)))
    lathe("Hardware", [(2.3, 2.6), (2.7, 2.6)], 20)

    # ---- the flared back: an olive bell with buttress fins and a heavy rim
    bell = [(-13.6, 4.95), (-12.8, 4.25), (-11.4, 3.05), (-10.3, 2.7)]
    tube(p, "Primary", [(y, r) for y, r in bell] + [(-10.3, 2.0), (-11.8, 2.2), (-13.6, 3.9)], 16, Matrix.Translation((0, 0, Z0)))
    tube(p, "Hardware", [(-13.75, 3.95), (-11.8, 2.2), (-10.2, 2.0), (-10.2, 1.75), (-11.8, 1.95), (-13.75, 3.65)], 16, Matrix.Translation((0, 0, Z0)))
    hoop(p, "Secondary", -12.4, -12.0, 3.2, 4.1, 0.1, 16, Matrix.Translation((0, 0, Z0)))
    band("Secondary", -14.0, -13.15, 5.55, 3.85, 0.25)
    hoop(p, "Detail", -13.88, -13.55, 3.7, 4.15, 0.08, 16, Matrix.Translation((0, 0, Z0)))
    lathe("Hardware", [(-11.6, 2.35), (-10.3, 2.35)])
    for i in range(8):
        a = 45 * i
        n = E(a)
        side = FR(n * 3.0 + V(0, 0, Z0), (-n.z, 0, n.x), n)  # u runs along y or against it, v points out
        sg = 1 if (side.to_3x3() @ V(1, 0, 0)).y > 0 else -1
        pts = [(sg * -13.35, 0.2), (sg * -13.3, 2.05), (sg * -12.7, 1.85), (sg * -10.5, 0.05), (sg * -10.5, -0.4), (sg * -11.6, -0.4)]
        if sg < 0:
            pts = pts[::-1]
        p.slab("Secondary", side @ Matrix.Translation((0, 0, -0.25)), pts, 0.5, 0.12)
        bolt(E(a + 22.5) * 4.95 + V(0, -13.9, Z0), (0, -1, 0), 0.31)

    # ---- rear clamp collar with four quick latches
    band("Secondary", -9.9, -8.8, 3.75, 2.6, 0.3)
    band("Accent", -8.8, -8.5, 3.35, 2.6, 0.08)
    for a in (0, 90, 180, 270):
        latch(face_at(a, 3.55 * C8, -9.35), 0.85)

    # ---- rear sleeve: faceted olive plates with exact gaps over the dark tube
    for a in (0, 90, 180, 270):
        plate(a, 2.65, -8.25, -3.6, 2.4, t=0.45)
    for a in (45, 135, 225, 315):
        f = face_at(a, 2.65, -5.9)
        p.slab("Secondary", f, box(-0.75, -2.3, 0.75, 2.3, 0.35), 0.34, 0.1)
        for i in range(4):
            p.slab("Hardware", f @ Matrix.Translation((0, -1.65 + i * 1.1, 0.3)), box(-0.6, -0.27, 0.6, 0.27, 0.12), 0.2, 0.06)
    # cooling fins in the gap
    for i in range(3):
        y = -3.35 + i * 0.66
        hoop(p, "Detail" if i == 1 else "Hardware", y, y + 0.34, 2.65, 3.6, 0.09, 16, Matrix.Translation((0, 0, Z0)))

    # ---- the middle: receiver band that carries the bearings
    band("Primary", -1.5, 1.7, 3.8, 2.6, 0.35)
    band("Secondary", 1.9, 2.5, 3.6, 3.0, 0.1)
    for a in (45, 135, 225, 315):
        f = face_at(a, 3.8 * C8, 0.1)
        p.slab("Secondary", f, box(-0.95, -1.25, 0.95, 1.25, 0.35), 0.24, 0.08)
        bolts(f, [(-0.45, -0.65), (0.45, 0.65), (-0.45, 0.65), (0.45, -0.65)], 0.24)
    for s in (-1, 1):
        # bracket plate, then the round black bearing to the mech
        f = FR((s * 3.5, 0, -0.1), (s, 0, 0), Z)
        p.slab("Secondary", f, box(-2.95, -3.0, 2.95, 3.0, 1.3), 0.9, 0.25)
        bolts(f, [(sx * 2.4, sy * 1.7) for sx in (-1, 1) for sy in (-1, 1)], 0.9)
        spun(p, "Hardware", (s * 4.2, 0, 0), (s * 6.7, 0, 0), [(0, 2.8), (0.3, 2.8), (0.36, 2.45), (0.62, 2.45), (0.68, 2.8), (0.92, 2.8), (1, 2.6)], 20)
        hoop(p, "Detail", 6.55, 6.88, 1.45, 2.15, 0.08, 20, Matrix.Rotation(-s * math.pi / 2, 4, "Z"))
        spun(p, "Accent", (s * 6.6, 0, 0), (s * 7.0, 0, 0), [(0, 1.0), (0.7, 1.0), (1, 0.8)], 6)
        for i in range(6):
            t = TAU * i / 6
            bolt((s * 6.82, math.cos(t) * 1.8, math.sin(t) * 1.8), (s, 0, 0), 0.31, k if i % 3 == 0 else p)

    # ---- front sleeve: ribbed heat cover in two exact halves and a bone band
    for y0, y1 in ((2.75, 5.2), (5.55, 8.0)):
        band("Primary", y0, y1, 3.55, 3.0, 0.3)
        for a in (0, 180, 270):
            f = face_at(a, 3.55 * C8, (y0 + y1) / 2)
            p.slab("Hardware", f, box(-1.15, -0.95, 1.15, 0.95, 0.3), 0.14, 0.03)
            for i in (-1, 0, 1):
                p.slab("Secondary", f @ Matrix.Translation((0, i * 0.6, 0.1)), box(-0.95, -0.2, 0.95, 0.2, 0.08), 0.24, 0.08)
    band("Accent", 5.2, 5.55, 3.35, 3.0, 0.05)

    # ---- the mouth: a thick faceted sleeve, a front ring and the deep bore
    band("Hardware", 8.0, 8.6, 3.5, 3.0, 0.05)
    ring8("Primary", [(8.45, 3.8), (8.95, 4.2), (12.2, 4.2), (12.7, 3.85)], 2.9)
    band("Hardware", 12.6, 13.0, 3.6, 2.9, 0.05)
    ring8("Secondary", [(12.9, 3.85), (13.2, 4.15), (13.75, 4.15), (13.98, 3.9)], 2.9)
    hoop(p, "Accent", 13.8, 14.0, 2.75, 3.15, 0.05, 20, Matrix.Translation((0, 0, Z0)))
    for i in range(8):
        bolt(E(45 * i) * 3.52 + V(0, 13.86, Z0), (0, 1, 0), 0.31, k if i % 2 else p)
    for a in (0, 180):
        f = plate(a, 4.2 * C8, 8.95, 12.2, 2.75, "Secondary", 0.3, None)
        number(f @ Matrix.Rotation(math.pi / 2 if a == 0 else -math.pi / 2, 4, "Z"), 0.3)
    plate(270, 4.2 * C8, 8.95, 12.2, 2.75, "Secondary", 0.3, "Hardware")
    plate(90, 4.2 * C8, 9.9, 12.2, 2.5, "Secondary", 0.3, None)
    for a in (45, 135, 225, 315):
        f = face_at(a, 4.2 * C8, 10.1)
        for i in (-1, 0, 1):
            p.slab("Hardware", f @ Matrix.Translation((0, i * 0.85, 0)), box(-0.85, -0.3, 0.85, 0.3, 0.2), 0.16, 0.05)
    for a in (45, 135):
        eye(E(a) * 4.0 + V(0, 12.15, Z0), E(a), 0.95)

    # ---- two recoil cylinders under the tube, rods into lugs on the mouth
    for a in (225, 315):
        c = E(a) * 4.0 + V(0, 0, Z0)
        x, z = c.x, c.z
        lathe("Secondary", [(-6.6, 0.55), (-6.3, 0.85), (0.9, 0.85), (1.2, 0.65)], 12, x, z)
        for y in (-5.6, -2.9, -0.3):
            lathe("Primary", [(y - 0.4, 0.85), (y - 0.3, 1.04), (y + 0.3, 1.04), (y + 0.4, 0.85)], 12, x, z)
        lathe("Hardware", [(1.2, 0.6), (2.2, 0.55)], 10, x, z)
        # a ribbed black boot over the ram, then a short even rod into the lug; both whole in the far model
        boot = [(2.15, 0.62)] + [(2.45 + 0.6 * i + dy, r) for i in range(7) for dy, r in ((0.0, 0.88), (0.3, 0.62))] + [(6.7, 0.75)]
        for ch, prof, sides in (("Hardware", boot, 8), ("Accent", [(6.65, 0.78), (6.95, 0.78)], 8), ("Detail", [(6.9, 0.5), (8.6, 0.5)], 8)):
            k.loft(ch, FLAT, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof])
        lathe("Accent", [(1.55, 0.66), (1.9, 0.66)], 10, x, z)
        for y, d in ((-6.2, 3.2), (8.75, 3.55)):
            f = face_at(a, d, y)
            p.slab("Hardware", f, box(-0.8, -0.5, 0.8, 0.5, 0.2), 1.3, 0.15)
            bolt(E(a) * 4.8 + V(0, y, Z0), E(a))

    # ---- two cable conduits on the upper shoulders
    for a in (45, 135):
        e = E(a)
        pts = [e * 3.0 + V(0, -8.0, Z0), e * 3.75 + V(0, -6.8, Z0), e * 3.9 + V(0, -3.5, Z0), e * 4.3 + V(0, -0.5, Z0), e * 4.2 + V(0, 1.6, Z0), e * 3.3 + V(0, 2.4, Z0)]
        pipe(p, "Hardware", pts, 0.36, 8, 4)
        for y in (-6.0, -4.3, -2.4):
            spun(p, "Detail", e * 3.9 + V(0, y - 0.35, Z0), e * 3.9 + V(0, y + 0.35, Z0), [(0, 0.45), (0.2, 0.58), (0.8, 0.58), (1, 0.45)], 8)

    # ---- the sight: a short scope on two clamp posts
    zs = 4.1
    for y in (-7.2, -4.4):
        p.slab("Secondary", FR((0, y, 2.3), Z, Y), box(-0.75, -0.5, 0.75, 0.5, 0.2), 1.3, 0.12)
        p.slab("Detail", FR((0, y, zs - 0.95), Z, Y), box(-0.95, -0.35, 0.95, 0.35, 0.15), 0.6, 0.1)
    spun(p, "Hardware", (0, -8.6, zs), (0, -3.0, zs), [(0, 0.85), (0.05, 1.0), (0.18, 1.0), (0.22, 0.7), (0.68, 0.7), (0.74, 1.15), (0.98, 1.15), (1, 0.9)], 14)
    spun(p, "Accent", (0, -5.85, zs), (0, -5.45, zs), [(0, 0.82), (1, 0.82)], 14)
    spun(p, "Detail", (0, -3.02, zs), (0, -2.9, zs), [(0, 0.7), (1, 0.62)], 14)
    spun(p, "Primary", (0, -5.8, zs + 0.5), (0, -5.8, zs + 1.25), [(0, 0.5), (0.7, 0.55), (1, 0.4)], 8)

    # ---- the feed: an open rack magazine with three fat grenades
    p.slab("Primary", FR((0, 5.1, 2.25), Z, Y), box(-2.15, -4.5, 2.15, 4.5, 0.6), 0.8, 0.2)
    p.slab("Hardware", FR((0, 5.1, 3.0), Z, Y), box(-1.7, -4.2, 1.7, 4.2, 0.4), 0.45, 0.1)
    for y in (2.45, 5.1, 7.75):
        for ch, prof in (
            ("Detail", [(3.15, 1.25), (4.1, 1.25), (4.3, 1.05)]),
            ("Accent", [(4.25, 1.22), (5.2, 1.22)]),
            ("Secondary", [(5.15, 1.22), (5.75, 0.95), (6.45, 0.35)]),
        ):
            k.loft(ch, FLAT, [[(math.cos(TAU * i / 14) * r, y + math.sin(TAU * i / 14) * r, z) for i in range(14)] for z, r in prof])
    for y, s in ((0.85, 1), (9.35, -1)):
        f = FR((0, y - 0.35, 5.0), Y, Z)
        p.slab("Secondary", f, box(-1.75, -2.0, 1.75, 1.6, 0.5), 0.7, 0.18)
        # outer face: a raised panel with two bone stripes, and a bolt in every corner
        g = FR((0, y - s * 0.35, 4.8), (0, -s, 0), Z)
        k.slab("Primary", g, box(-0.95, -1.05, 0.95, 1.05, 0.3), 0.32, 0.08)
        for v in (-0.38, 0.38):
            k.slab("Accent", g @ Matrix.Translation((0, v, 0.27)), [(-0.7, -0.42), (0.7, 0.02), (0.7, 0.42), (-0.7, -0.02)], 0.13, 0.02)
        for u in (-1.33, 1.33):
            for v in (-1.35, 1.3):
                bolt(g @ V(u, v, 0), (0, -s, 0), 0.31, k)
    p.slab("Primary", FR((0, 5.1, 6.45), Z, Y), box(-0.95, -4.7, 0.95, 4.7, 0.35), 0.43, 0.16)
    for y in (3.75, 6.45):
        p.slab("Hardware", FR((0, y, 6.86), Z, Y), box(-0.7, -0.8, 0.7, 0.8, 0.2), 0.1, 0.03)
        for x in (-0.45, 0.45):
            bolt((x, y, 7.0 - 0.14), (0, 0, 1), 0.3)
    for x in (-1, 1):
        f = FR((x * 2.0, 5.1, 2.7), (x, 0, 0), Z)
        for u in (-3.0, 0.0, 3.0):
            latch(f @ Matrix.Translation((u, 0, 0.05)), 0.6)

    # ---- under the tube: a flat ribbed cover behind the bearings, a bolted plate before them (no grips)
    f = FR((0, -5.9, -4.2), (0, 0, -1), Y)  # u is x, v is y
    p.slab("Primary", f, box(-1.0, -2.3, 1.0, 2.3, 0.4), 0.45, 0.15)
    for i in range(4):
        p.slab("Hardware", f @ Matrix.Translation((0, -1.2 + i * 0.8, 0.42)), box(-0.75, -0.2, 0.75, 0.2, 0.08), 0.16, 0.05)
    for x in (-0.6, 0.6):
        for y in (-7.75, -4.05):
            bolt((x, y, -4.65), (0, 0, -1))
    return b
