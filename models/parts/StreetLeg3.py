"""Fire Shutter: a street-garage leg with one flared cobalt cover on the thigh and five stepped shutter slats down the shin.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_street import *  # noqa: F403
from parts.StreetLeg import (
    ANKLE, HIP, KNEE, MESHES, V, SX, beam, bolt, bolts, clamp, coilover, cyl, drum, endbolts, endrim, exhaust, holes, hose, louvre, make, on, plane,
    plate, side, socket, sole, strip, tubed, twin,
)  # fmt: skip

GRADE = "Street"
PLAIN = 9500


def lip(q, y, z, w, r=0.36, ch="Secondary"):
    """A rolled edge under a cover."""
    tubed(q, ch, (-w, y, z), (w, y, z), r, 8)


def thigh(q):
    socket(q)
    drum(q, HIP, 4.6, 3.0)
    beam(q, "Hardware", (0, -1.4, 18.5), (0, 2.4, 2.4), 2.3, 2.0, 2.4, 1.7)
    # the flared cover: a narrow collar, then the skirt over a dark gap
    upper = [(2.6, 22.6), (4.0, 21.0), (4.8, 16.4)]
    lower = [(4.7, 15.4), (5.9, 12.0), (7.0, 6.0), (6.7, 4.2)]
    plate(q, "Primary", upper, [2.6, 3.2, 3.8], 2.2)
    plate(q, "Primary", lower, [4.0, 4.7, 5.6, 5.3], 2.3)
    twin(q, upper, gap=0.7, w=0.8)
    twin(q, lower, gap=0.7, w=0.8)
    bolts(q, upper, (0.15, 0.85), (-2.4, 2.4))
    for s in (-1, 1):
        holes(q, plane(lower, 0.2, x=s * 3.0), ((0, 0.9), (0, -0.4), (0, -1.7)), 0.46)
        louvre(q, plane(lower, 0.67, x=s * 3.5, lift=0.02), 2.6, 4.0, 4)
    bolts(q, lower, (0.93,), (-3.9, -1.9, 1.9, 3.9))
    lip(q, 6.35, 4.15, 4.9, 0.42, "Accent")
    for x in (-3.0, 3.0):
        tubed(q, "Detail", (x - 0.45, 6.35, 4.15), (x + 0.45, 6.35, 4.15), 0.62, 8)
    for s in (-1, 1):
        # the end of the long cover: a white rim, a dark seam across it and bolts
        endrim(q, lower, [4.0, 4.7, 5.6, 5.3], 2.3, s, d0=0.45, d1=1.05)
        endrim(q, lower, [4.0, 4.7, 5.6, 5.3], 2.3, s, "Hardware", d0=1.6, d1=1.95)
        endbolts(q, lower, [4.0, 4.7, 5.6, 5.3], (0.2, 0.48, 0.76), 1.33, s)
        endrim(q, upper, [2.6, 3.2, 3.8], 2.2, s, d0=0.45, d1=1.05)
        # flank covers, two layers, with a white edge at the foot
        side(q, "Primary", [(-1.4, 17.4), (2.6, 16.6), (4.8, 6.4), (0.6, 5.6), (-0.6, 9.0)], s * 2.4, s * 3.9)
        side(q, "Hardware", [(-0.4, 15.2), (1.8, 14.8), (3.2, 8.4), (0.8, 8.0)], s * 3.8, s * 4.15, 0.1)
        for z, y in ((13.7, -0.1), (11.9, 0.3), (10.1, 0.7)):
            side(q, "Primary", [(y, z), (y + 2.2, z - 0.4), (y + 2.3, z + 0.3), (y + 0.1, z + 0.7)], s * 4.0, s * 4.5, 0.1)
        side(q, "Secondary", [(0.4, 7.4), (4.3, 8.1), (4.6, 7.0), (0.5, 6.3)], s * 3.8, s * 4.2, 0.1)
        # behind: a coil-over on each side of the bone, and a pipe beside it
        coilover(q, (s * 1.8, -4.1, 16.8), (s * 1.8, -1.4, 4.4), 1.05)
        beam(q, "Hardware", (s * 1.8, -4.1, 16.8), (s * 1.8, -1.2, 17.8), 0.6, 0.7)
        beam(q, "Hardware", (s * 1.8, -1.4, 4.4), (s * 1.8, 1.4, 4.4), 0.55, 0.65)
        exhaust(q, [(s * 3.6, -1.2, 18.2), (s * 4.2, -2.9, 15.0), (s * 4.1, -2.3, 11.0), (s * 3.7, -1.4, 8.6)], 0.62, 2.4, (0.24, 0.55, 0.86))
    cyl(q, "Detail", (-3.4, -4.1, 17.2), (3.4, -4.1, 17.2), 0.7, 10)
    hose(q, [(0, -2.9, 17.0), (0, -3.4, 12.6), (0, -2.2, 8.0), (0, -0.2, 5.4)], 0.34)


def slat_line(i):
    z, y = -3.0 - i * 2.9, 3.8 - i * 0.72
    return [(y + 0.5, z + 0.5), (y + 1.5, z - 0.9), (y + 2.0, z - 2.2)]


def shin(q):
    drum(q, KNEE, 4.25, 3.0)
    knee = [(5.2, 2.8), (6.9, 1.2), (6.5, -1.0), (5.4, -1.8)]
    plate(q, "Primary", knee, [2.4, 3.4, 3.2, 2.2], 1.3)
    twin(q, knee, gap=0.4, w=0.5)
    bolts(q, knee, (0.3, 0.75), (-2.3, 2.3))
    for s in (-1, 1):
        beam(q, "Hardware", (s * 2.0, 3.0, 0.8), (s * 2.0, 5.6, 0.8), 0.6, 1.0)
        # the post behind, and a polished ram on each side
        beam(q, "Hardware", (s * 1.5, 0.8, -1.0), (s * 1.5, -2.6, -18.0), 0.7, 0.9)
        a, b = V(s * 3.3, 2.6, -1.4), V(s * 3.3, -1.3, -17.0)
        tubed(q, "Hardware", a, a.lerp(b, 0.55), 0.95, 10)
        tubed(q, "Accent", a.lerp(b, 0.5), b, 0.55, 8)
        for k in (0.1, 0.34):
            clamp(q, a.lerp(b, k), b - a, 0.95, "Accent", 0.7)
        clamp(q, a.lerp(b, 0.53), b - a, 0.95, "Detail", 0.6)
        clamp(q, a.lerp(b, 0.78), b - a, 0.55, "Detail", 0.7)
        for e in (a, b):
            tubed(q, "Detail", e - SX * 1.0, e + SX * 1.0, 0.8, 8)
            beam(q, "Hardware", (s * 1.4, e.y, e.z), (s * 3.0, e.y, e.z), 0.5, 0.6)
    # five shutter slats, each with a white rolled edge
    for i in range(5):
        line = slat_line(i)
        w = [4.6, 5.0, 4.9] if i < 4 else [4.4, 4.6, 4.3]
        plate(q, "Primary", line, w, 0.9)
        twin(q, line, gap=0.7, w=0.8)
        y, z = line[-1]
        lip(q, y - 0.15, z - 0.05, w[-1] - 0.2)
        if i in (0, 4):
            bolts(q, line, (0.38,), (-3.9, 3.9), r=0.36)
        for s in (-1, 1):
            f = plane(line, 0.45, x=s * 2.75)
            q.slab("Hardware", f, box(-0.75, -0.55, 0.75, 0.55), 0.2, 0.05)
            tubed(q, "Accent", f @ V(-0.55, 0, 0.3), f @ V(0.55, 0, 0.3), 0.2, 6)
            # the arm that holds the slat on the post behind it
            y1, z1 = line[1]
            post = 0.8 + (z1 + 1.0) * 0.2
            beam(q, "Detail", (s * 1.5, post, z1), (s * 2.4, y1 - 0.6, z1), 0.6, 0.55)
    for y, z in ((0.9, -4.8), (-1.4, -16.0)):
        cyl(q, "Detail", (-2.6, y, z), (2.6, y, z), 0.7, 10)
    # the calf: a tank on two bands, two braided hoses and a tail pipe on each side
    cyl(q, "Accent", (0, -1.7, -5.4), (0, -2.9, -11.4), 1.5, 12)
    for k in (0.2, 0.72):
        p = V(0, -1.7, -5.4).lerp(V(0, -2.9, -11.4), k)
        tubed(q, "Primary", p + V(0, 0.08, 0.4), p - V(0, 0.08, 0.4), 1.75, 12)
    for s in (-1, 1):
        hose(q, [(s * 2.0, 0.2, -2.6), (s * 2.3, -2.8, -6.0), (s * 2.3, -3.6, -10.6), (s * 1.9, -2.6, -15.2)])
    exhaust(q, [(0, -2.6, -10.8), (0, -3.6, -12.4), (0, -4.3, -13.6)], 0.8, 2.4)


def foot(q):
    drum(q, ANKLE, 3.0, 1.85)
    beam(q, "Hardware", (0, -2.6, -19.6), (0, -1.8, -23.6), 2.2, 1.8, 3.0, 2.8)
    heel_y = -7.8
    # two long toes, split down the middle
    for s in (-1, 1):
        x = s * 2.75
        sole(q, [(x - 2.3, -0.6), (x + 2.3, -0.6), (x + 2.3, 6.4), (x + 1.6, 8.0), (x - 1.6, 8.0), (x - 2.3, 6.4)], 2.3)
        toe = [(-0.2, -20.6), (3.4, -21.6), (7.0, -23.4)]
        plate(q, "Primary", toe, [1.7, 2.25, 1.35], 1.2, x=x)
        strip(q, "Secondary", toe, x - 0.45, x + 0.45)
        bolts(q, toe, (0.3,), (s * 4.3,), r=0.3)
        side(q, "Primary", [(-0.6, -23.8), (-0.4, -21.8), (3.4, -22.6), (6.4, -23.8)], s * 4.0, s * 5.2)
        side(q, "Secondary", [(0.0, -23.3), (0.1, -22.6), (3.2, -23.1), (3.8, -23.4)], s * 5.1, s * 5.45, 0.1)
        cyl(q, "Accent", (x - 1.0, 7.55, -24.1), (x + 1.0, 7.55, -24.1), 0.4, 8)
        a, b = V(s * 3.4, -2.4, -18.9), V(s * 2.9, 3.4, -21.6)
        tubed(q, "Hardware", a, a.lerp(b, 0.6), 0.55, 8)
        tubed(q, "Accent", a.lerp(b, 0.55), b, 0.34, 8)
        coil(q, "Ivory", a.lerp(b, 0.24), a.lerp(b, 0.78), 0.75, 3, 0.22, 4, 8)
        for e in (a, b):
            tubed(q, "Detail", e - SX * 0.65, e + SX * 0.65, 0.5, 6)
    sole(q, [(-2.0, heel_y), (2.0, heel_y), (4.4, -5.4), (4.4, -0.4), (-4.4, -0.4), (-4.4, -5.4)], 4.4)
    heel = [(-1.6, -20.6), (-5.2, -21.8), (-7.6, -23.7)]
    plate(q, "Primary", heel, [2.6, 3.4, 2.0], 1.4, -1)
    twin(q, heel, -1, gap=0.5, w=0.6)
    bolts(q, heel, (0.35,), (-2.0, 2.0), -1)


def build():
    return make("StreetLeg3", (thigh, shin, foot))
