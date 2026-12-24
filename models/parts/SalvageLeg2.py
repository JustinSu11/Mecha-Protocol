"""Leaf Spring: a leg with two yoke slabs and a boom cylinder in the thigh, and a truck's own leaf springs behind the shin.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_salvage import *  # noqa: F403
from parts.SalvageLeg import (
    ANKLE, HIP, KNEE, MESHES, XA, V, adapter, armor, beam, box_, bracket, chip, clamp, cyl, drum, finish, hexb, hole, hose, side, slot, socket,
)  # fmt: skip

GRADE = "Salvage"
PLAIN = 9000


def tube_(q, ch, a, b, r, sides=14):
    spun(q, ch, a, b, [(0, r * 0.86), (0.06, r), (0.94, r), (1, r * 0.86)], sides)


def thigh(q):
    socket(q, "Primary")
    beam(q, "Hardware", HIP, V(0, 1.2, 10.0), 2.2, 1.8)
    beam(q, "Hardware", V(0, 1.2, 10.0), KNEE, 1.8, 1.5)
    # two yoke slabs: a dark inner frame, and on it a donor plate, truck white on the right and sea green on the left
    frame_ = [(-3.6, 22.4), (2.4, 22.9), (4.6, 17.6), (5.1, 11.0), (4.2, 5.2), (-0.4, 5.0), (-2.9, 11.0), (-4.2, 17.6)]
    skin = [(-3.9, 21.6), (-1.6, 22.8), (2.6, 22.4), (4.9, 17.4), (5.3, 11.2), (4.6, 8.0), (-1.8, 8.6), (-3.2, 11.4), (-4.5, 17.6)]
    for s, ch, num in ((1, "Secondary", "15"), (-1, "Accent", "04")):
        out = V(s, 0, 0)
        side(q, "Hardware", frame_, s * 3.3, s * 4.6, 0.3)
        side(q, ch, skin, s * 4.75, s * 5.6, 0.3)
        x = s * 5.6
        up, along_ = (0, 0, 1), (0, s, 0)
        # pressed ribs, the number of the old truck and its empty holes
        for z in (20.9, 19.9):
            slot(q, (x, -0.4, z), along_, up, 4.2, 0.5, ch, 0.25)
        number(q, face((x + s * 0.02, 0.2, 16.8), along_, up, out), num, 2.9, "Hardware" if s > 0 else "Secondary", 3 + s, 0.05)
        adapter(q, (x, 0.9, 10.6), along_, up, 5.0, 2.6, 0.35, 0.3, slots=1)
        for y, z in ((-3.0, 18.4), (3.6, 18.4), (-2.6, 15.0), (4.3, 14.8)):
            hexb(q, (x, y, z), out)
        hole(q, (x, 2.7, 20.9), out, 0.34)
        chip(q, (x + s * 0.02, 2.8, 13.0), along_, up, 0.9, 20 + s)
        # the lower ear of the slab, on a pin
        cyl(q, "Ivory", (s * 4.4, 1.9, 6.6), (s * 5.7, 1.9, 6.6), 1.15, 10)
        hexb(q, (s * 5.65, 1.9, 6.6), out, 0.36)
        # behind: a doubled bracket from the slab to the knee and a hose
        bracket(q, (s * 2.9, -1.6, 9.4), (s * 2.7, 1.2, 3.6), 0.7, 0.28, "Ivory", "Primary" if s > 0 else "Accent")
        hose(q, [(s * 2.4, -2.6, 19.8), (s * 2.9, -4.4, 15.0), (s * 2.6, -3.4, 9.6), (s * 1.8, -0.4, 7.0)], 0.36, 2, 2)
    # the boom cylinder in front, machine orange, held by two yokes
    a, b = V(0, 3.5, 21.6), V(0, 5.0, 6.4)
    u = (b - a).normalized()
    m = a.lerp(b, 0.62)
    tube_(q, "Primary", a, m, 2.3)
    for t in (0.08, 0.4):
        p = a.lerp(b, t)
        spun(q, "Ivory", p - u * 0.4, p + u * 0.4, [(0, 2.55), (1, 2.55)], 14)
        hexb(q, p + V(0, 2.5, 0.2), (0, 1, 0.1), 0.45)
    cyl(q, "Hardware", m - u * 0.5, m + u * 0.6, 2.65, 10)
    spun(q, "Detail", m, b, [(0, 1.3), (1, 1.3)], 10)
    cyl(q, "Hardware", b - u * 1.4, b + u * 0.3, 1.85, 10)
    number(q, face(a.lerp(b, 0.24) + V(0, 2.42, 0.24), (-1, 0, 0), -u, (0, 1, 0.1)), "7", 1.9, "Secondary", 8, 0.04)
    for z, y in ((21.2, 2.7), (6.8, 3.6)):
        box_(q, "Hardware", -3.8, 3.8, y - 2.2, y + 1.3, z - 0.9, z + 0.9, 0.4)
        for x in (-2.9, 2.9):
            adapter(q, (x, y + 1.3, z), (-1, 0, 0), (0, 0, 1), 1.6, 2.0, 0.3, 0.24)
    # the ratchet strap round both slabs and the cylinder
    loop = [(-5.85, -3.4, 13.2), (-5.85, 4.9, 13.2), (-2.6, 6.9, 13.2), (2.6, 6.9, 13.2), (5.85, 4.9, 13.2), (5.85, -3.4, 13.2), (3.4, -3.9, 13.2), (-3.4, -3.9, 13.2)]
    strap(q, loop, (0, 0, 1), 1.05, 0.24)
    ratchet(q, (-1.0, 6.85, 13.2), (1, 0, 0), (0, 1, 0), 0.65)
    # between the slabs at the back: a truck white tank, coolers
    tube_(q, "Secondary", V(-3.4, -2.3, 16.6), V(3.4, -2.3, 16.6), 1.75)
    for x in (-1.8, 1.8):
        spun(q, "Ivory", (x - 0.35, -2.3, 16.6), (x + 0.35, -2.3, 16.6), [(0, 1.98), (1, 1.98)], 14)
    cyl(q, "Primary", (0, -3.7, 16.7), (0, -4.6, 16.75), 0.85, 10)
    box_(q, "Hardware", -3.3, 3.3, -2.0, 1.6, 9.4, 14.6, 0.5)
    q.slab("Primary", frame((0, -1.95, 11.9), (1, 0, 0), (0, 0, 1)), box(-2.9, -2.2, 2.9, 2.2, 0.7), 0.55, 0.14)
    for z in (11.0, 12.0):
        slot(q, (-0.6, -2.5, z), (1, 0, 0), (0, 0, 1), 3.0, 0.45, "Hardware", 0.2)
    for x, z in ((-2.0, 13.3), (2.0, 13.3), (-2.0, 10.4), (2.0, 10.4)):
        hexb(q, (x, -2.5, z), (0, -1, 0), 0.38)


def shin(q):
    drum(q, KNEE, 3.05, 4.3, "Primary")
    # the knee guard: two orange blocks with a slot between them
    for z0, z1, y1 in ((2.0, 4.4, 7.0), (-1.5, 1.0, 7.3)):
        box_(q, "Primary", -3.8, 3.8, 4.6, y1, z0, z1, 0.6)
        for x in (-2.8, 2.8):
            hexb(q, (x, y1, (z0 + z1) / 2), (0, 1, 0), 0.42)
        slot(q, (0, y1, (z0 + z1) / 2), (-1, 0, 0), (0, 0, 1), 3.2, 0.7, "Hardware", 0.22)
    box_(q, "Hardware", -2.8, 2.8, 3.4, 5.4, -0.6, 3.6, 0.4)
    for x in (-1.9, 1.9):
        beam(q, "Ivory", (x, 7.3, -1.0), (x, 7.1, 3.8), 0.4, 0.28)
    # the frame rail that carries it all
    beam(q, "Hardware", (0, 2.6, 0.0), (0, 1.0, -9.0), 2.6, 1.7)
    beam(q, "Hardware", (0, 1.0, -9.0), (0, -2.6, -18.8), 2.4, 1.5, 1.9, 1.3)
    # the front: a sea green door of the truck over a dark frame
    line = [(4.1, -2.6), (3.6, -7.0), (2.3, -12.4), (0.3, -17.0)]
    armor(q, "Hardware", line, [4.3, 4.6, 4.4, 4.0], 1.4)
    armor(q, "Accent", [(5.5, -2.5), (5.3, -6.8), (3.8, -12.2), (1.9, -16.6)], [4.8, 5.3, 5.0, 4.4], 1.1)
    number(q, face((0, 5.32, -6.6), (-1, 0, 0), (0, 0.04, 1), (0, 1, 0)), "92", 3.0, "Secondary", 12, 0.12)
    adapter(q, (0, 5.45, -3.6), (-1, 0, 0), (0, 0.05, 1), 7.4, 1.5, 0.4, 0.3)
    u = V(0, 0.4, 1).normalized()
    adapter(q, (0, 3.4, -13.4), (-1, 0, 0), u, 6.4, 2.6, 0.45, 0.32, slots=1)
    for x in (-4.1, 4.1):
        hexb(q, (x, 5.3, -7.0), (0, 1, 0), 0.4)
        hole(q, (x * 0.94, 4.7, -9.4), (0, 1, 0.3), 0.34)
        hexb(q, (x * 0.85, 2.5, -15.2), (0, 1, 0.45), 0.4)
    slot(q, (-1.8, 4.7, -9.6), (-1, 0, 0), (0, 0.32, 1), 3.0, 0.5, "Accent", 0.3)
    slot(q, (-1.8, 4.3, -10.8), (-1, 0, 0), (0, 0.32, 1), 3.0, 0.5, "Accent", 0.3)
    chip(q, (2.4, 4.72, -9.6), (-1, 0, 0), (0, 0.32, 1), 1.0, 31)
    chip(q, (-2.7, 5.4, -5.0), (-1, 0, 0.3), (0.3, 0, 1), 0.8, 33)
    for s in (-1, 1):
        out = V(s, 0, 0)
        # flanks of the door: white steps with a footing bracket each
        side(q, "Secondary", [(1.2, -3.4), (3.6, -3.6), (3.2, -8.0), (1.9, -11.4), (0.2, -11.0), (0.9, -6.6)], s * 4.2, s * 5.0, 0.2)
        for y, z in ((2.5, -4.6), (1.6, -9.8)):
            hexb(q, (s * 5.0, y, z), out, 0.4)
        slot(q, (s * 5.0, 2.2, -7.0), (0, s, 0), (0, 0, 1), 1.6, 0.6, "Hardware", 0.2)
    # the leaf springs: four bows of alternating steel and paint, each one shorter and further out
    mid = -9.0
    for i, ch in enumerate(("Ivory", "Primary", "Ivory", "Primary")):
        k = 1 - i * 0.2
        pts = [(-1.6 - i * 0.2, mid + 8.0 * k), (-3.2 - i * 0.7, mid + 4.4 * k), (-4.1 - i * 0.92, mid), (-3.45 - i * 0.75, mid - 4.4 * k), (-2.5 - i * 0.45, mid - 7.8 * k)]
        armor(q, ch, pts, [2.6, 2.9, 3.05, 2.9, 2.6], 0.55, -1, 0.15)
    # the eyes of the long leaf, on shackles to the rail
    for y, z, fy, fz in ((-1.4, -1.0, 1.9, -1.8), (-2.4, -17.0, -1.6, -16.6)):
        cyl(q, "Hardware", (-3.3, y, z), (3.3, y, z), 0.8, 10)
        for s in (-1, 1):
            hexb(q, (s * 3.25, y, z), (s, 0, 0), 0.55)
            beam(q, "Accent" if s > 0 else "Secondary", (s * 2.2, y, z), (s * 2.2, fy, fz), 0.35, 0.55)
    # the two spring clamps: a bar over and under, long U bolts through both
    for z in (-10.5, -7.5):
        box_(q, "Hardware", -3.9, 3.9, -7.6, -6.3, z - 0.65, z + 0.65, 0.35)
        for s in (-1, 1):
            beam(q, "Hardware", (s * 3.5, -6.8, z), (s * 3.5, 0.4, z), 0.45, 0.5)
            hexb(q, (s * 2.6, -7.6, z), (0, -1, 0), 0.55)
            hexb(q, (s * 3.95, -6.9, z), (s, 0, 0), 0.45)
    # a damper on each side of the springs, and the brake hose
    for s in (-1, 1):
        a, b = V(s * 4.2, -0.3, -2.0), V(s * 4.2, -2.6, -16.4)
        m = a.lerp(b, 0.55)
        spun(q, "Primary" if s < 0 else "Secondary", a, m, [(0, 0.6), (0.08, 0.75), (1, 0.75)], 8)
        spun(q, "Detail", m, b, [(0, 0.45), (1, 0.45)], 6)
        for t in (0.1, 0.5, 0.86):
            clamp(q, a, b, t, 0.98)
        for e in (a, b):
            beam(q, "Hardware", e, V(s * 2.0, e.y + 0.3, e.z), 0.45, 0.6)
    hose(q, [(2.4, 0.0, -2.4), (3.3, -1.8, -6.0), (3.0, -1.4, -12.0), (1.8, -2.4, -15.6)], 0.34, 2, 2)


def foot(q):
    drum(q, ANKLE, 1.9, 4.0, "Primary", 3)
    spun(q, "Hardware", (0, -2.4, -19.6), (0, -1.0, -23.0), [(0, 2.2), (0.4, 2.6), (0.7, 3.2), (1, 3.9)], 14)
    cyl(q, "Ivory", (0, -1.1, -22.2), (0, -1.0, -22.9), 4.2, 14)
    for i in range(6):
        t = TAU * i / 6 + 0.5
        hexb(q, (math.cos(t) * 3.8, -1.0 + math.sin(t) * 3.8, -22.2), (0, 0, 1), 0.36)
    # black sole, a sea green pan and a tube bumper in front and behind
    q.slab("Hardware", frame((0, 0, -24.7), (1, 0, 0), (0, 1, 0)), box(-5.8, -7.3, 5.8, 7.1, 2.2), 0.85, 0.2)
    for y in (-4.0, 3.8):
        slot(q, (0, y, -24.7), (1, 0, 0), (0, -1, 0), 8.0, 2.2, "Hardware", 0.3)
    q.slab("Accent", frame((0, 0, -24.0), (1, 0, 0), (0, 1, 0)), box(-5.3, -6.5, 5.3, 6.3, 2.4), 1.35, 0.3)
    for y, k in ((6.4, 1), (-6.6, -1)):
        tube_(q, "Primary", V(-3.4, y, -22.9), V(3.4, y, -22.9), 0.75, 10)
        for x in (-2.0, 2.0):
            spun(q, "Ivory", (x - 0.45, y, -22.9), (x + 0.45, y, -22.9), [(0, 0.98), (1, 0.98)], 8)
            beam(q, "Hardware", (x, y, -22.9), (x, y - k * 1.6, -23.0), 0.45, 0.55)
    for s in (-1, 1):
        # round bump stops on the four corners, and a bare step plate along each side
        for y in (-4.4, 4.2):
            cyl(q, "Secondary", (s * 4.55, y, -23.4), (s * 4.55, y, -21.75), 1.35, 12)
            hexb(q, (s * 4.55, y, -21.75), (0, 0, 1), 0.65)
        adapter(q, (s * 4.5, -0.1, -22.65), (0, 1, 0), (-1, 0, 0), 5.2, 2.0, 0.35, 0.28, slots=1)
        # the shackle that holds the ankle to the pan
        bracket(q, (s * 2.6, 2.8, -22.4), (s * 2.9, -1.0, -19.4), 0.6, 0.28, "Ivory", "Secondary")
        bracket(q, (s * 2.6, -5.0, -22.4), (s * 2.9, -3.2, -19.6), 0.6, 0.26, "Ivory", "Primary")
    chip(q, (2.0, 3.6, -22.64), (1, 0, 0), (0, 1, 0), 0.9, 41)
    chip(q, (-2.2, -4.6, -22.64), (1, 0.4, 0), (-0.4, 1, 0), 0.8, 43)


def build():
    b = Remake("SalvageLeg2", (12, 16, 50), PAINT, MESHES)
    return finish(b, (("thigh", thigh), ("shin", shin), ("foot", foot)))
