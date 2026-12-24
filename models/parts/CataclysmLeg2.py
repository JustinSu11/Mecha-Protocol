"""Breakwater: a mech leg of harbor-blue waves with foam-white crests that break over wet concrete and aqua light.

The bent two-legged shape follows the legs of Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5
(https://store.steampowered.com/app/784080) and MechWarrior Online (https://store.steampowered.com/app/342200).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from kit.shell import shell
from parts.CataclysmLeg import (ANKLE, HIP, KNEE, V, Xv, Yv, Zv, assemble, claw, core, drum, hose, panel, pin, ram, ring_at, rod,
                                stud, tile, turntable, veins)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#1f5f8a",  # harbor blue
    Secondary="#596268",  # wet concrete
    Accent="#e4eee8",  # foam white
    Hardware="#15191e",
    Detail="#8d9aa4",
    Glow="#19b6dc",
)
GLOW = "#19b6dc"
PLAIN = 9300
AQUA = [(0.0, 0.14, 0.24), (0.0, 0.34, 0.5), (0.02, 0.62, 0.78), (0.2, 0.86, 0.94), (0.75, 1.0, 1.0)]
SHADES = {f"Glow.{cap}": lit(GLOW, veins(AQUA)) for cap in ("Thigh", "Shin", "Foot")}


def teeth(p, pts, ways, long, r):
    """Foam: a white roll along an edge, with curled drops of spray that stand on it."""
    pts = [V(q) for q in pts]
    pipe(p.trim, "Accent", pts, r * 1.08, 10, 5)
    path = curve(pts, 4)
    # One thick rounded roll with three bumps: all of the foam that the far model has.
    roll = [path[round(i * (len(path) - 1) / 6)] for i in range(7)]
    pipe(p.far, "Accent", roll, lambda t: r * (0.85, 1.5, 0.95, 1.55, 0.95, 1.5, 0.85)[round(t * 6)], 5, 1)
    for i, way in enumerate(ways):
        a = path[int((i + 0.7) / (len(ways) + 0.4) * (len(path) - 1))]
        way = V(way).normalized()
        p.trim.horn("Accent", [a, a + way * long * 0.7, a + way * long - Zv * long * 0.4], [r * 1.1, r * 0.7, 0.06], 8)
        spun(p.trim, "Accent", a + way * 0.2, a + way * (r + 0.35), [(0, r * 0.55), (1, r * 0.3)], 10)


def fin(p, s, stations, thick=0.85, foam=True, ch="Primary"):
    """One wave that rolls back along a flank. Stations are (x out, top y, top z, bottom y, bottom z), from root to tip."""
    rings = []
    for x, ty, tz, by, bz in stations:
        t, b = V((s * x, ty, tz)), V((s * x, by, bz))
        m = t.lerp(b, 0.5) + Xv * s * 0.35
        half = Xv * s * thick / 2
        ring_ = [b - half, b + half * 0.5, m + half, t + half * 0.7, t - half, m - half * 1.2]
        rings.append(ring_ if s > 0 else ring_[::-1])
    p.loft(ch, FLAT, rings)
    mids = [V((s * (x + 0.35 + thick / 2), (ty + by) / 2, (tz + bz) / 2)) for x, ty, tz, by, bz in stations]
    # A raised swell along the middle, with a line of light under it and bolts at the root.
    pipe(p.far, "Glow", [q - V((s * 0.12, 0, 0.45)) for q in mids[:-1]], 0.22, 4, 1)
    pipe(p.far, "Secondary", [q + Zv * 0.15 - Xv * s * 0.15 for q in mids[:-1]], 0.36, 4, 1)
    for q in mids[:-1]:
        stud(p, q + Zv * 0.15 + Xv * s * 0.15, (s, 0, 0), 0.24)
    if foam:
        top = [V((s * x, ty, tz + 0.05)) for x, ty, tz, _, _ in stations]
        teeth(p, top, [(s * 0.15, -0.55, 0.8)] * 5, 1.25, 0.36)


def tetrapod(p, at, size, seed, lit_=True):
    """A breakwater's block of wet concrete with four legs. It circles the leg, with light at its heart."""
    at = V(at)
    rnd = random.Random(seed)
    spin = Matrix.Rotation(rnd.uniform(0, 6), 3, "Z") @ Matrix.Rotation(rnd.uniform(-0.7, 0.7), 3, "X") @ Matrix.Rotation(rnd.uniform(-0.7, 0.7), 3, "Y")
    for d in ((0, 0, 1), (0.943, 0, -0.333), (-0.471, 0.816, -0.333), (-0.471, -0.816, -0.333)):
        d = spin @ V(d)
        spun(p.far, "Secondary", at - d * size * 0.12, at + d * size, [(0, size * 0.5), (1, size * 0.27)], 6)
        if lit_:
            spun(p.trim, "Glow", at + d * size * 0.98, at + d * size * 1.08, [(0, size * 0.13), (1, size * 0.08)], 8)
        spun(p.trim, "Detail", at + d * size * 0.55, at + d * size * 0.66, [(0, size * 0.33), (0.5, size * 0.37), (1, size * 0.31)], 10)
    if lit_:
        for d in ((0, 0, -1), (-0.943, 0, 0.333), (0.471, -0.816, 0.333), (0.471, 0.816, 0.333)):
            d = spin @ V(d)
            spun(p.far, "Glow", at + d * size * 0.12, at + d * size * 0.42, [(0, size * 0.28), (1, size * 0.1)], 5)


def plate(p, ch, pts, sizes, out, start, end, side=(1, 0, 0), section=SQUARE):
    place = shell(p, ch, [V(q) for q in pts], sizes, V(out), start, end, V(side), section)
    return place


def thigh(p):
    turntable(p)
    for s in (-1, 1):
        panel(p.far, "Hardware", [(s * 2.3, y, z) for y, z in ((-2.6, 23.0), (1.4, 23.0), (0.2, 18.2), (-2.6, 18.2))], (s, 0, 0), 1.0, 0.2)
        stud(p, (s * 3.3, -0.6, 21.8), (s, 0, 0), 0.34)
    drum(p, HIP, 3.05, 4.55)
    core(p, [(0, 1.8, 21.6), (0, 1.2, 17.0), (0, 1.0, 12.0), (0, 1.8, 7.0), (0, 2.4, 3.2)], [(1.2, 1.0), (2.4, 2.0), (3.0, 2.4), (2.4, 2.0), (0.9, 0.9)], 5)
    # The great wave in front: three rolls of blue that break downward, each with a lip of foam.
    line = [(0, 3.7, 22.2), (0, 3.2, 18.0), (0, 2.8, 12.0), (0, 3.0, 4.6)]
    sizes = [(3.0, 2.0), (4.3, 3.0), (4.8, 3.4), (2.6, 1.9)]
    for i, (a, b) in enumerate(((0.0, 0.29), (0.34, 0.64), (0.69, 1.0))):
        place = plate(p, "Primary", line, sizes, (0, 1, 0), a, b)
        for t in (0.25, 0.72):
            for k in (-1, 1):
                g = place(a + (b - a) * t, k)
                stud(p, g @ V((0, 0, 0.15)), g.to_3x3() @ V((0, 0, 1)), 0.3)
        if i:  # a concrete inset with a slot of light on each side of the two lower rolls
            for k in (-1, 1):
                ends = [place(a + (b - a) * t, k).translation for t in (0.14, 0.86)]
                face_of = place(a + (b - a) * 0.5, k).to_3x3() @ V((0, 0, 1))
                for ch, wide_, short, lift, deep in (("Secondary", 1.05, 0.0, 0.1, 0.5), ("Glow", 0.26, 0.17, 0.55, 0.22)):
                    low, high = ends[0].lerp(ends[1], short), ends[1].lerp(ends[0], short)
                    ahead = V((0, 1, 0))
                    mid = [q + ahead * 1.0 + V((k * lift, 0, 0)) for q in (low, high)]
                    tile(p, ch, [mid[0] - ahead * wide_, mid[0] + ahead * wide_, mid[1] + ahead * wide_, mid[1] - ahead * wide_], (k, 0, 0), deep, 0.22 if wide_ > 0.5 else 0.08)
        f = place(a + (b - a) * 0.42)
        o = f @ V((0, 0, 0))
        n = (f.to_3x3() @ V((0, 0, 1))).normalized()
        up = V((0, -n.z, n.y))
        up = up if up.z > 0 else -up
        wide = (3.3, 3.9, 3.0)[i]
        # A raised swell on the roll, then the foam along its lower edge.
        panel(p.far, "Secondary", [o + Xv * x + up * z + n * 0.02 for x, z in ((-wide * 0.62, 0.3), (-wide * 0.3, 1.45), (wide * 0.45, 1.3), (wide * 0.62, 0.1), (0, -0.55))], n, 0.55, 0.16)
        for x in (-0.4, 0.4):
            stud(p, o + Xv * wide * x + up * 0.7 + n * 0.55, n, 0.3)
        p.trim.vent(face(o + up * 0.65 + n * 0.62, X, up, n), 1.3, 0.9, 3, "Hardware")
        lip = []
        for x, dz, k in ((-wide, -0.7, -0.45), (-wide * 0.55, -1.2, 0.0), (0, -1.6, 0.15), (wide * 0.55, -1.2, 0.0), (wide, -0.7, -0.45)):
            lip.append(o + Xv * x + up * dz + n * (k + 0.2))
        teeth(p, lip, [n + up * 0.4 + Xv * x for x in (-0.5, -0.2, 0.1, 0.3, 0.55)], 1.1, 0.42)
    # The curl that rolls over at the front of the hip.
    for x, k in ((-1.9, 0.85), (0.0, 1.0), (1.9, 0.85)):
        claw(p, "Accent", [(x, 4.8, 20.7), (x * 1.05, 6.0 * k + 0.2, 22.4), (x * 1.1, 6.6 * k, 23.7 * k + 0.3), (x * 1.1, 7.6 * k, 22.4 * k + 0.6)], [0.85, 0.8, 0.65, 0.34], 5, 1)
        stud(p, (x, 6.5 * k + 0.15, 22.0), (0, 1, 0.3), 0.3)
    # Waves on the flanks that roll back.
    for s in (-1, 1):
        fin(p, s, [(3.7, 1.8, 10.6, 3.4, 6.2), (4.3, -1.6, 15.0, -0.2, 10.4), (4.4, -3.8, 19.0, -3.4, 15.6), (3.8, -5.8, 21.8, -5.6, 21.2)])
        for z, y in ((16.4, -1.6), (9.4, 1.0)):
            rod(p, (s * 1.4, y, z), (s * 4.2, y, z - 0.6), 0.45, "Hardware")
        # A slab of wet concrete low on the flank, over the light.
        panel(p, "Secondary", [(s * 3.5, y, z) for y, z in ((-2.4, 9.4), (0.6, 8.0), (2.6, 4.6), (-0.8, 3.8), (-2.6, 5.6))], (s, 0, 0), 0.9, 0.22)
        for y, z in ((-1.3, 7.7), (0.6, 5.2)):
            stud(p, (s * 4.4, y, z), (s, 0, 0), 0.34)
        hose(p, [(s * 2.0, -2.6, 16.8), (s * 2.8, -2.0, 11.0), (s * 2.6, -2.8, 6.0), (s * 1.8, -0.2, 2.6)], 0.36)
        rod(p, (s * 2.4, 0.4, 16.0), (s * 2.4, 2.4, 1.8), 0.6, "Hardware", 2.2)
    # The wet concrete haunch behind, in two broken blocks with light between.
    for z0, z1, y in ((14.4, 19.6, -3.6), (8.6, 13.4, -3.0)):
        rings = []
        for z, w, back in ((z0, 1.9, 1.3), ((z0 + z1) / 2, 2.6, 1.9), (z1, 1.8, 1.2)):
            rings.append([(-w, y - back + 0.6, z), (-w + 0.7, y - back, z), (w - 0.7, y - back, z), (w, y - back + 0.6, z), (w, y + 1.2, z), (-w, y + 1.2, z)])
        p.loft("Secondary", FLAT, rings)
        zm = (z0 + z1) / 2
        p.trim.vent(face((0, y - 2.0, zm + 0.7), X, Z, (0, -1, 0)), 2.2, 1.2, 3, "Hardware")
        for x in (-1.6, 1.6):
            stud(p, (x, y - 1.85, zm - 1.1), (0, -1, 0), 0.3)
    core(p, [(0, -3.2, 15.2), (0, -3.8, 13.9), (0, -3.0, 12.6)], [(1.4, 0.9), (2.0, 1.3), (1.4, 0.9)], 8, 7)
    pin(p, 2.6, 1.8, 3.2, 0.7)
    for x in (-1, 1):
        ram(p, (x * 3.1, -3.5, 16.8), (x * 3.0, -2.2, 5.4), 0.75)
        for z, y in ((16.8, -3.5), (5.4, -2.2)):
            rod(p, (x * 1.2, y + 1.8, z), (x * 3.1, y, z), 0.45, "Hardware")
    tetrapod(p, (-3.3, -5.9, 9.2), 2.3, 1)
    tetrapod(p, (-3.4, 5.9, 8.0), 2.0, 3)
    tetrapod(p, (3.3, 5.8, 15.6), 2.0, 4)


def shin(p):
    drum(p, KNEE, 2.8, 4.1)
    core(p, [(0, 2.2, -1.2), (0, 2.0, -5.0), (0, 0.8, -10.0), (0, -0.6, -14.4), (0, -2.2, -17.0)], [(1.2, 1.2), (2.3, 2.2), (2.4, 2.3), (2.0, 2.0), (1.0, 1.0)], 9)
    # The knee guard is a breaking wave that hooks down over the shin.
    for i, (a, b) in enumerate(((0.0, 0.46), (0.52, 1.0))):
        plate(p, "Primary", [(0, 3.8, 5.0), (0, 5.3, 3.0), (0, 6.0, -0.4), (0, 5.8, -4.6)], [(2.3, 1.1), (3.2, 1.6), (2.2, 1.4), (0.35, 0.35)], (0, 1, 0), a, b, section=KEEL)
    teeth(p, [(-2.9, 5.7, 3.4), (-1.5, 7.0, 1.6), (0, 7.5, 1.1), (1.5, 7.0, 1.6), (2.9, 5.7, 3.4)], [(-0.5, 0.6, 0.7), (-0.2, 0.6, 0.7), (0, 0.5, 0.85), (0.2, 0.6, 0.7), (0.5, 0.6, 0.7)], 1.2, 0.42)
    for s in (-1, 1):
        rod(p, (s * 1.8, 2.6, 2.0), (s * 1.6, 5.2, 2.0), 0.5, "Hardware")
        for z, y in ((2.6, 6.4), (-0.6, 7.0)):
            stud(p, (s * 1.0, y - 0.1, z), (s * 0.3, 1, 0), 0.3)
    # Three waves that roll back, one under the other.
    for i in range(3):
        z, y = -1.6 - i * 4.7, 4.4 - i * 1.4
        for s in (-1, 1):
            fin(p, s, [(2.4, y + 0.8, z - 2.6, y + 0.6, z - 5.0), (3.9, y - 2.2, z - 1.6, y - 2.4, z - 5.2), (4.6, y - 6.0, z + 0.6, y - 5.8, z - 2.2),
                       (4.2, y - 9.8 + i * 1.4, z + 2.6, y - 9.6 + i * 1.4, z + 2.0)])
            rod(p, (s * 1.6, y - 3.0, z - 4.0), (s * 3.9, y - 3.2, z - 3.6), 0.45, "Hardware")
        # The face of the wave in front, over the light, with its foam.
        yf = y + 0.3
        face_pts = [(-2.5, z - 2.2), (2.5, z - 2.2), (3.0, z - 3.6), (1.6, z - 5.6), (-1.6, z - 5.6), (-3.0, z - 3.6)]
        panel(p, "Primary", [(x, yf - 0.2 - (abs(x) > 2.8) * 0.3, q) for x, q in face_pts], (0, 1, 0), 1.3, 0.3)
        panel(p.far, "Secondary", [(x, yf + 1.05, q) for x, q in ((-1.4, z - 3.3), (1.4, z - 3.3), (0.8, z - 4.8), (-0.8, z - 4.8))], (0, 1, 0), 0.45, 0.14)
        for x in (-2.2, 2.2):
            stud(p, (x, yf + 1.1, z - 3.1), (0, 1, 0), 0.32)
        teeth(p, [(-2.9, yf + 0.5, z - 3.0), (-1.4, yf + 1.2, z - 2.3), (0, yf + 1.4, z - 2.0), (1.4, yf + 1.2, z - 2.3), (2.9, yf + 0.5, z - 3.0)],
              [(-0.4, 0.7, 0.6), (0, 0.7, 0.7), (0.4, 0.7, 0.6)], 1.0, 0.36)
    for s in (-1, 1):
        rod(p, (s * 2.3, 0.8, -1.2), (s * 2.0, -2.0, -16.8), 0.6, "Hardware", 2.2)
        hose(p, [(s * 2.6, -1.0, -0.6), (s * 2.8, -3.6, -5.0), (s * 2.6, -4.6, -11.0), (s * 1.8, -3.8, -16.4)], 0.34)
    # Wet concrete on the calf, and the ram behind it.
    for z0, z1, y in ((-7.8, -3.6, -2.6), (-13.0, -9.0, -3.2)):
        rings = []
        for z, w, back in ((z0, 1.6, 0.9), ((z0 + z1) / 2, 2.2, 1.5), (z1, 1.5, 0.9)):
            rings.append([(-w, y - back + 0.5, z), (-w + 0.6, y - back, z), (w - 0.6, y - back, z), (w, y - back + 0.5, z), (w, y + 1.6, z), (-w, y + 1.6, z)])
        p.loft("Secondary", FLAT, rings)
        for x in (-1.2, 1.2):
            stud(p, (x, y - 1.45, (z0 + z1) / 2), (0, -1, 0), 0.3)
    panel(p.far, "Primary", [(x, -4.4, z) for x, z in ((-1.7, -5.4), (1.7, -5.4), (1.7, -3.2), (-1.7, -3.2))], (0, -1, 0), 0.9, 0.3)
    panel(p.far, "Hardware", [(x, -3.0, z) for x, z in ((-1.7, -16.6), (1.7, -16.6), (1.7, -14.6), (-1.7, -14.6))], (0, -1, 0), 2.6, 0.4)
    ram(p, (0, -6.2, -4.4), (0, -5.4, -15.8), 1.15)
    tetrapod(p, (-3.4, 5.4, -10.4), 2.1, 6)
    tetrapod(p, (3.3, -6.0, -13.6), 2.0, 7)


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 2.0, 3.4)
    core(p, [(0, -2.4, -20.4), (0, -0.4, -21.6), (0, 1.8, -22.6)], [(1.8, 1.3), (2.4, 1.5), (1.2, 0.9)], 17)
    p.far.slab("Hardware", face((0, -0.8, -23.4), X, Y, Z), box(-2.2, -2.4, 2.2, 2.2, 0.7), 0.8, 0.15)
    for s in (-1, 1):
        panel(p.far, "Secondary", [(s * 2.6, y, z) for y, z in ((-3.6, -22.0), (-2.4, -19.9), (0.0, -20.2), (1.8, -22.0), (-0.6, -23.2))], (s, 0, 0), 0.75, 0.2)
        stud(p, (s * 3.4, -1.4, -21.4), (s, 0, 0), 0.4)

    def toe(root, knuckle, tip, r):
        a, b, c = V(root), V(knuckle), V(tip)
        way = V((c.x - a.x, c.y - a.y, 0)).normalized()
        side = way.cross(Zv)
        claw(p, "Hardware", [a, b, c.lerp(b, 0.55)], [r * 0.8, r * 0.8, r * 0.45], 5, 1)
        rings = []
        for q, w, h in ((a.lerp(b, 0.1), 0.75, 0.6), (a.lerp(b, 0.75), 1.15, 1.05), (b.lerp(c, 0.35), 0.95, 0.9), (b.lerp(c, 0.65), 0.6, 0.55)):
            q = q + Zv * r * 0.25
            rings.append([tuple(q + side * r * w * u + Zv * r * h * v) for u, v in ((-1, 0), (-0.7, 0.75), (0, 1), (0.7, 0.75), (1, 0), (0, -0.2))])
        p.far.loft("Primary", FLAT, rings)
        # A dark collar where the white claw leaves the toe.
        root_, tip_ = b.lerp(c, 0.55) + Zv * 0.2, c + way * 0.3 + Zv * 0.5
        ahead = (tip_ - root_).normalized()
        spun(p.far, "Hardware", root_ - ahead * 0.1, root_ + ahead * 0.55, [(0, r * 0.82), (0.6, r * 0.86), (1, r * 0.72)], 8)
        spun(p.far, "Secondary", b - side * r * 1.3, b + side * r * 1.3, [(0, r * 0.5), (1, r * 0.5)], 8)
        for k in (-1, 1):
            stud(p, b + side * r * 1.3 * k, side * k, r * 0.28)
        claw(p, "Accent", [b.lerp(c, 0.55) + Zv * 0.2, c + way * 0.3 + Zv * 0.5, c + way * 0.95 - Zv * 0.2, c + way * 1.0 - Zv * 1.3], [r * 0.68, r * 0.55, r * 0.36, 0.1], 5, 1)
        stud(p, a.lerp(b, 0.75) + Zv * r * 1.3, Zv, r * 0.25)

    toe((0, 0.4, -21.4), (0, 3.9, -21.6), (0, 6.2, -23.9), 1.45)
    for s in (-1, 1):
        toe((s * 1.5, -0.4, -21.8), (s * 3.6, 2.4, -22.0), (s * 4.5, 4.3, -23.9), 1.15)
    toe((0, -2.8, -21.2), (0, -4.8, -21.4), (0, -6.0, -23.9), 1.25)
    for s in (-1, 1):
        ram(p, (s * 1.9, 2.4, -20.6), (s * 1.9, -1.2, -18.0), 0.5)
        rod(p, (s * 2.6, -1.4, -20.6), (s * 2.4, -2.6, -18.8), 0.45, "Hardware")


def build():
    return assemble("CataclysmLeg2", PAINTS, thigh, shin, foot)
