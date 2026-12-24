"""See-Through: a police riot bazooka with a long open tube, three fat gas grenades waiting in it one behind the other.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.RiotLauncher import (
    FR, MESHES, PAINTS, E, V, band, bar, bearing, bolt, bolts, bore, clampy, hinge, lathe, mesh, on, prism, ring, rod, shield, warn,
)  # fmt: skip

GRADE = "Riot"
MUZZLE = (0, 13.9, 0)
PLAIN = 9500
TURN = math.pi / 8


def build():
    b = Remake("RiotLauncher3", (14, 28, 14), PAINTS, MESHES)
    p = b.node("keep", soft=0)
    p.bevel = 0

    # ---- three fat grenades in a row: a yellow case, a black band and a long white nose
    for y in (-10.9, -4.9, 1.1):
        spun(p, "Accent", (0, y, 0), (0, y + 2.6, 0), [(0, 2.25), (0.14, 2.25), (0.18, 1.85), (0.3, 1.85), (0.34, 2.15), (1, 2.15)], 14)
        spun(p, "Primary", (0, y + 2.5, 0), (0, y + 3.0, 0), [(0, 2.3), (1, 2.3)], 14)
        spun(p, "Secondary", (0, y + 2.9, 0), (0, y + 5.2, 0), [(0, 2.1), (0.4, 1.9), (0.75, 1.35), (1, 0.6)], 14)
    lathe(p, "Primary", [(-11.2, 0.8), (6.8, 0.8)], 0, sides=8)

    # ---- four long white rails, held wide of the grenades: you look straight through the windows between them
    for deg in (45, 135, 225, 315):
        f = on(deg, 4.15, -2.25, 0)
        p.slab("Secondary", f, box(-8.3, -0.6, 9.2, 0.6, 0.2), 0.75, 0.14)
        for u in (-5.8, -0.2, 5.6):
            p.slab("Primary", f @ Matrix.Translation((u, 0, 0.7)), box(-1.35, -0.38, 1.35, 0.38, 0.12), 0.25, 0.06)
            bolts(p, f, [(u - 0.9, 0), (u + 0.9, 0)], 0.95, 0.26)
        e = E(deg) * 4.55
        for y in (-8.8, -2.6, 3.0):
            clampy(p, y, e.x, e.z, 0.85, 0.9, "Accent")

    # ---- the rings that tie the rails together, at the gaps between the grenades
    for y in (-5.3, 0.6):
        band(p, "Primary", y - 0.45, y + 0.45, 4.95, 3.7, 0.2, 0, 8, TURN)
        band(p, "Accent", y - 0.18, y + 0.18, 5.1, 4.7, 0.08, 0, 8, TURN)
        for deg in (0, 90, 180, 270):
            e = E(deg)
            rod(p, "Hardware", e * 2.0 + V((0, y, 0)), e * 4.0 + V((0, y, 0)), 0.38)
        for i in range(8):
            a = E(45 * i)
            bolt(p, a * 4.25 + V((0, y + 0.45, 0)), (0, 1, 0), 0.3)
            bolt(p, a * 4.25 + V((0, y - 0.45, 0)), (0, -1, 0), 0.3)
    for s in (1, -1):
        p.slab("Hardware", FR((s * 4.0, 0.1, 0), (s, 0, 0)), box(-1.6, -1.6, 1.6, 1.6, 0.6), 0.9, 0.16)
        for h in (-1.15, 1.15):
            bolt(p, (s * 4.9, -0.95, h), (s, 0, 0), 0.3)
    bearing(p, 4.6, y=0.0, r=2.3)

    # ---- the back: a black breech drum under four hinged white shields, a flared vent with a warning ring
    band(p, "Primary", -10.7, -9.8, 5.0, 2.0, 0.25, 0, 8, TURN)  # in front of the four shields, so it cuts none
    band(p, "Hardware", -13.0, -10.6, 3.7, 1.8, 0.2, 0, 8, TURN)
    ring(p, "Primary", [(-14.0, 3.6), (-13.6, 3.85), (-12.9, 3.2)], 2.0, 0, sides=8, turn=TURN)
    band(p, "Accent", -13.8, -13.3, 4.15, 3.4, 0.12, 0, 8, TURN)
    lathe(p, "Hardware", [(-13.2, 2.05), (-12.6, 2.05)], 0, sides=8)
    lathe(p, "Detail", [(-13.6, 0.7), (-13.1, 1.1)], 0, sides=8)
    for i in range(4):
        a = E(90 * i + 45)
        bolt(p, a * 2.85 + V((0, -14.0, 0)), (0, -1, 0), 0.34)
    for deg in (0, 90, 180, 270):
        f = on(deg, 3.45, -11.85, 0)
        p.slab("Secondary", f, box(-1.2, -1.25, 1.2, 1.25, 0.4), 0.75, 0.14)
        warn(p, f, 1.7, 0.8, 0.76, 2)
        hinge(p, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 0, 1.6, 1.7, 0.32, 0.4)
        bolts(p, f, [(u, v) for u in (-0.78, 0.78) for v in (-0.82, 0.82)], 0.75, 0.24)

    for i in range(8):
        a = E(45 * i)
        bolt(p, a * 4.25 + V((0, -10.7, 0)), (0, -1, 0), 0.34)
        bolt(p, a * 4.35 + V((0, 6.2, 0)), (0, -1, 0), 0.34)
        bolt(p, a * 4.15 + V((0, 11.2, 0)), (0, -1, 0), 0.3)

    # ---- the front: a white barrel with mesh guards and shields, a thick warning mouth and the deep bore
    band(p, "Primary", 6.2, 7.1, 5.0, 3.45, 0.25, 0, 8, TURN)
    band(p, "Secondary", 7.0, 10.6, 4.1, 3.45, 0.2, 0, 8, TURN)
    for deg in (0, 180):
        shield(p, FR(E(deg) * 3.95 + V((0, 8.8, 0)), E(deg), (0, 0, 1)), 3.0, 2.9, 0.45, rim=False, hinges=False, stripe=False, pad="Primary", studs=True)
    for deg in (90, 270):
        mesh(p, on(deg, 3.7, 8.8, 0), 3.0, 2.6, 3, 3, 0.45)
    for deg in (45, 135, 225, 315):
        f = on(deg, 3.82, 8.8, 0)
        bar(p, "Hardware", f, -1.6, -0.6, 1.6, 0.6, 0, 0.35)
        for u in (-0.85, 0, 0.85):
            bar(p, "Detail", f, u - 0.2, -0.45, u + 0.2, 0.45, 0.3, 0.55)
    band(p, "Primary", 10.5, 11.3, 4.6, 3.45, 0.2, 0, 8, TURN)
    band(p, "Secondary", 11.2, 13.35, 4.9, 3.45, 0.4, 0, 8, TURN)
    band(p, "Primary", 13.25, 13.75, 4.65, 3.45, 0.16, 0, 8, TURN)
    bore(p, 7.2, 14.0, 3.05, 0)
    for i in range(8):
        a = E(45 * i)
        bolt(p, a * 4.05 + V((0, 13.75, 0)), (0, 1, 0), 0.32)
        f = on(45 * i, 4.9 * math.cos(TURN), 12.25, 0)
        if i % 2:
            warn(p, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.8, 1.5, 0.02, 3)
        else:
            p.slab("Primary", f, box(-0.65, -0.7, 0.65, 0.7, 0.2), 0.25, 0.06)
            bolts(p, f, [(0, 0)], 0.25, 0.34)

    # ---- the sight: a squat caged optic over the rear grenade
    for y in (-10.6, -8.0):
        p.slab("Hardware", FR((0, y, 4.0), (0, 0, 1)), box(-0.9, -0.45, 0.9, 0.45, 0.15), 1.2, 0.1)
    p.slab("Secondary", FR((0, -9.3, 5.05), (0, 0, 1)), box(-2.3, -1.2, 2.3, 1.2, 0.45), 1.35, 0.25)
    bar(p, "Primary", FR((0, -7.0, 5.75), (0, 1, 0), (1, 0, 0)), -0.85, -0.5, 0.85, 0.5, -0.15, 0.25)
    bar(p, "Detail", FR((0, -6.75, 5.75), (0, 1, 0), (1, 0, 0)), -0.55, -0.28, 0.55, 0.28, -0.1, 0.12)
    for s in (1, -1):
        warn(p, FR((s * 1.2, -9.3, 5.75), (s, 0, 0)), 1.9, 0.6, 0.02, 2)
    top = FR((0, -9.3, 6.4), (0, 0, 1))
    p.slab("Primary", top, box(-1.7, -0.85, 1.7, 0.85, 0.3), 0.28, 0.06)
    bolts(p, top, [(-1.2, 0), (0, 0), (1.2, 0)], 0.28, 0.26)
    return b
