"""Toolbox Leg: a mechanic's leg with a haunch of two donor shells and an armored machine box on the calf.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_salvage import *  # noqa: F403
from parts.SalvageLeg import (
    ANKLE, HIP, KNEE, MESHES, XA, V, adapter, armor, beam, box_, bracket, buckle, chip, clamp, cyl, drum, finish, hexb, hole, hose, ram, side, slot, socket,
)  # fmt: skip

GRADE = "Salvage"
PLAIN = 9000


def thigh(q):
    socket(q, "Secondary")
    beam(q, "Hardware", HIP, V(0, 0.4, 10.0), 1.9, 1.6)
    beam(q, "Hardware", V(0, 0.4, 10.0), KNEE, 1.6, 1.4)
    # the front of the haunch: a sea green shell over a dark liner
    armor(q, "Hardware", [(3.0, 22.4), (5.4, 18.0), (5.0, 11.4), (3.8, 5.6)], [3.4, 4.9, 3.7, 2.0], 2.0)
    armor(q, "Accent", [(4.1, 22.9), (6.8, 18.0), (6.4, 11.6), (4.9, 5.2)], [3.8, 5.4, 4.3, 2.4], 1.1)
    number(q, face((0, 6.66, 14.8), (-1, 0, 0), (0, 0.06, 1), (0, 1, 0)), "58", 3.0, "Secondary", 17, 0.12)
    adapter(q, (0, 6.45, 19.0), (-1, 0, 0), V(0, -0.5, 0.87), 6.4, 2.0, 0.4, 0.32)
    adapter(q, (0, 5.75, 8.8), (-1, 0, 0), V(0, 0.23, 0.97), 4.6, 2.4, 0.4, 0.3, slots=1)
    for x in (-3.9, 3.9):
        hexb(q, (x, 6.75, 16.6), (0, 1, 0), 0.4)
        hole(q, (x * 0.88, 6.45, 12.4), (0, 1, 0), 0.34)
    chip(q, (-2.2, 6.55, 12.2), (-1, 0, 0.3), (0.3, 0, 1), 1.0, 51)
    chip(q, (2.6, 6.75, 17.2), (-1, 0, 0), (0, 0, 1), 0.8, 53)
    # the back shell: truck white, pressed ribs, on its own liner
    armor(q, "Hardware", [(-3.0, 21.0), (-5.0, 16.4), (-2.4, 10.2)], [2.6, 4.2, 2.0], 1.6, -1)
    armor(q, "Secondary", [(-4.0, 21.5), (-6.3, 16.4), (-3.1, 9.6)], [3.0, 4.8, 2.4], 1.0, -1)
    u = V(0, 0.41, 0.91)
    for t in (0.0, 1.1, 2.2):
        slot(q, V(0, -5.97, 15.6) + u * t * 0.9, (1, 0, 0), u, 3.8, 0.45, "Hardware", 0.25)
    adapter(q, (0, -4.7, 12.6), (1, 0, 0), V(0, -0.43, 0.9), 4.2, 2.2, 0.35, 0.28)
    for x in (-3.3, 3.3):
        hexb(q, (x, -6.3, 16.6), (0, -1, 0), 0.4)
    back_ = V(0, -0.91, 0.41)

    def shell(x, z):
        return V(x, -6.3 + (z - 16.4) * 0.451, z)

    adapter(q, shell(-1.0, 20.2), (1, 0, 0), u, 3.4, 1.7, 0.35, 0.26)
    number(q, face(shell(2.0, 20.0) + back_ * 0.02, (1, 0, 0), u, back_), "2", 1.7, "Primary", 37, 0.08)
    loop = [(-4.2, -4.3, 18.5), (-4.2, -5.25, 18.5), (-3.6, -5.55, 18.5), (3.6, -5.55, 18.5), (4.2, -5.25, 18.5), (4.2, -4.3, 18.5), (3.0, -3.9, 18.5), (-3.0, -3.9, 18.5)]
    strap(q, loop, (0, 0, 1), 0.9, 0.22)
    buckle(q, (1.6, -5.7, 18.5), (-1, 0, 0), (0, -1, 0))
    # the upper slope of the front plate
    for x in (-1.3, 1.3):
        slot(q, (x, 4.98, 21.3), (-1, 0, 0), (0, -0.48, 0.87), 1.9, 0.5, "Hardware", 0.22)
        hexb(q, (x * 2.3, 4.98, 21.3), (0, 0.87, 0.48), 0.4)
    # flanks of the two shells: steel cheeks that bolt them to the core
    for s in (-1, 1):
        out = V(s, 0, 0)
        ch = "Secondary" if s > 0 else "Accent"
        side(q, "Ivory", [(0.3, 20.2), (3.4, 20.6), (4.0, 17.2), (1.4, 14.8), (0.0, 16.2)], s * 2.9, s * 3.75, 0.2)
        for y, z in ((1.1, 19.2), (2.9, 19.4), (2.8, 17.2), (1.2, 16.4)):
            hexb(q, (s * 3.75, y, z), out, 0.34)
        side(q, "Primary", [(-4.6, 17.8), (-1.6, 18.2), (-0.8, 14.6), (-2.2, 12.0), (-4.2, 13.4)], s * 2.6, s * 3.9, 0.2)
        for y, z in ((-3.6, 16.6), (-2.2, 13.8)):
            hexb(q, (s * 3.9, y, z), out, 0.36)
        slot(q, (s * 3.9, -2.8, 15.4), (0, s, 0), (0, 0, 1), 1.8, 0.5, "Hardware", 0.2)
        # the doubled brackets from the shells down to the knee
        bracket(q, (s * 2.3, 3.5, 9.4), (s * 2.7, 2.2, 3.4), 0.7, 0.28, "Ivory", "Primary" if s > 0 else "Accent")
        a, b = V(s * 1.5, -3.5, 12.0), V(s * 1.5, -1.0, 3.8)
        ram(q, a, b, 0.7, "Primary" if s > 0 else "Secondary")
        clamp(q, a, b, 0.3, 0.95)
        clamp(q, a, b, 0.82, 0.7, "Hardware")
        hose(q, [(s * 2.9, -0.8, 21.0), (s * 4.1, -0.4, 15.0), (s * 3.6, -0.6, 9.4), (s * 2.0, 0.2, 6.0)], 0.36, 2, 3)
    cyl(q, "Hardware", (-2.9, -1.0, 3.8), (2.9, -1.0, 3.8), 0.7, 10)
    cyl(q, "Hardware", (-2.4, -3.5, 12.0), (2.4, -3.5, 12.0), 0.75, 10)
    beam(q, "Hardware", (0, -3.3, 12.4), (0, -0.4, 14.6), 1.3, 0.8)
    # the strap round the front shell
    loop = [(-4.7, 3.6, 13.4), (-4.9, 5.9, 13.4), (-4.2, 7.0, 13.4), (4.2, 7.0, 13.4), (4.9, 5.9, 13.4), (4.7, 3.6, 13.4), (3.6, 3.1, 13.4), (-3.6, 3.1, 13.4)]
    strap(q, loop, (0, 0, 1), 1.0, 0.24)
    ratchet(q, (-2.6, 7.15, 13.4), (1, 0, 0), (0, 1, 0), 0.62)


def shin(q):
    drum(q, KNEE, 3.1, 4.3, "Accent")
    # the knee guard: one steel hinged lid with a lip, on two sea green lugs
    armor(q, "Ivory", [(5.6, 4.5), (7.1, 2.4), (7.2, 0.0), (6.0, -1.7)], [2.8, 3.8, 3.8, 3.0], 0.9)
    slot(q, (0, 7.15, 1.2), (-1, 0, 0), (0, 0, 1), 4.2, 1.2, "Hardware", 0.25)
    slot(q, (0, 7.35, 1.2), (-1, 0, 0), (0, 0, 1), 3.2, 0.45, "Primary", 0.25)
    for x in (-2.9, 2.9):
        hexb(q, (x, 7.15, -0.3), (0, 1, 0), 0.4)
        hexb(q, (x, 7.1, 2.5), (0, 1, 0), 0.4)
    cyl(q, "Hardware", (-2.4, 5.6, 4.5), (2.4, 5.6, 4.5), 0.55, 8)
    for x in (-3.1, 3.1):
        box_(q, "Accent", x - 0.65, x + 0.65, 4.0, 6.4, -0.6, 2.8, 0.4)
    # the shin bone
    beam(q, "Hardware", (0, 2.6, 0.0), (0, -0.4, -9.0), 2.4, 1.8)
    beam(q, "Hardware", (0, -0.4, -9.0), (0, -2.6, -18.8), 2.2, 1.6, 1.9, 1.3)
    # the slim front: truck white, on a steel adapter
    armor(q, "Hardware", [(4.0, -2.6), (3.4, -7.8), (1.4, -13.0), (0.1, -16.8)], [2.7, 3.0, 2.8, 3.0], 1.8)
    armor(q, "Secondary", [(5.3, -2.5), (4.9, -7.8), (3.0, -13.0), (1.7, -17.0)], [3.1, 3.6, 3.3, 3.5], 1.1)
    number(q, face((0, 4.96, -7.0), (-1, 0, 0), (0, 0.08, 1), (0, 1, 0)), "3", 3.2, "Primary", 23, 0.12)
    adapter(q, (0, 5.3, -3.8), (-1, 0, 0), V(0, 0.08, 1), 5.0, 1.7, 0.4, 0.3, slots=1)
    adapter(q, (0, 3.05, -13.2), (-1, 0, 0), V(0, 0.36, 0.93), 5.4, 2.6, 0.45, 0.32)
    for x in (-2.6, 2.6):
        hexb(q, (x, 4.95, -8.6), (0, 1, 0.2), 0.4)
        hole(q, (x * 0.95, 4.3, -10.4), (0, 1, 0.35), 0.32)
    chip(q, (1.2, 4.3, -10.4), (-1, 0, 0), (0, 0.36, 1), 0.9, 61)
    # the tool chest on the calf: the upper tray and the body with its drawers, machine orange
    side(q, "Primary", [(-5.7, -1.6), (-5.0, -0.9), (0.2, -0.8), (0.9, -1.6), (0.5, -5.9), (-6.3, -6.1)], -4.9, 4.9, 0.35)
    side(q, "Primary", [(-5.7, -1.6), (-5.0, -0.9), (0.2, -0.8), (0.9, -1.6), (0.5, -5.9), (-6.3, -6.1)], 4.9, -4.9, 0.35)
    body = [(-6.0, -6.9), (0.4, -6.7), (-0.9, -15.6), (-1.7, -16.4), (-6.5, -16.0), (-6.9, -15.2)]
    side(q, "Primary", body, 0.0, 5.0, 0.35)
    side(q, "Primary", body, 0.0, -5.0, 0.35)
    box_(q, "Hardware", -4.4, 4.4, -6.0, 0.2, -7.0, -5.8, 0.2)
    # the back is machine armor: on the body a louvred plate, two ribs and a patch, above it a bolted round hatch
    n = V(0, -1.0, 0.11).normalized()
    up = V(0, 0.11, 1.0).normalized()

    def back(x, z):
        return V(x, -6.0 + (z + 6.9) * 0.108, z)

    q.slab("Hardware", frame(back(1.1, -10.6) - n * 0.1, (1, 0, 0), up), box(-3.0, -3.2, 3.0, 3.2, 0.6), 0.35, 0.1)
    for i in range(5):
        slot(q, back(1.1, -8.3 - i * 1.15) + n * 0.25, (1, 0, 0), up, 5.0, 0.62, "Secondary", 0.35)
    for x in (-3.8, -2.6):
        beam(q, "Ivory" if x < -3 else "Primary", back(x, -7.4) + n * 0.15, back(x, -13.6) + n * 0.15, 0.36, 0.3)
    adapter(q, back(-0.7, -14.7), (1, 0, 0), up, 6.4, 1.6, 0.4, 0.28)
    hexb(q, back(3.6, -14.7), n, 0.45)
    nb = V(0, -1.0, 0.13).normalized()
    ub = V(0, 0.13, 1.0).normalized()

    def tray(x, z):
        return V(x, -5.7 + (z + 1.6) * 0.133, z)

    spun(q, "Ivory", tray(-2.0, -3.7) - nb * 0.1, tray(-2.0, -3.7) + nb * 0.45, [(0, 1.85), (1, 1.75)], 14)
    spun(q, "Accent", tray(-2.0, -3.7) + nb * 0.35, tray(-2.0, -3.7) + nb * 0.75, [(0, 0.95), (1, 0.75)], 14)
    for i in range(6):
        t = TAU * i / 6 + 0.3
        hexb(q, tray(-2.0 + math.cos(t) * 1.35, -3.7 + math.sin(t) * 1.35) + nb * 0.4, nb, 0.28)
    for i in range(3):
        slot(q, tray(2.2 + i * 0.25, -2.6 - i * 1.0), (1, 0, 0), ub, 3.2, 0.45, "Hardware", 0.25)
    # a joining plate across the seam, off center
    adapter(q, (2.4, -6.35, -6.4), (1, 0, 0), (0, 0.1, 1), 2.8, 2.6, 0.5, 0.3)
    for s in (-1, 1):
        out = V(s, 0, 0)
        # joining plates across the seam, corner guards
        adapter(q, (s * 4.95, -4.3 if s > 0 else -3.4, -6.5), (0, s, 0), (0, 0, 1), 3.0, 2.2, 0.45, 0.3)
        adapter(q, (s * 4.95, -0.9 if s > 0 else -0.6, -6.2), (0, s, 0), (0, 0, 1), 1.6, 2.6, 0.35, 0.26)
        for pts in ([(-6.9, -14.2), (-5.1, -16.1), (-6.5, -16.0), (-6.9, -15.2)], [(-2.6, -16.4), (-1.0, -14.6), (-0.9, -15.6), (-1.7, -16.4)]):
            side(q, "Hardware", pts, s * 4.9, s * 5.4, 0.12)
        # ribs of the chest wall, a name plate and its number
        for z in (-12.9, -14.0):
            slot(q, (s * 5.0, -3.9 - (-z - 12.9) * 0.12, z), (0, s, 0), (0, 0, 1), 4.2, 0.45, "Primary", 0.25)
        side(q, "Hardware", [(-5.4, -8.2), (-1.0, -8.0), (-1.4, -11.7), (-5.7, -11.7)], s * 4.9, s * 5.15, 0.1)
        number(q, face((s * 5.2, -3.4, -9.9), (0, s, 0), (0, 0, 1), out), "14" if s > 0 else "6", 2.4, "Secondary", 29 + s, 0.05)
        for y, z in ((-4.8, -2.4), (-0.3, -2.2)):
            hexb(q, (s * 4.9, y, z), out, 0.36)
        for k in range(3):
            slot(q, (s * 4.9, -3.6 + k * 1.1, -3.4), (0, 0, 1), (0, -s, 0), 2.2, 0.45, "Hardware", 0.2)
        bracket(q, (s * 2.6, -0.2, -15.2), (s * 2.6, -2.4, -17.6), 0.6, 0.26, "Ivory", "Accent")
    # a patch and two breather stubs on top, and the drain hoses between the calf box and the front plate
    adapter(q, (-1.4, -2.7, -0.95), (1, 0, 0), (0, 1, 0.02), 4.6, 2.6, 0.35, 0.28)
    for x, y in ((2.4, -3.6), (3.4, -1.6)):
        spun(q, "Ivory", (x, y, -1.2), (x, y, -0.35), [(0, 0.65), (1, 0.55)], 8)
    for s in (-1, 1):
        hose(q, [(s * 2.9, 1.0, -2.4), (s * 3.6, 1.6, -8.0), (s * 2.9, 0.4, -12.6), (s * 2.0, -0.8, -15.4)], 0.36, 2, 2)
    buckle(q, (0, 5.4, -5.6), (1, 0, 0), (0, 1, 0))
    loop = [(-3.9, 1.8, -5.6), (-3.8, 4.7, -5.6), (-3.0, 5.45, -5.6), (3.0, 5.45, -5.6), (3.8, 4.7, -5.6), (3.9, 1.8, -5.6), (3.0, 1.2, -5.6), (-3.0, 1.2, -5.6)]
    strap(q, loop, (0, 0, 1), 0.85, 0.22)


def foot(q):
    drum(q, ANKLE, 2.05, 3.9, "Primary", 3)
    beam(q, "Hardware", (0, -2.6, -19.0), (0, -1.6, -23.4), 2.6, 1.6, 2.9, 2.4)
    # the sole in two halves with a gap, and treads under it
    for y0, y1 in ((-7.4, -0.6), (0.2, 7.5)):
        q.slab("Hardware", frame((0, 0, -24.7), (1, 0, 0), (0, 1, 0)), box(-5.0, y0, 5.0, y1, 1.6), 1.1, 0.2)
        for k in (0.28, 0.72):
            y = y0 + (y1 - y0) * k
            box_(q, "Hardware", -4.4, 4.4, y - 0.7, y + 0.7, -25.0, -24.6, 0.15)
    # the toe: a dark liner and a truck white cap, an orange bumper
    armor(q, "Hardware", [(0.4, -21.0), (3.2, -22.2), (6.4, -23.6)], [2.6, 3.8, 2.7], 1.0)
    armor(q, "Secondary", [(0.5, -19.4), (3.4, -20.9), (7.4, -23.2)], [3.0, 4.8, 3.2], 1.2)
    spun(q, "Primary", (-3.2, 7.2, -23.6), (3.2, 7.2, -23.6), [(0, 0.55), (0.08, 0.75), (0.92, 0.75), (1, 0.55)], 14)
    adapter(q, (0, 4.6, -21.55), (-1, 0, 0), V(0, -0.89, 0.46), 5.2, 2.2, 0.4, 0.3, slots=1)
    for x in (-2.4, 2.4):
        cyl(q, "Hardware", (x - 0.8, 0.5, -19.45), (x + 0.8, 0.5, -19.45), 0.5, 8)
        hexb(q, (x * 1.1, 2.4, -20.2), (0, 0.46, 0.89), 0.42)
    # the heel: sea green
    armor(q, "Hardware", [(-2.0, -21.6), (-4.4, -22.4), (-6.8, -23.8)], [2.6, 3.4, 2.6], 0.9, -1)
    armor(q, "Accent", [(-1.6, -20.0), (-4.6, -21.2), (-7.6, -23.2)], [3.0, 4.2, 3.2], 1.2, -1)
    adapter(q, (0, -5.3, -21.65), (1, 0, 0), V(0, 0.93, 0.37), 4.0, 2.0, 0.4, 0.3)
    for s in (-1, 1):
        out = V(s, 0, 0)
        # flank plates of the boot with their bolts
        side(q, "Primary", [(1.0, -23.9), (1.0, -21.4), (2.6, -21.3), (5.6, -23.0), (5.6, -23.9)], s * 4.2, s * 5.7, 0.25)
        for y, z in ((2.0, -22.4), (4.4, -23.2)):
            hexb(q, (s * 5.7, y, z), out, 0.4)
        side(q, "Ivory", [(-5.6, -23.9), (-5.2, -22.6), (-2.0, -21.6), (-1.4, -23.9)], s * 4.0, s * 5.2, 0.2)
        for y, z in ((-4.4, -23.0), (-2.4, -22.8)):
            hexb(q, (s * 5.2, y, z), out, 0.36)
        ram(q, (s * 2.4, 2.8, -20.9), (s * 2.9, -0.4, -19.0), 0.42, "Accent")
        bracket(q, (s * 2.4, -4.8, -21.4), (s * 2.9, -3.2, -19.6), 0.55, 0.26, "Ivory", "Secondary")
    chip(q, (2.6, 2.4, -20.4), (-1, 0, 0), (0, -0.46, 0.89), 0.8, 71)


def build():
    b = Remake("SalvageLeg3", (12, 16, 50), PAINT, MESHES)
    return finish(b, (("thigh", thigh), ("shin", shin), ("foot", foot)))
