"""Verdict Blade: a great sword as a railgun, with a split blade for rails, a cross guard at the hub and capacitor cells down the grip.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.GodRailgun import bearings, block, hexbolt, rod, roof, stud, yz

GRADE = "God"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#edf0f5",
    "Secondary": "#1c3fa8",
    "Accent": "#cf9116",
    "Gold": "#f4ba30",
    "Hardware": "#191a24",
    "Detail": "#a9b0c0",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8fd4ff"
PLAIN = 9000


def slim(z):
    """The blade's outer half is pressed flatter, so that the cross guard stands far out of it."""
    return z if z < 1.6 else 1.6 + (z - 1.6) * 0.72


def blade(p, q, small, s):
    """One half of the split blade: a black inner edge with light, a white body in three pieces and a golden cutting edge."""

    def zz(*pts):
        return [(y, s * slim(z)) for y, z in pts]

    yz(q, "Hardware", -0.45, 0.45, zz((0.4, 0.85), (22.4, 0.85), (23.6, 0.95), (21.6, 1.55), (0.4, 1.75)), 0.0)
    for x in (-1, 1):
        yz(q, "Glow", x * 0.4, x * 0.58, zz((2.4, 1.05), (21.6, 1.05), (21.6, 1.3), (2.4, 1.3)), 0.0)
    y = 2.9
    while y < 21.6:
        block(p, "Detail", -0.4, 0.4, y, y + 0.6, s * 0.68, s * 0.95, 0.08)
        y += 1.4
    # The body, thick at the root and thinner to the point, with a seam of black between its pieces.
    for pts, w in (
        (((0.6, 1.5), (8.6, 1.5), (7.8, 2.45), (8.6, 3.3), (4.0, 3.2), (0.6, 3.75)), 0.95),
        (((9.1, 1.5), (16.4, 1.45), (15.6, 2.4), (16.4, 3.2), (12.6, 3.5), (8.8, 3.2)), 0.78),
        (((16.9, 1.45), (21.6, 1.2), (24.0, 0.9), (21.6, 2.3), (18.6, 3.0), (16.6, 3.05)), 0.6),
    ):
        yz(q, "Primary", -w, w, zz(*pts), 0.2)
    yz(q, "Hardware", -0.34, 0.34, zz((2.0, 1.6), (20.0, 1.6), (20.0, 2.7), (2.0, 3.0)), 0.0)
    # The golden edge, in the same three pieces.
    for a, b, c in (((0.6, 3.75), (4.0, 3.2), (8.6, 3.3)), ((8.8, 3.2), (12.6, 3.5), (16.4, 3.2)), ((16.6, 3.05), (18.6, 3.0), (21.6, 2.3))):
        yz(q, "Gold", -0.3, 0.3, zz((a[0], a[1] - 0.2), (b[0], b[1] - 0.2), (c[0], c[1] - 0.2), (c[0] + 0.5, c[1] + 0.35), (b[0], b[1] + 0.5), (a[0] + 0.1, a[1] + 0.45)), 0.0)
    yz(q, "Gold", -0.24, 0.24, zz((21.6, 2.1), (24.0, 0.9), (22.4, 2.3)), 0.0)
    # The royal blue fuller with pale runes, on both faces.
    for y0, y1, w, z0, z1 in ((1.6, 7.0, 0.95, 1.8, 2.75), (9.8, 14.8, 0.78, 1.8, 2.75), (17.4, 20.8, 0.6, 1.65, 2.35)):
        mid = (z0 + z1) / 2
        for x in (-1, 1):
            yz(q, "Secondary", x * (w - 0.05), x * (w + 0.2), zz((y0, mid), (y0 + 0.8, z0), (y1 - 0.8, z0), (y1, mid), (y1 - 0.8, z1), (y0 + 0.8, z1)), 0.0)
            yz(q, "Glow", x * (w + 0.15), x * (w + 0.36), zz((y0 + 1.1, mid), (y0 + 1.5, mid - 0.16), (y1 - 1.5, mid - 0.16), (y1 - 1.1, mid), (y1 - 1.5, mid + 0.16), (y0 + 1.5, mid + 0.16)), 0.0)
            for y in (y0 + 0.75, (y0 + y1) / 2, y1 - 0.75):
                stud(small, x * (w + 0.2), y, s * slim(z0 + 0.17), x, 0.13)
                stud(small, x * (w + 0.2), y, s * slim(z1 - 0.17), x, 0.13)
    # Shards of the edge that float over the seams, on light.
    for y, z in ((3.2, 4.1), (10.9, 4.15), (17.9, 3.7)):
        yz(q, "Primary", -0.34, 0.34, zz((y - 1.7, z), (y + 2.6, z - 0.35), (y + 0.6, z + 0.55), (y - 0.9, z + 0.7)), 0.1)
        yz(q, "Gold", -0.2, 0.2, zz((y - 2.5, z + 0.55), (y - 1.3, z + 0.1), (y - 0.8, z + 0.6), (y - 1.6, z + 0.85)), 0.0)
        for dy in (-0.5, 1.0):
            spun(q, "Glow", (0, y + dy, s * slim(z - 1.1)), (0, y + dy, s * slim(z + 0.1)), [(0, 0.3), (0.55, 0.12), (1, 0.3)], 6)


def clamp(q, small, y, wide, top):
    """A golden collar around both halves: black wraps on the flanks and a black cap over each edge."""
    for x in (-1, 1):
        yz(q, "Hardware", x * wide, x * (wide + 0.45), [(y - 0.45, -top), (y + 0.45, -top), (y + 0.75, 0), (y + 0.45, top), (y - 0.45, top), (y - 0.75, 0)], 0.1)
        block(q, "Gold", x * (wide + 0.35), x * (wide + 0.65), y - 0.36, y + 0.36, -0.75, 0.75, 0.08)
        spun(q, "Glow", (x * (wide + 0.55), y, 0), (x * (wide + 0.82), y, 0), [(0, 0.36), (1, 0.2)], 6)
        for z in (-top + 0.6, -1.4, 1.4, top - 0.6):
            stud(small, x * (wide + 0.45), y, z, x, 0.16)
    for s in (1, -1):
        block(q, "Hardware", -wide - 0.5, wide + 0.5, y - 0.56, y + 0.56, s * (top - 0.2), s * (top + 0.22), 0.14)
        block(q, "Primary", -wide + 0.15, wide - 0.15, y - 0.4, y + 0.4, s * (top + 0.14), s * (top + 0.62), 0.1)


def guard(p, q, small):
    """The cross guard at the hub: a black block with the bearings, and two great golden arms that sweep forward."""
    block(q, "Hardware", -2.5, 2.5, -2.6, 1.2, -2.6, 2.6, 0.6)
    for s in (1, -1):

        def zz(*pts):
            return [(y, s * z) for y, z in pts]

        for x in (-1, 1):
            yz(q, "Primary", x * 2.4, x * 2.95, zz((-3.0, 0.4), (-2.5, 2.7), (-0.4, 3.1), (1.9, 1.9), (1.3, 0.4)), 0.14)
            for y, z in ((-2.2, 2.3), (-0.3, 2.65), (1.2, 1.7)):
                stud(small, x * 2.95, y, s * z, x, 0.18)
        # The arm, thick at its root, with a hook forward and one back: the widest thing on the sword.
        yz(q, "Gold", -1.2, 1.2, zz((-4.2, 2.4), (1.8, 2.4), (2.1, 3.3), (3.8, 3.8), (5.8, 4.95), (1.6, 4.5), (-0.8, 4.15), (-3.2, 4.45), (-6.4, 5.0), (-4.9, 3.6)), 0.24)
        # On the back of the arm: a blue spine, two black bands and a pale stone.
        for edge in (((-5.6, 4.62), (-3.2, 4.45), (-1.0, 4.17)), ((-0.6, 4.17), (1.6, 4.5), (5.0, 4.7))):
            yz(q, "Secondary", -0.6, 0.6, zz(*[(y, z - 0.12) for y, z in edge], *[(y, z + 0.2) for y, z in edge[::-1]]), 0.0)
        for edge in (((-2.8, 4.41), (-1.75, 4.26)), ((0.15, 4.29), (1.2, 4.46)), ((2.1, 4.54), (4.2, 4.65))):
            yz(q, "Gold", -0.18, 0.18, zz(*[(y, z) for y, z in edge], *[(y, z + 0.34) for y, z in edge[::-1]]), 0.0)
            for y, z in edge:
                for x in (-0.42, 0.42):
                    roof(small, x, y, s * (z + 0.2), s, 0.13)
        for y, z in ((-3.2, 4.45), (1.6, 4.5)):
            block(q, "Hardware", -1.34, 1.34, y - 0.32, y + 0.32, s * (z - 0.3), s * (z + 0.36), 0.1)
        block(q, "Hardware", -0.9, 0.9, -1.55, -0.05, s * 3.9, s * 4.6, 0.25)
        spun(q, "Glow", (0, -0.8, s * 4.55), (0, -0.8, s * 4.95), [(0, 0.55), (1, 0.3)], 6)
        for x in (-1, 1):
            yz(q, "Primary", x * 1.12, x * 1.42, zz((-3.6, 3.0), (1.0, 2.95), (1.6, 3.6), (3.6, 4.2), (1.0, 4.0), (-0.8, 3.75), (-3.0, 4.0), (-4.6, 4.15)), 0.0)
            yz(q, "Glow", x * 1.36, x * 1.62, zz((-2.2, 3.5), (-1.1, 3.05), (0.0, 3.5), (-1.1, 3.95)), 0.0)
            for y, z in ((-3.2, 3.5), (0.7, 3.45), (2.1, 3.85), (-4.1, 3.9)):
                stud(small, x * 1.42, y, s * z, x, 0.17)
            rod(p, "Detail", (x * 1.75, -2.85, s * 2.3), (x * 1.75, 1.0, s * 2.3), 0.3)
            for y in (-1.9, 0.5):
                rod(p, "Hardware", (x * 1.75, y - 0.2, s * 2.3), (x * 1.75, y + 0.2, s * 2.3), 0.46)


def grip(p, q, small):
    """The grip: a dark spine with white wraps, and four pairs of capacitor cells that stand above and below it."""
    spun(q, "Hardware", yv(-19.0), yv(-2.4), [(0, 1.25), (1, 1.25)], 10)
    for y in (-14.65, -11.55, -8.45):
        spun(q, "Primary", yv(y - 0.55), yv(y + 0.55), [(0, 1.3), (0.5, 1.8), (1, 1.3)], 8)
        spun(small, "Gold", yv(y - 0.1), yv(y + 0.1), [(0, 1.84), (1, 1.84)], 8)
    # The collar of the grip under the guard.
    spun(q, "Primary", yv(-5.2), yv(-2.5), [(0, 1.4), (0.2, 1.95), (0.8, 1.95), (1, 1.6)], 10)
    spun(q, "Gold", yv(-4.55), yv(-3.85), [(0, 1.9), (0.3, 2.2), (0.7, 2.2), (1, 1.9)], 10)
    for y in (-16.2, -13.1, -10.0, -6.9):
        for s in (1, -1):

            def can(node, ch, z0, z1, r, sides=10):
                spun(node, ch, (0, y, s * z0), (0, y, s * z1), [(0, r), (1, r)], sides)

            can(q, "Hardware", 0.9, 1.55, 1.42)
            can(q, "Primary", 1.5, 2.05, 1.3)
            can(q, "Glow", 2.0, 2.75, 1.08)
            can(q, "Primary", 2.7, 3.15, 1.3)
            # a white cap in a golden rim
            can(q, "Gold", 3.1, 3.35, 1.45)
            can(q, "Primary", 3.3, 3.65, 1.32)
            can(q, "Hardware", 3.6, 3.9, 0.6, 6)
            can(small, "Gold", 1.68, 1.84, 1.38)
            for x in (-1, 1):
                for dy in (-0.62, 0.62):
                    rod(q, "Gold", (x * 1.0, y + dy, s * 1.9), (x * 1.0, y + dy, s * 2.85), 0.2, 4)
                stud(small, x * 1.3, y, s * 1.78, x, 0.17)
            roof(small, 0, y, s * 3.9, s, 0.24)
    for x in (-1, 1):
        # A cable along each flank of the grip, clipped at every wrap.
        pipe(p, "Detail", [(x * 1.95, -18.6, 0), (x * 1.95, -2.6, 0)], 0.3, 6, 1)
        for y in (-17.9, -14.65, -11.55, -8.45, -4.2):
            block(q, "Gold", x * 1.1, x * 2.35, y - 0.32, y + 0.32, -0.46, 0.46, 0.1)


def pommel(p, q, small):
    """The pommel: a golden wheel in a white tyre, with a pale gem in both faces and in its back."""

    def disc(ch, x0, x1, r, sides=12):
        spun(q, ch, (x0, -20.9, 0), (x1, -20.9, 0), [(0, r), (1, r)], sides)

    spun(q, "Gold", (-1.35, -20.9, 0), (1.35, -20.9, 0), [(0, 2.55), (0.18, 3.05), (0.82, 3.05), (1, 2.55)], 8)
    for x in (-1, 1):
        disc("Hardware", x * 1.2, x * 1.62, 2.2)
        disc("Primary", x * 1.55, x * 1.9, 1.75)
        spun(q, "Gold", (x * 1.8, -20.9, 0), (x * 2.2, -20.9, 0), [(0, 1.2), (1, 0.95)], 8)
        spun(q, "Glow", (x * 2.1, -20.9, 0), (x * 2.6, -20.9, 0), [(0, 0.8), (1, 0.4)], 8)
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            stud(small, x * 1.9, -20.9 + math.cos(a) * 1.48, math.sin(a) * 1.48, x, 0.16)
    # white plates on the broad rim, inside two golden edges
    spun(q, "Primary", (-0.95, -20.9, 0), (0.95, -20.9, 0), [(0, 3.04), (0.15, 3.24), (0.85, 3.24), (1, 3.04)], 8)
    for s in (1, -1):
        block(q, "Hardware", -1.05, 1.05, -21.6, -20.2, s * 2.6, s * 3.3, 0.2)
        roof(small, 0, -20.9, s * 3.3, s, 0.3)
    spun(q, "Gold", yv(-19.3), yv(-18.2), [(0, 2.0), (0.4, 1.9), (1, 1.4)], 8)
    spun(q, "Glow", yv(-24.0), yv(-23.4), [(0, 0.4), (1, 0.8)], 8)


def build():
    b = Remake("GodRailgun3", (10, 48, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    for s in (1, -1):
        blade(p, b.node(f"keepblade{s + 1}", soft=0), small, s)
    clamps = b.node("keepclamps", soft=0)
    for y, wide, top in ((8.3, 1.05, 2.65), (16.0, 0.95, 2.6), (20.9, 0.8, 2.05)):
        clamp(clamps, small, y, wide, top)
    q = b.node("keepguard", soft=0)
    guard(p, q, small)
    bearings(q, small)
    grip(p, b.node("keepgrip", soft=0), small)
    pommel(p, b.node("keeppommel", soft=0), small)
    return b
