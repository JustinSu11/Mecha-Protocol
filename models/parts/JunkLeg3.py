"""Odd Boot: a junk mech leg with one big yellow car panel on the outside, bare works on the inside and a square boot.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward. The helpers come from JunkLeg."""

from parts.JunkLeg import *  # noqa: F403

KNEE_R = 3.65  # the radius of the knee drum; JunkLeg has 2.55
KNEE_HALF = 3.7


def shifted(sheet, by):
    P = sheet.P
    return Sheet(lambda u, v: P(u, v) + Vector(by), sheet.th)


def cog(q, k, at, r, ch="Red", teeth=9):
    """A bare gear wheel that faces the inner side."""
    at = Vector(at)
    cyl(k, ch, at - X * 0.45, at + X * 0.45, r, 14)
    for i in range(teeth):
        a = TAU * i / teeth
        d = Vector((0, math.cos(a), math.sin(a)))
        beam(q, ch, at + d * (r - 0.25), at + d * (r + 0.65), 0.42, 0.45, 0.36, 0.3)
    cyl(k, "Detail", at - X * 0.8, at + X * 0.2, r * 0.45, 8)
    bolt(q, at - X * 0.8, -X, r * 0.22, "Hardware")
    for i in range(4):
        a = TAU * i / 4 + 0.5
        bolt(q, at + Vector((-0.45, math.cos(a) * r * 0.7, math.sin(a) * r * 0.7)), -X, 0.34)


def braces(q, sheet, rows):
    """Flat stiffeners on the inner face of a sheet, bolted at both ends."""
    for v0, v1 in rows:
        pts = [sheet.at(u, v0 + (v1 - v0) * u, -sheet.th - 0.14) for u in (0.08, 0.36, 0.64, 0.92)]
        q.bent("Hardware", pts, [0.8] * 4, 0.3, sheet.at(0.5, 0.55) - sheet.at(0.5, 0.45))
        for i, u in ((0, 0.08), (3, 0.92)):
            n = -sheet.n(u, v0 + (v1 - v0) * u)
            bolt(q, pts[i] + n * 0.1, n, 0.36)


def plugs(k, y, z, half, r, sides=12):
    """Closes the two ends of a drum of JunkLeg, which are open round the caps."""
    spun(k, "Hardware", (0.03 - half, y, z), (half - 0.03, y, z), [(0, r * 0.835), (1, r * 0.835)], sides)


def thigh(q, k):
    mount(q, k)
    drum(q, k, *HIP, 4.9, 2.9, "Primary")
    plugs(k, *HIP, 4.9, 2.9)
    thigh_frame(q, k)
    # the outside: one car door, with its window hole, handle and patches
    door = side_sheet(1, [(23.0, 3.6, 0.0, 2.8), (16.8, 4.9, 1.2, 4.9), (10.2, 4.9, 2.1, 4.6), (4.6, 3.8, 2.9, 2.5)], 0.7, 0.55)
    door.lay(q, "Accent", 10, 12, holes=[(0.3, 0.3, 0.11)], jag=0.22, seed=3)
    for u0, v0, u1, v1 in ((0.13, 0.17, 0.47, 0.17), (0.47, 0.17, 0.5, 0.44), (0.5, 0.44, 0.14, 0.45), (0.14, 0.45, 0.13, 0.17)):
        q.bent("Hardware", [door.at(u0, v0, 0.12), door.at(u1, v1, 0.12)], [0.6, 0.6], 0.3, door.n(u0, v0).cross(door.at(u1, v1) - door.at(u0, v0)))
        bolt(q, door.at(u0, v0, 0.3), door.n(u0, v0), 0.36)
    braces(q, door, ((0.16, 0.3), (0.6, 0.48), (0.82, 0.86)))
    door.patch(q, "Primary", 0.56, 0.1, 0.9, 0.36, seed=4, skew=0.08)
    door.patch(q, "Secondary", 0.1, 0.66, 0.46, 0.86, seed=5, skew=-0.09)
    door.strap(q, 0.55, 0.02, 0.98, 1.0, slope=0.08)
    door.louvre(q, 0.73, 0.73, 2.8, 3.0, 3, "Secondary", -0.12)
    f = door.frame(0.72, 0.47, 0.0, 0.1)  # the door handle
    q.slab("Hardware", f, box(-1.4, -0.65, 1.4, 0.65, 0.3), 0.3, 0.08)
    cyl(q, "Detail", f @ Vector((-1.0, 0, 0.65)), f @ Vector((1.0, 0, 0.65)), 0.32, 6)
    for x in (-0.8, 0.8):
        cyl(q, "Detail", f @ Vector((x, 0, 0.2)), f @ Vector((x, 0, 0.65)), 0.28, 6)
    door.weld(q, [(0.2, 0.93), (0.45, 0.94), (0.72, 0.93)])
    door.bolts(q, (0.08, 0.06), (0.92, 0.05), (0.94, 0.5), (0.9, 0.93), (0.08, 0.93), (0.07, 0.62), (0.5, 0.06))
    rust(q, door.P, 0.3, 0.6, 0.08, 0.06, 6, lift=0.33)
    rust(q, door.P, 0.82, 0.6, 0.09, 0.05, 7, lift=0.33)
    # the front: a narrow blue sheet, off to one side
    nose = shifted(front_sheet([(21.2, 3.5, 2.3), (15.4, 5.6, 2.8), (8.0, 5.8, 2.3)], 0.9), (-1.2, 0, 0))
    nose.lay(q, "Secondary", 6, 9, holes=[(0.3, 0.72, 0.13)], jag=0.3, seed=8)
    for v in (0.2, 0.75):
        stay(q, nose, 0.7, v, y=0.6 if v < 0.5 else 1.6)
    for u, v in ((0.5, 0.2), (0.5, 0.5), (0.5, 0.85)):
        stay(q, door, u, v, x=1.9)
    nose.patch(q, "Primary", 0.3, 0.18, 0.92, 0.45, seed=9, skew=0.09)
    nose.strap(q, 0.56, 0.02, 0.98, 0.9, slope=-0.1)
    nose.louvre(q, 0.62, 0.8, 2.2, 2.0, 3, "Accent", 0.1)
    nose.bolts(q, (0.14, 0.07), (0.86, 0.07), (0.12, 0.9), (0.88, 0.93), (0.12, 0.4))
    # the inside: nothing but the works
    cog(q, k, (-3.3, 1.4, 13.6), 2.5)
    cog(q, k, (-3.0, 2.8, 8.6), 1.7, "Secondary", 7)
    beam(q, "Hardware", (-2.4, 1.4, 13.6), (-2.4, 2.8, 8.6), 0.5, 1.0)
    spring(q, (-3.2, 3.2, 20.4), (-3.2, 3.9, 16.2), 1.0, 4, 0.28, "Accent", None)
    cyl(k, "Hardware", (-3.2, 3.2, 20.4), (-3.2, 3.9, 16.2), 0.45, 6)
    for y, z in ((3.15, 20.6), (3.95, 16.0)):
        beam(q, "Red", (-3.2, y, z), (-1.4, y - 1.2, z), 0.6, 0.7)
    hose(q, q, [(-2.4, -0.6, 19.0), (-4.4, -1.4, 14.6), (-3.8, -0.4, 8.8), (-2.4, 3.0, 5.0)], 0.45, "Detail")
    ram(q, k, (-2.3, -3.6, 18.0), (-2.2, -0.9, 4.4), 0.85, "Primary")
    for y, z in ((-3.6, 18.0), (-0.9, 4.4)):
        beam(q, "Hardware", (-2.3, y, z), (-0.8, y + 2.4, z), 0.55, 0.65)
    guard = shifted(back_sheet([(22.0, -3.6, 1.9), (19.0, -4.8, 2.3), (15.2, -4.0, 1.7)], 0.7), (1.4, 0, 0))
    guard.lay(q, "Primary", 4, 5, seed=10)
    guard.patch(q, "Secondary", 0.2, 0.3, 0.75, 0.7, seed=11, skew=-0.1)
    guard.bolts(q, (0.84, 0.14), (0.84, 0.86), (0.16, 0.86))


def big_knee_frame(q, k):
    """JunkLeg's shin frame with a fatter knee drum, so its round edge shows behind the shields."""
    drum(q, k, *KNEE, KNEE_HALF, KNEE_R, "Primary", 14)
    plugs(k, *KNEE, KNEE_HALF, KNEE_R, 14)
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.7, 2.3, -0.4), (s * 1.5, -2.4, -17.6), 0.65, 1.0, 0.55, 0.8)
    beam(q, "Hardware", (0, 3.4, -3.0), (0, -0.6, -15.6), 0.9, 1.2)
    for y, z in ((1.6, -4.2), (0.4, -8.6), (-0.8, -12.8), (-1.8, -16.2)):
        cyl(q, "Detail", (-3.0, y, z), (3.0, y, z), 0.55, 6)
        cyl(q, "Red", (-0.8, y, z), (0.8, y, z), 1.0, 8)


def shin(q, k):
    big_knee_frame(q, k)
    binding(q, (-3.3, *KNEE), (-2.5, *KNEE), KNEE_R + 0.15, 2.5, 0.24)  # wire round the drum
    binding(q, (-1.0, *KNEE), (0.8, *KNEE), KNEE_R + 0.15, 2.5, 0.26)
    for s, ch in ((1, "Primary"), (-1, "Secondary")):  # shields over the knee
        cap = side_sheet(s, [(3.8, 4.4, 1.6, 1.6), (0.8, 4.9, 3.0, 3.3), (-3.8, 4.4, 2.8, 1.0)], 0.4, 0.55).lay(q, ch, 5, 5, jag=0.3, seed=20 + s)
        cap.strap(q, 0.3, 0.04, 0.96, 0.8, slope=0.15 * s)
        cap.bolts(q, (0.25, 0.14), (0.75, 0.14), (0.5, 0.82), (0.2, 0.6))
    # the outside: the other half of the car panel
    fl = side_sheet(1, [(-4.0, 4.0, 1.2, 2.8), (-7.8, 4.9, 0.8, 4.8), (-12.8, 4.6, -0.8, 4.3), (-16.8, 3.6, -2.0, 2.8)], 0.5, 0.55)
    fl.lay(q, "Accent", 8, 9, holes=[(0.74, 0.62, 0.11)], jag=0.25, seed=22)
    braces(q, fl, ((0.18, 0.34), (0.74, 0.58)))
    for v in (0.2, 0.75):
        stay(q, fl, 0.5, v, x=1.6)
    fl.patch(q, "Secondary", 0.14, 0.1, 0.52, 0.38, seed=23, skew=0.1)
    fl.hatch(q, 0.34, 0.68, 3.0, 3.0, "Primary", -0.18)
    fl.strap(q, 0.48, 0.02, 0.98, 0.9, slope=-0.1)
    fl.louvre(q, 0.74, 0.25, 2.4, 2.4, 3, "Accent", 0.2)
    fl.bolts(q, (0.08, 0.07), (0.92, 0.07), (0.94, 0.48), (0.9, 0.9), (0.1, 0.9), (0.55, 0.88))
    fl.weld(q, [(0.56, 0.1), (0.58, 0.4)])
    rust(q, fl.P, 0.6, 0.82, 0.1, 0.07, 24, lift=0.33)
    # the front: a rust box
    nose = shifted(front_sheet([(-3.4, 5.3, 2.1), (-8.4, 5.5, 2.9), (-14.2, 2.8, 2.1)], 0.9), (-1.0, 0, 0))
    nose.lay(q, "Primary", 6, 7, holes=[(0.72, 0.68, 0.13)], jag=0.3, seed=25)
    nose.patch(q, "Accent", 0.08, 0.14, 0.6, 0.46, seed=26, skew=-0.08)
    nose.strap(q, 0.56, 0.02, 0.98, 0.9, slope=0.1)
    nose.patch(q, "Secondary", 0.14, 0.66, 0.54, 0.9, seed=27, skew=0.08)
    nose.bolts(q, (0.86, 0.1), (0.9, 0.44), (0.86, 0.92), (0.1, 0.92))
    calf = shifted(back_sheet([(-3.0, -2.8, 1.8), (-7.0, -4.3, 2.4), (-11.0, -3.8, 1.6)], 0.8), (1.0, 0, 0))
    calf.lay(q, "Secondary", 5, 5, holes=[(0.35, 0.35, 0.14)], seed=28)
    calf.patch(q, "Primary", 0.3, 0.5, 0.85, 0.85, seed=29, skew=0.1)
    calf.strap(q, 0.22, 0.02, 0.98, 0.8)
    calf.bolts(q, (0.82, 0.12), (0.14, 0.9), (0.82, 0.93))
    for v in (0.3, 0.75):
        stay(q, calf, 0.6, v, y=0.0)
        stay(q, nose, 0.6, v, y=0.8)
    # the inside: the bone, a thick hose, a gear and a ram
    cog(q, k, (-3.0, 0.8, -8.6), 2.1, "Secondary", 8)
    hose(q, q, [(-2.6, 2.6, -0.8), (-4.4, 1.8, -4.6), (-4.6, -0.6, -11.8), (-2.2, -2.2, -16.6)], 0.55, "Red")
    hose(q, q, [(-2.0, 3.0, -3.0), (-3.2, 3.6, -8.0), (-2.8, 1.0, -13.6), (-1.8, -0.8, -16.4)], 0.36, "Detail")
    ram(q, k, (-1.9, -3.0, -2.4), (-1.9, -4.6, -16.4), 0.72, "Accent", clamps=(0.3,))
    beam(q, "Hardware", (-1.9, -3.0, -2.4), (-1.7, 1.7, -2.4), 0.55, 0.65)  # the arm runs into the shin beam
    beam(k, "Red", (-1.75, 0.2, -2.4), (-1.7, 1.2, -2.4), 0.85, 0.9)
    bolt(q, (-2.55, 0.7, -2.4), -X, 0.4)
    beam(q, "Hardware", (-1.9, -4.6, -16.4), (-0.8, -1.4, -16.4), 0.55, 0.65)


def roof(rows, th=0.5):
    """A square-shouldered cover over the foot. rows: (y, height of the middle, half width, how far the sides drop), back to front."""

    def at(y, i):
        k = 0
        while k < len(rows) - 2 and y > rows[k + 1][0]:
            k += 1
        a, b = rows[k], rows[k + 1]
        return a[i] + (b[i] - a[i]) * (y - a[0]) / (b[0] - a[0])

    def P(u, v):
        y = rows[0][0] + (rows[-1][0] - rows[0][0]) * v
        e = 2 * u - 1
        return Vector((e * at(y, 2), y, at(y, 1) - at(y, 3) * e**4))

    return Sheet(P, th)


def foot(q, k):
    ankle_joint(q, k, "Secondary")
    plugs(k, *ANKLE, 2.45, 2.0)
    beam(k, "Hardware", (0, -7.3, -24.35), (0, 6.9, -24.35), 5.65, 0.45, 5.65, 0.45)
    cleats(q, (-5.8, -3.4, -1.0, 1.4, 3.8, 5.8), 4.6)
    beam(q, "Hardware", (0, -6.6, -23.6), (0, 6.2, -23.6), 4.4, 0.7)
    toe_ = roof([(1.2, -20.9, 4.7, 2.7), (4.2, -21.6, 5.3, 2.2), (6.9, -23.1, 4.6, 0.9)])
    toe_.lay(q, "Accent", 9, 5, holes=[(0.24, 0.62, 0.09)], jag=0.2, seed=40)
    toe_.strap(q, 0.3, 0.02, 0.98, 0.9)
    toe_.patch(q, "Primary", 0.52, 0.38, 0.84, 0.9, seed=41, skew=0.07)
    toe_.bolts(q, (0.16, 0.14), (0.5, 0.12), (0.84, 0.14), (0.12, 0.84), (0.4, 0.84), (0.92, 0.8))
    toe_.weld(q, [(0.12, 0.0), (0.5, 0.01), (0.88, 0.0)])
    heel = roof([(-7.4, -23.0, 4.4, 1.0), (-5.0, -21.5, 5.2, 2.2), (-1.6, -21.0, 4.8, 2.6)])
    heel.lay(q, "Primary", 8, 5, jag=0.2, seed=42)
    heel.strap(q, 0.55, 0.02, 0.98, 0.9)
    heel.patch(q, "Secondary", 0.18, 0.12, 0.5, 0.46, seed=43, skew=-0.08)
    heel.bolts(q, (0.82, 0.18), (0.14, 0.82), (0.5, 0.84), (0.86, 0.82))
    for s in (-1, 1):  # lashings down to the sole, and lugs on its corners
        for y in (-6.0, 5.2):
            beam(k, "Detail", (s * 5.45, y - 0.8, -24.0), (s * 5.45, y + 0.8, -24.0), 0.5, 0.5)
            bolt(q, (s * 5.9, y, -23.9), (s, 0, 0), 0.4)
        cyl(q, "Red", (s * 5.3, -1.8, -23.6), (s * 5.3, 1.6, -23.6), 0.55, 7)
    beam(q, "Hardware", (0, -2.8, -20.6), (0, 0.9, -21.6), 3.4, 1.3)
    front_ = roof([(-2.0, -19.6, 2.0, 0.5), (1.6, -20.0, 2.4, 0.6)], 0.4).lay(q, "Secondary", 4, 3, jag=0.3, seed=44)
    front_.bolts(q, (0.2, 0.8), (0.8, 0.8))
    binding(q, (0, -2.7, -20.7), (0, -2.2, -19.7), 2.3, 2.5, 0.22)


def build():
    b = Remake("JunkLeg3", (12, 16, 50), JUNK, MESHES)
    junk_look(b)
    for piece, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node(piece, soft=0), b.node("keep" + piece, soft=0))
    return b
