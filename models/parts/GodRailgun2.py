"""Eight Rays: two jade rails in front of a golden ring that carries eight capacitor cells, standing out like the rays of a sun.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.GodRailgun import bearings, block, hexbolt, rod, roof, stud, yz

GRADE = "God"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#0f7a5a",
    "Secondary": "#efe7d2",
    "Accent": "#c4860f",
    "Gold": "#eeb228",
    "Hardware": "#171b22",
    "Detail": "#a7b4b0",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffe9a0"
PLAIN = 9000


def rail(p, q, small, s):
    """One rail: contact teeth at the gap, a black bed with light in it, and jade armor with golden flames along its back."""

    def zz(*pts):
        return [(y, s * z) for y, z in pts]

    yz(q, "Hardware", -0.62, 0.62, zz((0.4, 0.85), (22.0, 0.85), (23.2, 0.98), (21.6, 1.4), (12, 2.0), (0.4, 1.85)), 0.0)
    for x in (-1, 1):
        yz(q, "Glow", x * 0.58, x * 0.74, zz((2.2, 1.1), (21.4, 1.1), (21.4, 1.34), (2.2, 1.34)), 0.0)
    y = 2.8
    while y < 21.0:
        block(p, "Detail", -0.5, 0.5, y, y + 0.55, s * 0.68, s * 0.96, 0.08)
        y += 1.3
    # The jade armor swells in the middle of the rail and ends in a long point.
    for x in (-1, 1):
        yz(q, "Primary", x * 0.3, x * 1.2, zz((0.6, 1.55), (5.6, 1.55), (6.6, 2.1), (5.6, 2.75), (1.0, 2.9)), 0.14)
        yz(q, "Primary", x * 0.3, x * 1.3, zz((7.4, 1.5), (13.6, 1.5), (14.6, 2.3), (12.8, 3.35), (8.4, 3.0)), 0.14)
        yz(q, "Primary", x * 0.3, x * 1.05, zz((15.4, 1.5), (19.4, 1.45), (20.4, 1.95), (18.8, 2.75), (16.0, 2.7)), 0.14)
        yz(q, "Primary", x * 0.22, x * 0.82, zz((21.0, 1.2), (24.0, 0.9), (22.6, 1.65), (21.0, 2.1)), 0.0)
        # An ivory blade inlaid in each jade piece.
        for y0, y1, w, z0, z1 in ((1.3, 5.6, 1.2, 1.95, 2.4), (8.3, 13.4, 1.3, 1.9, 2.55), (16.0, 19.3, 1.05, 1.85, 2.3)):
            yz(q, "Secondary", x * (w - 0.05), x * (w + 0.18), zz((y0, z0), (y1, z0), (y1 - 0.9, z1), (y0 + 0.5, z1)), 0.0)
            for y in (y0 + 0.45, y1 - 1.2):
                stud(small, x * (w + 0.18), y, s * (z0 + 0.22), x, 0.15)
        yz(q, "Gold", x * 0.9, x * 1.25, zz((1.0, 1.4), (5.8, 1.4), (5.4, 1.66), (1.4, 1.66)), 0.0)
        yz(q, "Gold", x * 0.95, x * 1.36, zz((7.8, 1.36), (13.8, 1.36), (14.2, 1.66), (8.2, 1.66)), 0.0)
        yz(q, "Gold", x * 0.78, x * 1.1, zz((15.8, 1.32), (19.6, 1.32), (19.8, 1.6), (16.1, 1.6)), 0.0)
    # Flames of gold that stand off the back of the rail.
    for y, z, long, high in ((4.2, 2.6, 3.6, 1.35), (11.0, 3.05, 4.4, 1.6), (17.6, 2.55, 3.4, 1.25)):
        yz(q, "Gold", -0.24, 0.24, zz((y - 1.2, z), (y + 1.6, z), (y + 0.2, z + 0.55), (y - long, z + high), (y - 1.2, z + 0.55)), 0.08)
        block(p, "Hardware", -0.42, 0.42, y - 0.7, y + 0.9, s * (z - 0.35), s * (z + 0.3), 0.1)
        for x in (-1, 1):
            stud(small, x * 0.42, y + 0.1, s * z, x, 0.16)
    # Ivory fins that float over the joints of the armor, on light.
    for y, z in ((7.2, 3.55), (15.2, 3.45), (21.0, 2.75)):
        for x in (-1, 1):
            yz(q, "Secondary", x * 0.14, x * 0.5, zz((y - 1.1, z), (y + 1.2, z - 0.15), (y + 0.1, z + 0.5), (y - 1.6, z + 0.6)), 0.0)
        spun(q, "Glow", (0, y - 0.1, s * (1.6 if y < 20 else 1.5)), (0, y - 0.1, s * (z + 0.05)), [(0, 0.36), (0.6, 0.14), (1, 0.3)], 6)
    spun(q, "Glow", (0, 22.6, s * 1.05), (0, 22.6, s * 0.4), [(0, 0.26), (1, 0.05)], 6)


def clamp(q, small, y, wide, top):
    """A closed golden frame around both rails, with a jade shield on top and a sun stone on each flank."""
    for x in (-1, 1):
        block(q, "Gold", x * (wide - 0.05), x * (wide + 0.42), y - 0.4, y + 0.4, -top, top)
        spun(q, "Hardware", (x * (wide + 0.3), y, 0), (x * (wide + 0.68), y, 0), [(0, 0.82), (1, 0.66)], 8)
        spun(q, "Glow", (x * (wide + 0.6), y, 0), (x * (wide + 0.86), y, 0), [(0, 0.38), (1, 0.22)], 6)
        for z in (-top + 0.55, top - 0.55):
            stud(small, x * (wide + 0.42), y, z, x, 0.17)
    for s in (1, -1):
        block(q, "Hardware", -wide - 0.5, wide + 0.5, y - 0.5, y + 0.5, s * (top - 0.15), s * (top + 0.25), 0.14)
        block(q, "Secondary", -wide + 0.2, wide - 0.2, y - 0.62, y + 0.62, s * (top + 0.15), s * (top + 0.45), 0.14)


def hub(p, q, small):
    """The black block of the bearings, wrapped in jade plates with golden bridges."""
    block(q, "Hardware", -2.6, 2.6, -2.4, 1.2, -2.5, 2.5, 0.6)
    for s in (1, -1):
        for x in (-1, 1):
            yz(q, "Primary", x * 2.5, x * 3.0, [(-3.0, s * 0.5), (-2.0, s * 2.9), (0.2, s * 3.2), (2.0, s * 1.6), (1.4, s * 0.4)], 0.14)
            for y, z in ((-1.6, 2.6), (0.1, 2.75), (-2.5, 1.1)):
                stud(small, x * 3.0, y, s * z, x, 0.18)
        block(q, "Gold", -2.8, 2.8, -1.7, -0.7, s * 2.4, s * 3.15, 0.2)
        block(q, "Secondary", -1.6, 1.6, -0.4, 1.7, s * 2.35, s * 2.85, 0.3)
        block(p, "Hardware", -0.5, 0.5, -0.1, 1.4, s * 2.7, s * 3.1, 0.1)
        spun(p, "Glow", (0, 0.65, s * 3.0), (0, 0.65, s * 3.32), [(0, 0.34), (1, 0.2)], 6)
        for x in (-2.2, 2.2):
            roof(small, x, -1.2, s * 3.15, s, 0.22)
        spring(p, (0, -8.62, s * 3.5), (0, -2.0, s * 3.5), 0.36, 6, 0.14, "Detail", "Hardware")
        block(q, "Gold", -0.62, 0.62, -2.3, -1.6, s * 2.4, s * 3.85, 0.1)


def along_y(y):
    return frame((0, y, 0), X, (0, 0, -1))


def sun(p, q, small):
    """The golden ring behind the hub and the eight cells that stand on it, long and short in turn."""
    spun(q, "Hardware", yv(-13.4), yv(-2.2), [(0, 1.45), (1, 1.45)], 10)
    # The ring, in eight pieces with light between them, and a second thin ring behind.
    for i in range(8):
        a = TAU * i / 8
        arc(q, "Gold", along_y(-9.0), 3.0, 4.35, a + 0.015, a + TAU / 8 - 0.015, -0.75, 0.75, 0.2, 2)
        arc(q, "Secondary", along_y(-9.0), 3.35, 3.95, a + 0.12, a + TAU / 8 - 0.12, -0.98, 0.98, 0.1, 2)
    # The hub of the ring: eight spokes around a band of light, with air between them.
    spun(q, "Gold", yv(-10.0), yv(-8.2), [(0, 1.5), (0.3, 1.95), (0.7, 1.95), (1, 1.5)], 8)
    spun(q, "Glow", yv(-9.4), yv(-8.8), [(0, 2.12), (1, 2.12)], 16)
    for i in range(8):
        e, t = across(TAU * i / 8)
        rod(q, "Hardware", e * 1.6 + yv(-9.1), e * 3.2 + yv(-9.1), 0.42)
        rod(small, "Gold", e * 2.45 + yv(-9.1), e * 2.75 + yv(-9.1), 0.56)
    spun(q, "Gold", yv(-6.2), yv(-5.2), [(0, 1.7), (0.3, 2.25), (0.7, 2.25), (1, 1.7)], 12)
    spun(q, "Glow", yv(-5.0), yv(-3.6), [(0, 1.62), (1, 1.62)], 12)
    spun(q, "Secondary", yv(-3.7), yv(-2.3), [(0, 1.8), (0.3, 2.15), (1, 2.15)], 12)
    for i in range(4):
        e, t = across(TAU * i / 4 + TAU / 8)
        p.horn("Secondary", [e * 1.6 + yv(-8.6), e * 2.15 + yv(-5.7), e * 1.9 + yv(-3.0)], [0.3, 0.3, 0.24], 6)
    for i in range(8):
        # A short golden ray between each two cells, and bolts on the front of the ring.
        e, t = across(TAU * (i + 0.5) / 8)
        spun(q, "Gold", e * 4.1 + yv(-9.0), e * 5.3 + yv(-8.2), [(0, 0.65), (0.3, 0.5), (1, 0.04)], 4)
        for k in (-1, 1):
            u, v = across(TAU * (i + 0.5 + 0.3 * k) / 8)
            hexbolt(small, face(u * 3.68 + yv(-8.0), v, u, (0, 1, 0)), 0.2)
    for i in range(8):
        e, t = across(TAU * i / 8)
        long = i % 2
        a = e * 3.6 + yv(-9.8)
        b = e * (6.3 if long else 3.95) + yv(-14.2 if long else -13.8)
        d = (b - a).normalized()
        size = (b - a).length
        r = 1.2 if long else 1.05

        def at(f):
            return a + d * (size * f)

        spun(q, "Hardware", at(0.02), at(0.2), [(0, r * 0.9), (0.4, r * 1.1), (1, r * 1.1)], 8)
        spun(q, "Primary", at(0.19), at(0.43), [(0, r), (1, r)], 9)
        spun(q, "Glow", at(0.42), at(0.6), [(0, r * 0.82), (1, r * 0.82)], 9)
        spun(q, "Primary", at(0.59), at(0.76), [(0, r), (1, r)], 9)
        for f in (0.42, 0.6):
            spun(q, "Gold", at(f - 0.022), at(f + 0.022), [(0, r * 1.15), (1, r * 1.15)], 9)
        spun(q, "Hardware", at(0.75), at(0.86), [(0, r * 1.1), (0.5, r * 1.1), (1, r * 0.75)], 8)
        spun(q, "Gold", at(0.85), at(0.91), [(0, r * 0.55), (1, r * 0.55)], 6)
        spun(q, "Gold", at(0.9), at(1.06), [(0, r * 0.62), (1, 0.06)], 6)
        out = (e - d * e.dot(d)).normalized()
        for k in (-1, 1):
            side = d.cross(out) * k
            rod(p, "Hardware", at(0.4) + side * r * 0.9 + out * 0.2, at(0.62) + side * r * 0.9 + out * 0.2, 0.17)
        rod(p, "Hardware", at(0.4) + out * r * 0.94, at(0.62) + out * r * 0.94, 0.18)
        for f in (0.3, 0.68):
            spun(small, "Gold", at(f - 0.02), at(f + 0.02), [(0, r * 1.07), (1, r * 1.07)], 9)
            hexbolt(small, face(at(f + 0.08) + out * r * 0.99, t, d, out), 0.17)


def tail(p, q, small):
    """The back: a caged core of light between four ivory blades that close to a point."""
    spun(q, "Hardware", yv(-15.2), yv(-12.8), [(0, 1.5), (0.3, 2.1), (1, 1.8)], 12)
    spun(q, "Gold", yv(-14.6), yv(-13.8), [(0, 2.1), (0.5, 2.45), (1, 2.1)], 12)
    spun(q, "Glow", yv(-20.4), yv(-15.0), [(0, 0.8), (0.3, 1.5), (0.65, 1.5), (1, 0.8)], 12)
    spun(q, "Gold", yv(-18.0), yv(-17.3), [(0, 1.55), (0.5, 1.85), (1, 1.55)], 12)
    spun(q, "Hardware", yv(-21.6), yv(-20.2), [(0, 1.0), (0.4, 1.45), (1, 1.3)], 10)
    spun(q, "Gold", yv(-24.0), yv(-21.5), [(0, 0.08), (0.6, 0.62), (1, 0.8)], 8)
    for i in range(4):
        e, t = across(TAU * i / 4)
        pts = [(-13.0, 1.6), (-16.4, 3.9), (-19.4, 3.8), (-23.8, 0.7), (-19.8, 2.3), (-16.6, 2.4)]
        place = frame(t * -0.35, (0, 1, 0), e)
        if Vector((0, 1, 0)).cross(e).dot(t) < 0:
            place = frame(t * 0.35, (0, 1, 0), e)
        q.slab("Secondary", place, pts, 0.7, 0.12)
        rib = [(-14.6, 2.45), (-16.6, 3.4), (-19.0, 3.35), (-21.6, 1.85), (-19.2, 2.8), (-16.6, 2.9)]
        place = frame(t * -0.5, (0, 1, 0), e)
        if Vector((0, 1, 0)).cross(e).dot(t) < 0:
            place = frame(t * 0.5, (0, 1, 0), e)
        q.loft("Primary", place, [[(a, b, d) for a, b in rib] for d in (0, 1.0)])
        for y, r in ((-15.4, 2.9), (-20.2, 2.8)):
            for k in (-1, 1):
                hexbolt(small, face(e * r + yv(y) + t * k * 0.35, (0, 1, 0), e, t * k), 0.19)
        rod(p, "Detail", e * 1.2 + yv(-16.6), e * 2.4 + yv(-16.6), 0.26)
        rod(p, "Detail", e * 1.2 + yv(-19.2), e * 2.5 + yv(-19.2), 0.26)


def build():
    b = Remake("GodRailgun2", (10, 48, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    for s in (1, -1):
        rail(p, b.node(f"keeprail{s + 1}", soft=0), small, s)
    clamps = b.node("keepclamps", soft=0)
    for y, wide, top in ((6.9, 1.35, 2.55), (15.1, 1.3, 2.6), (20.6, 1.05, 2.05)):
        clamp(clamps, small, y, wide, top)
    q = b.node("keephub", soft=0)
    hub(p, q, small)
    bearings(q, small)
    sun(p, b.node("keepsun", soft=0), small)
    tail(p, b.node("keeptail", soft=0), small)
    return b
