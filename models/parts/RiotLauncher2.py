"""Slide Gasser: a police riot pump launcher, a fat barrel over a fat tube of gas grenades with a big ribbed white slide.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.RiotLauncher import (
    FR, MESHES, PAINTS, E, V, band, bar, bearing, bolt, bolts, bore, clampy, grenade, hinge, lathe, mesh, on, ring, rod, shield, warn,
)  # fmt: skip

GRADE = "Riot"
MUZZLE = (0, 13.9, 1.8)
PLAIN = 9500

Z, LOW = 1.8, -4.3  # the bore, and the tube of grenades under it
R = 3.6  # the barrel


def hull(p, ch, sections, cut=1.3):
    """The receiver: eight sided sections (y, half width, low, high) joined along y."""
    rings = []
    for y, w, lo, hi in sections:
        c = min(cut, w * 0.5)
        o = [(-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c)]
        rings.append([(x, y, z) for x, z in o])
    p.loft(ch, FLAT, rings)


def build():
    b = Remake("RiotLauncher2", (14, 28, 14), PAINTS, MESHES)
    p = b.node("keep", soft=0)
    p.bevel = 0
    turn = math.pi / 8

    # ---- the short rear receiver: black, lower than the barrel, under hinged white shields
    hull(p, "Primary", [(-13.6, 2.5, -3.2, 2.3), (-11.5, 3.3, -4.4, 4.0), (-6.0, 3.3, -4.4, 4.0)])
    for y in (-11.4, -6.25):
        hull(p, "Hardware", [(y - 0.3, 3.5, -4.6, 4.2), (y + 0.3, 3.5, -4.6, 4.2)], 1.4)
    # top and bottom decks
    for s, z in ((1, 4.0), (-1, -4.4)):
        f = FR((0, -8.8, z), (0, 0, s))
        shield(p, f, 4.4, 3.6, 0.5, hinges=False, stripe=False, studs=True, pad=None)
        mesh(p, f @ Matrix.Translation((-0.8, 0, 0.45)), 2.0, 2.4, 3, 3, 0.45)
        p.slab("Primary", f @ Matrix.Translation((1.15, 0, 0.45)), box(-0.75, -1.2, 0.75, 1.2, 0.3), 0.3, 0.08)
        for u in (0.8, 1.5):
            bar(p, "Detail", f, u - 0.17, -0.85, u + 0.17, 0.85, 0.7, 0.95)
        for t in (-1, 1):
            hinge(p, f, t * 1.1, 2.0, 1.3)
    # upper flanks: a white shield with a warning edge
    for s in (1, -1):
        f = FR((s * 3.3, -8.85, 1.6), (s, 0, 0))
        shield(p, f if s > 0 else f @ Matrix.Rotation(math.pi, 4, "Z"), 4.6, 2.9, 0.5, hinges=True, stripe=True, pad="Primary")
    # lower flanks: the loading gate, a fat grenade behind a guard
    for s in (1, -1):
        f = FR((s * 3.3, -8.85, -2.3), (s, 0, 0))
        p.slab("Hardware", f, box(-2.75, -1.65, 2.75, 1.65, 0.45), 0.35, 0.08)
        grenade(p, (s * 3.8, -11.4, -2.3), (s * 3.8, -6.3, -2.3), 1.2)
        for y in (-10.8, -8.3):
            bar(p, "Detail", FR((s * 4.9, y, -2.3), (s, 0, 0)), -0.25, -1.6, 0.25, 1.6, -0.1, 0.35)
            for h in (-1.4, 1.4):
                bar(p, "Hardware", FR((s * 3.3, y, -2.3 + h), (s, 0, 0)), -0.42, -0.34, 0.42, 0.34, 0, 1.82)
                bolt(p, (s * 5.12, y, -2.3 + h), (s, 0, 0), 0.32)
    # diagonals: tube ram bars
    for x in (3.0, -3.0):
        for z in (3.7, -4.1):
            a = V((x * 0.7, -13.1, z * 0.6))
            c = V((x, -11.9, z))
            d = V((x, -6.8, z))
            for u, w in ((a, c), (c, d), (d, V((x * 0.8, -6.2, z * 0.85)))):
                rod(p, "Hardware", u, w, 0.4)
            for y in (-11.4, -7.4):
                clampy(p, y, c.x, c.z, 0.66)
            clampy(p, -9.4, c.x, c.z, 0.62, 1.2, "Accent")
            clampy(p, -9.4, c.x, c.z, 0.68, 0.34, "Primary")
    # the back: a buffer plate with a warning edge and a round buffer
    back = FR((0, -13.6, -0.45), (0, -1, 0), (1, 0, 0))
    p.slab("Secondary", back, box(-2.0, -2.55, 2.0, 2.55, 0.7), 0.2, 0.06)
    warn(p, back @ Matrix.Translation((0, 1.85, 0)), 2.6, 0.7, 0.22, 3)
    warn(p, back @ Matrix.Translation((0, -1.85, 0)), 2.6, 0.7, 0.22, 3)
    lathe(p, "Primary", [(-13.88, 1.0), (-13.8, 1.25), (-13.65, 1.25)], -0.45, sides=12)
    lathe(p, "Accent", [(-14.0, 0.55), (-13.85, 0.55)], -0.45, sides=6)
    bolts(p, back, [(x, y) for x in (-1.5, 1.5) for y in (-0.8, 0.8)], 0.2)

    # louvres on the slanted rear flanks
    for s in (1, -1):
        f = FR((s * 2.9, -12.55, -0.45), (s * 2.1, -0.8, 0), (0, 0, 1))
        for u in (-1.5, 0.0, 1.5):
            bar(p, "Detail", f, u - 0.3, -0.75, u + 0.3, 0.75, -0.15, 0.25)

    # ---- the one long barrel, from the receiver to the mouth: black, thin white clamp bands
    lathe(p, "Hardware", [(-6.2, R), (8.0, R)], Z, sides=14)
    ring(p, "Hardware", [(7.95, R), (10.8, R)], 3.2, Z, sides=14)
    band(p, "Secondary", -6.0, -5.1, R + 0.45, R - 0.2, 0.18, Z, 14)
    for y in (-3.5, 3.2, 6.4, 9.3):
        band(p, "Secondary", y - 0.35, y + 0.35, R + 0.3, R - 0.2, 0.12, Z, 14)
    band(p, "Accent", 9.85, 10.2, R + 0.2, R - 0.2, 0.08, Z, 14)
    for i in range(7):
        a = E(360 / 7 * i + 90)
        bolt(p, a * (R + 0.15) + V((0, -5.1, Z)), (0, 1, 0), 0.26)

    # ---- the narrow saddle that carries the bearings
    band(p, "Secondary", -1.3, 1.3, R + 0.4, R - 0.2, 0.2, Z, 14)
    for y in (-1.5, 1.5):
        band(p, "Primary", y - 0.3, y + 0.3, R + 0.55, R - 0.2, 0.14, Z, 14)
    for s in (1, -1):
        f = FR((s * 3.45, 0, 0.0), (s, 0, 0))
        p.slab("Primary", f, box(-1.7, -2.6, 1.7, 2.6, 0.7), 0.6, 0.12)
        bolts(p, f, [(u, v) for u in (-1.15, 1.15) for v in (-2.05, 2.05)], 0.6)
    top = FR((0, 0, Z + R + 0.35), (0, 0, 1))
    p.slab("Primary", top, box(-1.0, -1.2, 1.0, 1.2, 0.35), 0.3, 0.08)
    bolts(p, top, [(u, v) for u in (-0.55, 0.55) for v in (-0.65, 0.65)], 0.3, 0.24)
    bearing(p, 3.6, r=2.6)

    # ---- a mesh guard on top of the barrel and small shields on its sides
    mesh(p, FR((0, 5.3, Z + R - 0.05), (0, 0, 1)), 5.6, 2.8, 5, 3, 0.75)
    for s in (1, -1):
        f = FR((s * (R + 0.15), 5.3, Z + 0.1), (s, 0, 0))
        p.slab("Secondary", f, box(-3.0, -1.0, 3.0, 1.0, 0.35), 0.45, 0.12)
        for u in (-1.35, 0, 1.35):
            bar(p, "Primary", f, u - 0.4, -0.4, u + 0.4, 0.4, 0.4, 0.62)
        bolts(p, f, [(-2.5, 0), (2.5, 0)], 0.45)
        for u in (-2.2, 2.2):
            bar(p, "Hardware", f, u - 0.35, -0.7, u + 0.35, 0.7, -0.6, 0.05)

    # ---- the mouth: a thick black and white ring with warning blocks
    band(p, "Primary", 10.6, 11.4, 4.05, 3.2, 0.18, Z, 8, turn)
    band(p, "Secondary", 11.3, 13.3, 4.3, 3.2, 0.35, Z, 8, turn)
    band(p, "Primary", 13.2, 13.75, 4.1, 3.2, 0.16, Z, 8, turn)
    bore(p, 7.9, 14.0, 2.85, Z)
    for i in range(8):
        a = E(45 * i)
        if i % 2:
            bolt(p, a * 3.6 + V((0, 13.75, Z)), (0, 1, 0), 0.34)
        f = on(45 * i, 4.3 * math.cos(turn), 12.3, Z)
        if i % 2 == 0:
            warn(p, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.4, 1.7, 0.02, 2)
        else:
            p.slab("Primary", f, box(-0.7, -0.65, 0.7, 0.65, 0.2), 0.25, 0.06)
            bolts(p, f, [(0, 0)], 0.25, 0.34)

    # ---- two action bars from the receiver to the pump, held by a cross brace and the hanger under the saddle
    for s in (1, -1):
        rod(p, "Detail", (s * 1.85, -6.2, LOW + 0.7), (s * 1.85, 1.6, LOW + 0.7), 0.32, 8)
        for y in (-5.8, -3.3):
            clampy(p, y, s * 1.85, LOW + 0.7, 0.55)
    bar(p, "Hardware", FR((0, -3.3, LOW + 0.7), (0, 0, 1)), -1.7, -0.3, 1.7, 0.3, -0.25, 0.25)
    p.slab("Hardware", FR((0, -3.3, LOW + 0.7), (0, 0, 1)), box(-0.45, -0.35, 0.45, 0.35, 0.1), 2.1, 0.08)  # up to the barrel
    hull(p, "Primary", [(-1.3, 2.45, -5.0, -1.5), (0.95, 2.45, -5.0, -1.5)], 0.8)
    for s in (1, -1):
        f = FR((s * 2.45, -0.18, -3.4), (s, 0, 0))
        p.slab("Secondary", f, box(-0.85, -1.0, 0.85, 1.0, 0.3), 0.3, 0.08)
        bolts(p, f, [(0, -0.5), (0, 0.5)], 0.3, 0.3)

    # ---- the short tube of grenades: the ribbed slide, an open window with the next grenade, a yellow end cap
    lathe(p, "Primary", [(0.8, 2.15), (5.4, 2.15)], LOW, sides=8, turn=turn)
    for i in range(3):
        y = 1.55 + i * 1.22
        band(p, "Secondary", y, y + 0.82, 2.6, 2.0, 0.2, LOW, 8, turn)
    for y0, y1 in ((1.0, 1.55), (5.1, 5.6)):
        band(p, "Accent", y0, y1, 2.5, 2.0, 0.1, LOW, 8, turn)
    for s in (1, -1):
        f = FR((s * 2.15, 3.3, LOW), (s, 0, 0))
        p.slab("Hardware", f, box(-2.1, -0.5, 2.1, 0.5, 0.15), 0.55, 0.08)
        bolts(p, f, [(-1.4, 0), (1.4, 0)], 0.55)
    band(p, "Primary", 5.5, 6.3, 2.5, 1.3, 0.18, LOW, 8, turn)
    grenade(p, (0, 6.0, LOW), (0, 9.3, LOW), 1.55)
    for deg in (0, 180, 225, 270, 315):
        e = E(deg) * 2.0 + V((0, 0, LOW))
        rod(p, "Detail", e + V((0, 6.2, 0)), e + V((0, 8.9, 0)), 0.26)
        clampy(p, 7.5, e.x, e.z, 0.42, 0.55, "Hardware", 6)
    band(p, "Primary", 8.7, 9.5, 2.5, 0.9, 0.18, LOW, 8, turn)
    band(p, "Accent", 9.4, 10.1, 2.2, 0.8, 0.2, LOW, 8, turn)
    lathe(p, "Hardware", [(9.3, 1.0), (10.25, 1.0), (10.4, 0.75)], LOW, sides=8)
    for i in range(4):
        a = E(90 * i + 45)
        bolt(p, a * 1.55 + V((0, 10.1, LOW)), (0, 1, 0), 0.28)
    return b
