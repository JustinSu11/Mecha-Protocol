"""Tank Shocker: two crooked rails bolted to an old round pressure tank, with a ring of six can capacitors between them.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import torn
from parts.JunkRailgun import MESHES, PAINTS, Junk

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
PLAIN = 9000


def V(x, y, z):
    return Vector((x, y, z))


def build():
    j = Junk("JunkRailgun2")
    p, k = j.p, j.k

    def radial(a, r, y):
        """A frame on the tank: u goes along it, v around it, and it grows outward."""
        e = V(math.cos(a), 0, math.sin(a))
        return face(e * r + V(0, y, 0), (0, 1, 0), (-e.z, 0, e.x), e)

    def around(ch, y, r, w=0.9, sides=16, q=k):
        j.drum(ch, (0, y - w / 2, 0), (0, y + w / 2, 0), [(0, r - 0.22), (0.2, r), (0.8, r), (1, r - 0.22)], sides, q)

    # ---------------- the tank, domed at both ends, turned so that its flat sides meet the patches
    R = 4.45
    with k.placed(Matrix.Rotation(math.pi / 16, 4, "Y")):
        k.turned("Primary", (0, -23.0, 0), (0, -8.8, 0), [(0, 2.5), (0.05, 3.6), (0.13, R), (0.88, R), (0.95, 3.7), (1, 2.6)], 16)
    for y, ch in ((-20.9, "Hardware"), (-15.6, "Hardware"), (-10.6, "Hardware")):
        around(ch, y, R + 0.32, 0.85)
        for a in (0.55, 2.6, 3.7, 5.75):
            # the screw that pulls each strap tight
            f = radial(a, R + 0.22, y)
            j.poly(k, "Detail", f, box(-0.6, -0.55, 0.6, 0.55, 0.2), 0.35)
            j.stud(f @ V(0, 0, 0.35), f.to_3x3() @ V(0, 0, 1), 0.3, q=k)
    # patches on patches between the straps, never two alike
    colors = ("Secondary", "Accent", "Primary", "Secondary", "Primary", "Accent", "Secondary")
    for row, (y, long) in enumerate(((-18.25, 4.1), (-13.1, 3.8))):
        for i in range(8):
            if (row, i) == (1, 1):
                continue
            a = TAU * i / 8 + row * 0.39 + j.r.uniform(-0.08, 0.08)
            j.torn(k if i % 2 == 0 else p, colors[(i * 3 + row) % 7], radial(a, R - 0.08, y + j.r.uniform(-0.35, 0.35)), long * j.r.uniform(0.75, 1.0), j.r.uniform(1.9, 2.7), t=0.3 + 0.08 * (i % 3), studs=2, stain=i % 3 == 1)
    # the plate that is gone shows the valve inside
    f = radial(TAU / 8 + 0.39, R - 0.1, -13.1)
    j.poly(k, "Hardware", f, box(-1.7, -1.3, 1.7, 1.3, 0.6), 0.3)
    for u in (-0.9, 0.0, 0.9):
        j.poly(k, "Detail", f @ Matrix.Translation((u, 0, 0.25)), box(-0.22, -1.1, 0.22, 1.1, 0.1), 0.3)
    for a, y0, y1 in ((1.45, -20.6, -11.0), (4.6, -20.0, -15.8)):
        j.weld([radial(a + d, R + 0.05, y) @ V(0, 0, 0) for y, d in ((y0, 0), ((y0 + y1) / 2, 0.07), (y1, -0.03))], 0.24)
    # wire wound twice round the whole tank, never straight, and a bent strap from strap to strap
    for y0, lean, turn in ((-18.7, 0.75, 0.6), (-17.9, 0.55, 2.4), (-12.4, -0.6, 4.0)):
        k.loop("Detail", [V(math.cos(a) * (R + 0.38), y0 + lean * math.sin(a + turn), math.sin(a) * (R + 0.38)) for a in (TAU * i / 14 for i in range(14))], 0.21, 3)
    for a, ch in ((0.2, "Hardware"), (2.45, "Accent"), (4.35, "Hardware")):
        pts = [V(math.cos(a + d) * (R + h), y, math.sin(a + d) * (R + h)) for y, d, h in ((-21.0, 0.0, 0.3), (-18.0, 0.12, 0.45), (-14.0, 0.22, 0.45), (-10.6, 0.34, 0.3))]
        k.bent(ch, pts, [0.8] * 4, 0.3, [V(-math.sin(a + d), 0, math.cos(a + d)) for d in (0.0, 0.12, 0.22, 0.34)])
        for q in (pts[0], pts[-1]):
            j.stud(q, V(q.x, 0, q.z), q=k)

    # the back: a bolted flange, a hand wheel on the filler and two lugs
    j.drum("Secondary", (0, -23.35, 0), (0, -22.6, 0), [(0, 2.8), (1, 3.0)], 14)
    for i in range(7):
        a = TAU * i / 7 + 0.2
        j.stud((math.cos(a) * 2.35, -23.35, math.sin(a) * 2.35), (0, -1, 0), q=k)
    # the wheel: the disc sits behind it, and four flat spokes lie free on top
    j.drum("Hardware", (0, -23.56, 0), (0, -23.2, 0), [(0, 0.8), (1, 0.8)], 8)
    k.loop("Accent", [V(math.cos(a) * 1.55, -23.74, math.sin(a) * 1.55) for a in (TAU * i / 12 for i in range(12))], 0.24, 4)
    wheel = face((0, -23.55, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    for i in range(2):
        j.poly(k, "Accent", wheel @ Matrix.Rotation(0.4 + i * TAU / 4, 4, "Z") @ Matrix.Translation((0, 0, 0.012 * i)), box(-1.55, -0.24, 1.55, 0.24), 0.4)
    j.stud((0, -23.66, 0), (0, -1, 0), 0.4, q=k)

    # the red dome: a strap end, two crooked patches and a weld bead, so the back is as rich as the sides
    profile = ((-22.75, 3.0), (-22.29, 3.6), (-21.15, R))

    def dome(a, y, lift=0.0):
        for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
            if y <= y1:
                break
        r = r0 + (r1 - r0) * (y - y0) / (y1 - y0) + lift
        return V(math.cos(a) * r, y, math.sin(a) * r)

    for a0, a1, y0, y1, ch, seed in ((0.6, 1.5, -22.5, -21.2, "Secondary", 41), (2.75, 3.55, -22.65, -21.3, "Accent", 42), (5.0, 5.75, -22.55, -21.15, "Secondary", 43)):

        def skin(u, v, a0=a0, a1=a1, y0=y0, y1=y1):
            return dome(a0 + (a1 - a0) * u, y0 + (y1 - y0) * v + 0.25 * (u - 0.5), 0.14)

        # u runs around and v forward: the sheet faces out
        torn(k, ch, lambda u, v, skin=skin: skin(1 - u, v), 4, 2, 0.26, jag=0.4, seed=seed)
        for u, v in ((0.2, 0.22),):
            at = dome(a0 + (a1 - a0) * u, y0 + (y1 - y0) * v, 0.27)
            j.stud(at, V(at.x, -3.0, at.z), 0.3, q=k)
    for a0, a1, y in ((1.65, 2.65, -21.6), (3.7, 4.2, -22.0)):
        pipe(k, "Detail", [dome(a0 + (a1 - a0) * i / 5, y + (0.14 if i % 2 else -0.1), 0.1) for i in range(6) if i != 4], 0.2, 4, 1)
    end_ = [dome(0.2 - 0.1 * i, y, 0.28) for i, y in enumerate((-20.95, -21.5, -22.29))]
    k.bent("Hardware", end_, [0.8, 0.75, 0.65], 0.28, [V(-math.sin(0.2 - 0.1 * i), 0, math.cos(0.2 - 0.1 * i)) for i in range(3)])
    j.stud(end_[-1], V(end_[-1].x, -3.0, end_[-1].z), q=k)
    for s in (1, -1):
        j.hose([(s * 1.4, -23.0, s * 2.2), (s * 3.0, -23.6, s * 3.0), (s * 3.9, -22.0, s * 3.6), (s * 3.4, -20.9, s * 3.55)], 0.36)

    # ---------------- six can capacitors round the neck of the tank
    j.drum("Hardware", (0, -9.0, 0), (0, -2.8, 0), [(0, 2.0), (1, 2.0)], 12)
    around("Secondary", -8.6, 4.4, 0.6, 12)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        x, z = math.cos(a) * 3.15, math.sin(a) * 3.15
        ch = ("Accent", "Secondary", "Accent", "Primary", "Secondary", "Accent")[i]
        j.drum(ch, (x, -8.4, z), (x, -4.4 - 0.3 * (i % 2), z), [(0, 1.0), (0.06, 1.28), (0.9, 1.28), (1, 1.0)], 14)
        end = -4.4 - 0.3 * (i % 2)
        j.drum("Hardware", (x, -7.2 + 0.4 * (i % 3), z), (x, -6.5 + 0.4 * (i % 3), z), [(0, 1.4), (1, 1.4)], 10)
        j.drum("Detail", (x, end - 0.05, z), (x, end + 0.55, z), [(0, 0.6), (0.6, 0.6), (1, 0.4)], 6)
        pipe(k, "Detail" if i % 2 else "Accent", [(x, end + 0.4, z), (x * 0.95, -3.0, z * 0.95), (x * 0.55, -2.6, z * 0.6)], 0.24, 5, 3)

    # ---------------- the yoke and the bearings
    j.jaws(-3.4, 2.6, 1.9, 1.05, 3.1, ("Accent", "Primary", "Primary", "Accent"))
    for s in (1, -1):
        j.torn(p, "Secondary", j.top(0.2 * s, -0.8, s * 3.05, s), 4.4, 3.6, t=0.45, studs=4)
        j.torn(p, "Accent", j.top(-0.4 * s, 1.2, s * 3.4, s), 2.6, 2.4, t=0.35, studs=2)
        j.weld([(-1.9, -2.7, s * 3.45), (0.0, -3.0, s * 3.6), (1.9, -2.6, s * 3.45)])
    j.bearing("Secondary")

    # ---------------- two rails, both bent out of true
    def at(path, y):
        for (y0, z0), (y1, z1) in zip(path, path[1:]):
            if y <= y1:
                return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        return path[-1][1]

    def part(path, x, y0, y1):
        ys = [y0] + [y for y, _ in path if y0 + 0.3 < y < y1 - 0.3] + [y1]
        return [V(x, y, at(path, y)) for y in ys]

    def strip(q, ch, path, x, y0, y1, w, t, wide=(0, 0, 1), dz=0.0):
        pts = [v + V(0, 0, dz) for v in part(path, x, y0, y1)]
        q.bent(ch, pts, [w] * len(pts), t, wide)

    upper = [(-3.0, 1.85), (6.0, 1.9), (9.0, 2.3), (16.5, 1.8), (23.6, 1.75)]
    lower = [(-3.0, -1.85), (5.0, -1.75), (12.5, -2.3), (20.2, -1.85)]
    for path, s, end, colors in ((upper, 1, 23.6, ("Secondary", "Secondary", "Accent", "Secondary", "Primary")), (lower, -1, 20.2, ("Accent", "Primary", "Accent", "Accent"))):
        strip(k, "Hardware", path, 0, -3.0, end, 1.5, 2.1, (0, 0, 1))
        for x in (-0.95, 0.95):
            y = 1.6 + (0.9 if x > 0 else 0)
            n = 0
            while y < end - 1.0:
                to = min(end - 0.3, y + (4.6, 5.6, 3.8)[n % 3])
                strip(k, colors[(n + (x > 0)) % len(colors)], path, x, y, to, (1.9, 1.55, 1.75)[(n + (x > 0)) % 3], 0.5)
                for yy in (y + 0.55, to - 0.55):
                    j.stud((x + math.copysign(0.25, x), yy, at(path, yy)), (x, 0, 0), q=k)
                y, n = to + 0.45, n + 1
        # backs: ragged strips riveted along the outside
        for n, (y0, y1) in enumerate(((2.4, 7.6), (9.6, 13.8), (16.0, end - 2.0))):
            strip(p, colors[(n + 2) % len(colors)], path, 0, y0, y1, 2.0, 0.34, (1, 0, 0), s * 1.18)
            for yy in (y0 + 0.6, y1 - 0.6):
                j.stud((0, yy, at(path, yy) + s * 1.33), (0, 0, s), q=k)
        strip(k, "Detail", path, 0, 2.3, end - 0.4, 0.9, 0.34, (1, 0, 0), -s * 1.15)
        # the tip: a shoe wound with wire
        z = at(path, end - 1.2)
        j.block(k, "Primary" if s > 0 else "Secondary", 1.45, end - 1.7, end + 0.3, z - 1.25, z + 1.25, 0.45)
        j.block(k, "Hardware", 1.65, end - 1.15, end - 0.6, z - 1.4, z + 1.4, 0.3)
        back = 3.4 if s > 0 else 5.5
        j.wrap((0, end - back, at(path, end - back)), (0, 1, 0), 1.55, 3)

    # ---------------- three strap loops pull the rails together, each with its screw
    for y, ch, lean in ((5.4, "Accent", 0.25), (11.6, "Primary", -0.3), (17.0, "Accent", 0.2)):
        top, low = at(upper, y) + 1.55, at(lower, y) - 1.55
        wide = 1.85 if y > 15 else 1.7  # the front clamp stands off the plates under it
        out = [(-1.2, low), (1.2, low), (wide, low + 0.6), (wide, top - 0.6), (1.2, top), (-1.2, top), (-wide, top - 0.6), (-wide, low + 0.6)]
        rings = []
        for x, z in out:
            mid = (top + low) / 2
            inner = (x * 0.82, mid + (z - mid) * 0.9)
            tilt = lean * (z - mid) / 4
            rings.append([(x, y - 0.55 + tilt, z), (x, y + 0.55 + tilt, z), (inner[0], y + 0.55 + tilt, inner[1]), (inner[0], y - 0.55 + tilt, inner[1])])
        k.loft(ch, FLAT, rings + rings[:1], False)
        for s in (1, -1):
            j.drum("Hardware", (s * 1.55, y, 0), (s * 2.25, y, 0), [(0, 0.65), (0.7, 0.65), (1, 0.45)], 8)
            j.stud((s * 2.2, y, 0), (s, 0, 0), q=k)
        j.drum("Detail", (0.3, y, top - 0.1), (0.3, y, top + 0.75), [(0, 0.55), (0.6, 0.55), (0.65, 0.3), (1, 0.3)], 6)

    # ---------------- feed cables from the neck to the roots of the rails
    for s in (1, -1):
        j.hose([(s * 1.6, -4.2, s * 4.0), (s * 1.9, -1.8, s * 4.45), (s * 1.0, 1.4, s * 4.4), (s * 0.4, 3.6, s * 3.4)], 0.42)
    return j.done()
