"""Slide Gasser: a police riot pump launcher, a fat barrel over a fat tube of gas grenades with a big ribbed white slide.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.RiotLauncher import (
    FR, MESHES, PAINTS, E, V, band, bar, bearing, bolt, bolts, bore, clampy, grenade, hinge, lathe, mesh, on, prism, rambar, rod, shield, warn,
)  # fmt: skip

GRADE = "Riot"
MUZZLE = (0, 13.9, 1.8)
PLAIN = 9500

Z, LOW = 1.8, -3.4  # the bore, and the tube of grenades under it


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

    # ---- the big rear receiver: black, under big hinged white shields
    hull(p, "Primary", [(-13.4, 2.4, -3.6, 3.3), (-11.4, 3.2, -5.2, 4.6), (-2.4, 3.2, -5.2, 4.6)])
    for y in (-11.5, -3.0):
        hull(p, "Hardware", [(y - 0.35, 3.45, -5.45, 4.85), (y + 0.35, 3.45, -5.45, 4.85)], 1.4)
    # top and bottom decks
    for s, z in ((1, 4.6), (-1, -5.2)):
        f = FR((0, -7.25, z), (0, 0, s))
        shield(p, f, 7.4, 3.6, 0.5, hinges=False, stripe=False, studs=True, pad=None)
        mesh(p, f @ Matrix.Translation((-1.5, 0, 0.45)), 3.4, 2.6, 4, 3, 0.45)
        p.slab("Primary", f @ Matrix.Translation((1.9, 0, 0.45)), box(-1.3, -1.3, 1.3, 1.3, 0.35), 0.3, 0.08)
        for u in (1.25, 1.9, 2.55):
            bar(p, "Detail", f, u - 0.17, -0.9, u + 0.17, 0.9, 0.7, 0.95)
        for t in (-1, 1):
            hinge(p, f, t * 1.8, 2.0, 1.6)
    # upper flanks: a white shield with a warning edge
    for s in (1, -1):
        f = FR((s * 3.2, -7.25, 2.0), (s, 0, 0))
        shield(p, f if s > 0 else f @ Matrix.Rotation(math.pi, 4, "Z"), 7.0, 3.2, 0.5, hinges=True, stripe=True, pad="Primary")
    # lower flanks: the loading gate, a fat grenade behind a guard
    for s in (1, -1):
        f = FR((s * 3.2, -7.25, -2.4), (s, 0, 0))
        p.slab("Hardware", f, box(-4.0, -1.85, 4.0, 1.85, 0.5), 0.35, 0.08)
        grenade(p, (s * 3.75, -10.4, -2.4), (s * 3.75, -4.2, -2.4), 1.35)
        for y in (-9.7, -6.9):
            bar(p, "Detail", FR((s * 5.0, y, -2.4), (s, 0, 0)), -0.25, -1.75, 0.25, 1.75, -0.1, 0.35)
            for h in (-1.55, 1.55):
                bar(p, "Hardware", FR((s * 3.2, y, -2.4 + h), (s, 0, 0)), -0.42, -0.36, 0.42, 0.36, 0, 2.02)
                bolt(p, (s * 5.22, y, -2.4 + h), (s, 0, 0), 0.34)
    # diagonals: tube ram bars
    for x in (2.75, -2.75):
        for z in (4.15, -4.75):
            a = V((x * 0.75, -13.0, z * 0.72))
            c = V((x * 1.12, -12.1, z * 1.1))
            d = V((x * 1.12, -3.2, z * 1.1))
            for u, w in ((a, c), (c, d), (d, V((x * 0.9, -2.4, z * 0.9)))):
                rod(p, "Hardware", u, w, 0.4)
            for y in (-11.5, -3.8):
                clampy(p, y, c.x, c.z, 0.66)
            for y in (-9.0, -6.0):
                clampy(p, y, c.x, c.z, 0.62, 1.2, "Accent")
                clampy(p, y, c.x, c.z, 0.68, 0.34, "Primary")
    # the back: a buffer plate with a warning edge and a round buffer
    back = FR((0, -13.4, -0.1), (0, -1, 0), (1, 0, 0))
    p.slab("Secondary", back, box(-2.2, -3.4, 2.2, 3.4, 0.8), 0.3, 0.08)
    warn(p, back @ Matrix.Translation((0, 2.55, 0)), 3.0, 0.8, 0.32, 3)
    warn(p, back @ Matrix.Translation((0, -2.55, 0)), 3.0, 0.8, 0.32, 3)
    lathe(p, "Primary", [(-13.82, 1.25), (-13.7, 1.6), (-13.6, 1.6)], -0.1, sides=12)
    lathe(p, "Accent", [(-14.0, 0.6), (-13.9, 0.6)], -0.1, sides=6)
    bolts(p, back, [(x, y) for x in (-1.6, 1.6) for y in (-1.4, 1.4)], 0.3)

    # ---- the middle block that holds both tubes and the bearings
    hull(p, "Hardware", [(-2.6, 3.55, -6.0, 5.1), (2.2, 3.55, -6.0, 5.1)], 1.5)
    hull(p, "Secondary", [(-1.9, 3.75, -6.2, 5.3), (1.5, 3.75, -6.2, 5.3)], 1.6)
    for s in (1, -1):
        p.slab("Primary", FR((s * 3.7, -0.2, 0), (s, 0, 0)), box(-1.6, -3.5, 1.6, 3.5, 0.7), 0.4, 0.1)
        bolts(p, FR((s * 3.7, -0.2, 0), (s, 0, 0)), [(u, v) for u in (-1.0, 1.0) for v in (-3.0, 3.0)], 0.4)
    for z, s in ((5.3, 1), (-6.2, -1)):
        f = FR((0, -0.2, z), (0, 0, s))
        p.slab("Primary", f, box(-1.3, -1.55, 1.3, 1.55, 0.4), 0.25, 0.06)
        bolts(p, f, [(u, v) for u in (-0.85, 0.85) for v in (-0.95, 0.95)], 0.25)
    bearing(p, 4.0, r=2.6)

    # ---- the barrel: black, white clamp bands, a mesh guard on top and small shields on its sides
    lathe(p, "Hardware", [(2.0, 2.75), (8.0, 2.75)], Z, sides=14)
    for y in (3.0, 6.0, 9.2):
        band(p, "Secondary", y - 0.45, y + 0.45, 3.15, 2.6, 0.14, Z, 14)
    band(p, "Accent", 9.7, 10.1, 3.05, 2.6, 0.1, Z, 14)
    mesh(p, FR((0, 6.1, Z + 2.7), (0, 0, 1)), 6.6, 2.8, 6, 3, 0.75)
    for s in (1, -1):
        f = FR((s * 2.95, 6.1, Z + 0.1), (s, 0, 0))
        p.slab("Secondary", f, box(-3.3, -1.0, 3.3, 1.0, 0.35), 0.45, 0.12)
        for u in (-1.5, 0, 1.5):
            bar(p, "Primary", f, u - 0.45, -0.4, u + 0.45, 0.4, 0.4, 0.62)
        bolts(p, f, [(-2.75, 0), (2.75, 0)], 0.45)
    # the mouth: a thick black and white ring with warning blocks
    band(p, "Primary", 10.0, 11.0, 3.45, 2.6, 0.2, Z, 8, turn)
    band(p, "Secondary", 10.9, 13.3, 3.75, 2.6, 0.35, Z, 8, turn)
    band(p, "Primary", 13.2, 13.75, 3.55, 2.5, 0.16, Z, 8, turn)
    bore(p, 7.9, 14.0, 2.2, Z)
    for i in range(8):
        a = E(45 * i)
        if i % 2:
            bolt(p, a * 2.98 + V((0, 13.75, Z)), (0, 1, 0), 0.34)
        f = on(45 * i, 3.75 * math.cos(turn), 12.1, Z)
        if i % 2 == 0:
            warn(p, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.2, 2.0, 0.02, 2)
        else:
            p.slab("Primary", f, box(-0.7, -0.65, 0.7, 0.65, 0.2), 0.25, 0.06)
            bolts(p, f, [(0, 0)], 0.25, 0.34)

    # ---- the tube of grenades: black, an open window with the next grenade, a yellow end cap
    lathe(p, "Hardware", [(2.0, 2.05), (7.6, 2.05)], LOW, sides=12)
    band(p, "Primary", 7.4, 8.3, 2.75, 1.6, 0.2, LOW, 8, turn)
    grenade(p, (0, 8.0, LOW), (0, 12.3, LOW), 1.85)
    for deg in (0, 180, 225, 270, 315):
        e = E(deg) * 2.3 + V((0, 0, LOW))
        rod(p, "Detail", e + V((0, 8.0, 0)), e + V((0, 12.0, 0)), 0.26)
        clampy(p, 10.1, e.x, e.z, 0.42, 0.55, "Hardware", 6)
    band(p, "Primary", 11.7, 12.6, 2.75, 1.0, 0.2, LOW, 8, turn)
    band(p, "Accent", 12.5, 13.3, 2.45, 0.9, 0.25, LOW, 8, turn)
    lathe(p, "Hardware", [(12.4, 1.1), (13.55, 1.1), (13.75, 0.8)], LOW, sides=8)
    for i in range(4):
        a = E(90 * i + 45)
        bolt(p, a * 1.75 + V((0, 13.3, LOW)), (0, 1, 0), 0.3)

    # ---- the big ribbed slide, with its two action bars into the receiver
    lathe(p, "Primary", [(2.4, 2.45), (7.2, 2.45)], LOW, sides=8, turn=turn)
    for i in range(4):
        y = 2.5 + i * 1.22
        band(p, "Secondary", y, y + 0.82, 2.95, 2.3, 0.22, LOW, 8, turn)
    for y0, y1 in ((2.15, 2.55), (6.95, 7.4)):
        band(p, "Accent", y0, y1, 2.8, 2.3, 0.1, LOW, 8, turn)
    for s in (1, -1):
        f = FR((s * 2.72, 4.75, LOW), (s, 0, 0))
        p.slab("Hardware", f, box(-2.5, -0.55, 2.5, 0.55, 0.2), 0.45, 0.1)
        bolts(p, f, [(-1.6, 0), (1.6, 0)], 0.45)
        rod(p, "Detail", (s * 2.55, -2.6, LOW - 1.4), (s * 2.55, 2.6, LOW - 1.4), 0.32, 8)
        clampy(p, 2.35, s * 2.55, LOW - 1.4, 0.55)
    return b
