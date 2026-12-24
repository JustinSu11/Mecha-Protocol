"""Hail Mary: a lever gun put together from three machines, with one flared barrel, a big steel loop under it and shells across its roof.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, number, ratchet, strap

GRADE = "Salvage"
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#868c90", "Detail": "#d9dde0", "Gold": "#3b3d44", "Copper": "#d8a83c"}
MESHES = {
    "Primary": [("*", ("Primary", "Copper"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Gold"))],
    "Detail": [("*", ("Ivory", "Detail"))],
}
PLAIN = 9000
MUZZLE = (0, 11.9, 1.2)


# ---- shapes that the three Salvage shotguns share

def lathe(q, ch, x, z, prof, sides=12, caps=True):
    """A clean turned piece along y: (y, radius) pairs."""
    q.loft(ch, FLAT, [[(x + math.cos(TAU * (i + 0.5) / sides) * r, y, z + math.sin(TAU * (i + 0.5) / sides) * r) for i in range(sides)] for y, r in prof], caps)


def collar(q, ch, x, z, y0, y1, r, sides=12, c=0.14):
    lathe(q, ch, x, z, [(y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c)], sides)


def bolt(q, at, out, r=0.26, ch="Detail"):
    at, out = V(*at), V(*out).normalized()
    spun(q, ch, at - out * 0.12, at + out * 0.24, [(0, r), (1, r * 0.72)], 6)


def plate(q, ch, s, x, th, pts, cham=0.12):
    """A plate on a flank: its inner face at x out from the middle, its outline in (y, z), counterclockwise."""
    loc = [(s * y, z) for y, z in pts]
    q.slab(ch, face((s * x, 0, 0), (0, s, 0), (0, 0, 1), (s, 0, 0)), loc if s > 0 else loc[::-1], th, cham)


def rect(y0, z0, y1, z1, c=0.3):
    return box(y0, z0, y1, z1, c)


def prism(q, ch, x0, x1, pts, cham=0.2):
    """An outline in (y, z), drawn across the gun from x0 to x1."""
    q.slab(ch, frame((x0, 0, 0), (0, 1, 0), (0, 0, 1)), pts, x1 - x0, cham, x1 - x0 > 2.5 * cham)


def cross(q, ch, y0, y1, pts, cham=0.14):
    """An outline in (x, z), from y0 to y1: collars and clamps."""
    q.slab(ch, frame((0, y1, 0), (1, 0, 0), (0, 0, 1)), pts, y1 - y0, cham, y1 - y0 > 2.5 * cham)


def side(s, x, y, z):
    return face((s * x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def barrel(q, x, z, y0, flare, end, r, tip, lip, sides=14):
    """A thin barrel that flares at the mouth, with a deep dark bore and a lip from another gun."""
    lathe(q, "Hardware", x, z, [(y0, r), (flare, r), (end - 0.7, tip), (end - 0.05, tip), (end - 0.05, tip * 0.78), (end - 2.6, r * 0.66), (end - 2.6, 0.05)], sides, False)
    lathe(q, lip, x, z, [(end - 0.95, tip - 0.2), (end - 0.8, tip + 0.2), (end - 0.1, tip + 0.2), (end, tip + 0.04), (end, tip * 0.82), (end - 0.3, tip * 0.8)], sides, False)


def shell(q, base, way, case, long=3.4, r=0.62):
    """A shotgun shell: a brass head with its rim, a colored case and a folded dark end."""
    a = V(*base)
    b = a + V(*way).normalized() * long
    spun(q, "Copper", a, b, [(0, r * 0.85), (0.02, r * 1.16), (0.09, r * 1.16), (0.1, r * 1.02), (0.36, r * 1.02)], 10)
    spun(q, case, a, b, [(0.35, r * 0.95), (0.93, r * 0.95), (1, r * 0.72)], 10)
    spun(q, "Hardware", a, b, [(0.96, r * 0.5), (1.03, r * 0.42)], 8)
    spun(q, "Detail", a, b, [(-0.05, r * 0.36), (0.02, r * 0.36)], 8)


def bearings(q, x0, ring_ch=("Accent", "Primary"), r=2.25):
    """The round black bearing on both flanks, on a bolted steel flange."""
    for s, hub in zip((1, -1), ring_ch):
        xs = lambda x: (s * x, 0, 0)
        spun(q, "Ivory", xs(x0 - 0.15), xs(x0 + 0.45), [(0, r + 0.35), (0.6, r + 0.35), (1, r + 0.15)], 14)
        spun(q, "Hardware", xs(x0 + 0.35), xs(5.72), [(0, r * 0.82), (0.2, r * 0.82), (0.22, r * 0.66), (0.4, r * 0.66), (0.42, r), (0.9, r), (1, r * 0.9)], 14)
        spun(q, "Ivory", xs(5.6), xs(5.86), [(0, r * 0.64), (1, r * 0.6)], 14)
        spun(q, hub, xs(5.8), xs(6.0), [(0, 0.85), (1, 0.72)], 6)
        for i in range(6):
            t = TAU * i / 6 + 0.5
            bolt(q, (s * 5.84, math.cos(t) * r * 0.82, math.sin(t) * r * 0.82), (s, 0, 0), 0.22)
        for i in range(4):
            t = TAU * i / 4 + math.pi / 4
            bolt(q, (s * (x0 + 0.45), math.cos(t) * (r + 0.02), math.sin(t) * (r + 0.02)), (s, 0, 0), 0.24)


def adapter(q, s, x, y0, z0, y1, z1, th=0.3, r=0.24):
    """SIGNATURE. A bare steel adapter plate with cut corners and a new bolt in each."""
    plate(q, "Ivory", s, x, th, rect(y0, z0, y1, z1, 0.4), 0.08)
    for y in (y0 + 0.5, y1 - 0.5):
        for z in (z0 + 0.45, z1 - 0.45):
            bolt(q, (s * (x + th), y, z), (s, 0, 0), r)


def yoke(q, z0, z1, x, chs=("Accent", "Primary"), y0=-2.4, y1=2.0):
    """The two cheeks that carry the bearing, clamped from the receiver forward."""
    for s, ch in zip((1, -1), chs):
        plate(q, ch, s, x - 0.55, 0.55, [(y0, z0), (y1 - 1.2, z0), (y1, z0 + 1.0), (y1, z1 - 0.7), (y1 - 0.8, z1), (y0, z1)], 0.14)
        for y in (y0 + 0.45, y1 - 0.45):
            for z in (z0 + 0.5, z1 - 0.5):
                if y < 0 or z0 < -0.5:
                    bolt(q, (s * x, y, z), (s, 0, 0), 0.24)


def build():
    b = Remake("SalvageScattergun", (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)
    z, mz = 1.2, -1.2

    # ---- receiver: a dark core, flat sides made of three donor plates
    prism(k, "Hardware", -1.75, 1.75, [(-11.3, -1.7), (-10.2, -2.3), (-3.0, -2.3), (-1.8, -1.6), (-1.8, 2.5), (-3.0, 2.9), (-10.0, 2.7), (-11.5, 1.6)], 0.35)
    for s, rear, front, num in ((1, "Primary", "Secondary", "47"), (-1, "Primary", "Secondary", "19")):
        plate(k, rear, s, 1.65, 0.55, [(-11.7, -1.3), (-10.4, -2.45), (-7.3, -2.45), (-6.3, 2.55), (-9.9, 2.55), (-11.7, 1.3)], 0.18)
        plate(k, front, s, 1.65, 0.55, [(-5.0, -2.45), (-2.4, -2.45), (-1.9, -1.8), (-1.9, 2.55), (-5.8, 2.55)], 0.18)
        # a steel adapter across the seam, with a loading gate in it
        plate(k, "Ivory", s, 1.95, 0.4, [(-7.7, -2.0), (-4.5, -2.0), (-5.2, 2.1), (-8.3, 2.1)], 0.1)
        for y, zz in ((-7.25, -1.6), (-4.95, -1.6), (-7.75, 1.7), (-5.6, 1.7)):
            bolt(k, (s * 2.35, y, zz), (s, 0, 0), 0.24)
        plate(k, "Hardware", s, 2.3, 0.14, rect(-7.5, -0.55, -5.1, 0.85, 0.35), 0.04)
        shell(k, (s * 2.42, -7.25, 0.15), (0, 1, 0), "Accent", 1.95, 0.34)
        # rear plate: a ribbed access hatch and the old number
        number(k, side(s, 2.2, -9.2, 0.9), num, 1.3, "Hardware", 3 if s > 0 else 8)
        for i in range(3):
            plate(k, "Hardware", s, 2.15, 0.18, rect(-10.8 + i * 0.95, -1.65, -10.3 + i * 0.95, -0.45, 0.15), 0.04)
        for y, zz in ((-11.1, 0.9), (-7.6, -1.95), (-10.0, 2.1), (-7.1, 2.1)):
            bolt(k, (s * 2.2, y, zz), (s, 0, 0), 0.25)
        # front plate: a hinged cover
        plate(k, "Accent", s, 2.15, 0.25, rect(-4.2, -0.2, -2.5, 1.9, 0.3), 0.08)
        for zz in (0.25, 1.45):
            spun(k, "Ivory", (s * 2.45, -4.35, zz - 0.3), (s * 2.45, -4.35, zz + 0.3), [(0, 0.22), (1, 0.22)], 8)
        bolt(k, (s * 2.4, -2.9, 0.85), (s, 0, 0), 0.3)
        for y in (-4.4, -3.3):
            bolt(k, (s * 2.2, y, -1.6), (s, 0, 0), 0.26)
    # the back: a bolted breech cap
    cross(k, "Accent", -11.95, -11.4, box(-2.0, -1.2, 2.0, 1.4, 0.55))
    collar(k, "Ivory", 0, 0.1, -12.0, -11.8, 0.8, 10, 0.05)
    for x in (-1.45, 1.45):
        for zz in (-0.7, 0.9):
            bolt(k, (x, -11.93, zz), (0, -1, 0), 0.24)
    # belly: a keel plate with bolts
    prism(k, "Secondary", -1.3, 1.3, [(-6.4, -2.75), (-3.2, -2.75), (-2.6, -2.2), (-6.9, -2.2)], 0.14)
    for x in (-0.8, 0.8):
        for y in (-5.8, -3.7):
            bolt(k, (x, y, -2.75), (0, 0, -1), 0.24)

    # ---- barrel and tube magazine
    barrel(k, 0, z, -1.9, 8.8, 11.95, 1.12, 1.72, "Primary")
    collar(k, "Ivory", 0, z, -1.9, -1.1, 1.55, 12)
    collar(k, "Ivory", 0, z, 8.3, 8.8, 1.55, 12)
    for i in range(6):
        t = TAU * i / 6
        bolt(k, (math.cos(t) * 1.3, 8.8, z + math.sin(t) * 1.3), (0, 1, 0), 0.18)
    collar(k, "Secondary", 0, z, 9.5, 10.15, 1.6, 14)
    # a sleeve from the orange machine, clamped on the barrel
    collar(k, "Primary", 0, z, 2.7, 4.3, 1.42, 14)
    for y in (2.9, 4.1):
        collar(k, "Ivory", 0, z, y - 0.17, y + 0.17, 1.56, 14, 0.05)
    for a in (-1.0, 1.0, -0.0 + math.pi):
        bolt(k, (math.cos(a) * 1.42, 3.5, z + math.sin(a) * 1.42), (math.cos(a), 0, math.sin(a)), 0.26)
    collar(k, "Ivory", 0, z, -0.3, 0.5, 1.5, 12)
    # pierced heat shield, cut from another gun
    collar(k, "Secondary", 0, z, 5.9, 8.0, 1.45, 12, 0.1)
    for i in range(12):
        if i in (9,):
            continue
        t = TAU * i / 12
        d = V(math.cos(t), 0, math.sin(t))
        y = 6.5 if i % 2 else 7.4
        spun(k, "Hardware", V(0, y, z) + d * 1.3, V(0, y, z) + d * 1.47, [(0, 0.3), (1, 0.3)], 8)
    lathe(k, "Hardware", 0, mz, [(-1.9, 0.82), (8.2, 0.82)], 10)
    collar(k, "Ivory", 0, mz, 8.0, 8.55, 1.02, 10)
    collar(k, "Accent", 0, mz, 8.5, 9.1, 0.72, 6)
    # clamp that joins both, one strap and a bead
    for y0, y1, ch in ((5.0, 5.7, "Accent"), (7.95, 8.45, "Hardware")):
        cross(k, ch, y0, y1, [(-1.0, mz - 1.0), (1.0, mz - 1.0), (1.35, mz), (0.75, 0), (1.5, z - 0.4), (1.5, z + 0.5), (0.7, z + 1.45), (-0.7, z + 1.45), (-1.5, z + 0.5), (-1.5, z - 0.4), (-0.75, 0), (-1.35, mz)])
        for s in (1, -1):
            bolt(k, (s * 1.5, (y0 + y1) / 2, z), (s, 0, 0), 0.24)
            bolt(k, (s * 1.3, (y0 + y1) / 2, mz), (s, 0, 0), 0.24)
    prism(k, "Ivory", -0.22, 0.22, [(2.6, z + 1.35), (8.4, z + 1.35), (8.4, z + 1.75), (2.6, z + 1.75)], 0.07)
    for y in (2.9, 5.3, 8.1):
        prism(k, "Hardware", -0.32, 0.32, [(y - 0.25, z + 0.9), (y + 0.25, z + 0.9), (y + 0.25, z + 1.5), (y - 0.25, z + 1.5)], 0.07)
    bolt(k, (0, 8.1, z + 1.75), (0, 0, 1), 0.28, "Copper")

    # ---- forearm: two donor cheeks round the tube, held by a ratchet strap
    for s, ch in ((1, "Primary"), (-1, "Primary")):
        plate(k, ch, s, 0.55, 0.85, [(2.4, mz - 1.3), (4.7, mz - 1.15), (5.05, mz - 0.6), (5.05, mz + 0.75), (2.4, mz + 0.85)], 0.25)
        for y in (2.9, 4.5):
            bolt(k, (s * 1.4, y, mz - 0.55), (s, 0, 0), 0.24)
        plate(k, "Hardware", s, 1.36, 0.12, rect(2.8, mz + 0.0, 4.6, mz + 0.35, 0.12), 0.03)
    loop = [(-1.55, mz + 0.95), (1.55, mz + 0.95), (1.55, mz - 1.0), (0.9, mz - 1.5), (-0.9, mz - 1.5), (-1.55, mz - 1.0)]
    strap(k, [(x, 3.65, zz) for x, zz in loop], (0, 1, 0), 0.6, 0.18, "Gold")
    ratchet(k, (0, 3.65, mz - 1.55), (1, 0, 0), (0, 0, -1), 0.6)

    # ---- bearing on its cheeks
    yoke(k, -2.0, 2.3, 2.3, ("Accent", "Accent"))
    bearings(k, 2.3, ("Secondary", "Secondary"), 2.05)

    # ---- the big steel loop of the lever
    pts = [(0, -4.3, -2.2), (0, -3.9, -3.5), (0, -5.0, -4.55), (0, -8.6, -4.55), (0, -10.0, -3.6), (0, -9.4, -2.2)]
    pipe(k, "Ivory", pts, 0.45, 6, 3)
    pipe(k, "Ivory", [(0, -7.0, -2.2), (0, -6.6, -3.2), (0, -5.0, -4.4)], 0.32, 6, 3)
    for y, zz in ((-8.2, -4.55), (-5.6, -4.55)):
        spun(k, "Primary", (0, y - 0.45, zz), (0, y + 0.45, zz), [(0, 0.52), (0.15, 0.66), (0.85, 0.66), (1, 0.52)], 8)
    for y in (-4.3, -9.4):
        prism(k, "Hardware", -0.75, 0.75, [(y - 0.6, -2.85), (y + 0.6, -2.85), (y + 0.6, -2.0), (y - 0.6, -2.0)], 0.15)
        for s in (1, -1):
            bolt(k, (s * 0.75, y, -2.4), (s, 0, 0), 0.34)

    # ---- the shells across the roof, in a carrier with a lip on each side
    prism(k, "Hardware", -1.55, 1.55, [(-10.5, 2.6), (-3.1, 2.75), (-3.1, 3.15), (-10.5, 3.05)], 0.14)
    for s in (1, -1):
        prism(k, "Ivory", *sorted((s * 1.3, s * 1.75)), [(-10.6, 2.6), (-3.0, 2.75), (-3.0, 3.45), (-10.6, 3.3)], 0.08)
        for y in (-9.7, -6.8, -3.9):
            bolt(k, (s * 1.75, y, 3.0), (s, 0, 0), 0.22)
    for i in range(5):
        y = -9.75 + i * 1.5
        s = 1 if i % 2 == 0 else -1
        shell(k, (-s * 1.95, y, 3.75), (s, 0, 0), "Accent" if i % 2 == 0 else "Secondary", 3.9, 0.66)
        for x in (-0.75, 0.85):
            cross(k, "Hardware", y - 0.3, y + 0.3, [(x - 0.22, 2.9), (x + 0.22, 2.9), (x + 0.22, 4.5), (x + 0.1, 4.62), (x - 0.1, 4.62), (x - 0.22, 4.5)], 0.05)
    # cocking hammer behind the shells
    prism(k, "Hardware", -0.4, 0.4, [(-11.5, 2.0), (-10.6, 2.4), (-11.2, 3.3), (-11.95, 3.7), (-11.9, 3.0)], 0.12)
    return b
