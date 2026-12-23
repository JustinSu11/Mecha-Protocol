"""Groundbreaker. A built-up siege bombard (after Mallet's Mortar) whose powder chamber is a block of basalt columns around a pocket of lava. Mech at -x, muzzle at +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Colossus"
PAINTS = {
    "Primary": "#272c3a",
    "Secondary": "#5d6883",
    "Accent": "#a8231a",
    "Hardware": "#141416",
    "Detail": "#a9aeb4",
    "Copper": "#c9742f",
    "Red": "#c4261d",
    "Gold": "#e3a52c",
    "Ivory": "#6e625c",
    "Rock": "#0c0908",
}
MESHES = {
    "Glow.HaloA": [("lava", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware", "Rock"))],
    "Primary": [("*", ("Accent", "Ivory", "Primary"))],
    "Secondary": [("*", ("Gold", "Copper", "Secondary", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8a53"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.304, 18.547, 6.244)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The lava: a crust of dark orange with yellow melt between its plates. The cracks elsewhere are deep orange.
    lava = np.linalg.norm((points - (0, -7.1, 0)) / (1, 1.1, 0.8), axis=1) < 4.6
    q = points / 1.9
    steps = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)])
    near = np.floor(q)[:, None, :] + steps[None, :, :]
    jitter = np.modf(np.abs(np.sin(near @ np.array(((127.1, 269.5, 113.5), (311.7, 183.3, 271.9), (74.7, 246.1, 124.6)))) * 43758.5453))[0]
    far = np.sort(np.linalg.norm(near + jitter - q[:, None, :], axis=2), axis=1)
    crack = 1 - between(0.08, 0.26, far[:, 1] - far[:, 0])[:, None]
    melt = np.array((1, 0.95, 0.6)) * crack + np.array((0.72, 0.2, 0.02)) * (1 - crack)
    base = np.where(lava[:, None], base * melt, base * (1, 0.45, 0.1))
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    F = FLAT
    from kit.kit import _curve

    b = Remake("ColossusCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    R = random.Random(11)
    V3 = Vector

    def E(a):
        a = math.radians(a)
        return V3((math.cos(a), 0, math.sin(a))), V3((-math.sin(a), 0, math.cos(a)))  # angle 0 = +x, 90 = up

    def P(a, r, y):
        e, t = E(a)
        return e * r + yv(y)

    def plate(q, ch, a, r, y, w, l, d, c=0.12, turn=0):
        """A plate lying on a round surface: w around, l along the barrel."""
        e, t = E(a)
        q.slab(ch, face(e * r + yv(y), t, yv(1), e), box(-w / 2, -l / 2, w / 2, l / 2, min(w, l) * 0.18), d, c)

    def studs(q, r, y, n, size=0.22, off=0, skip=()):
        for i in range(n):
            a = 360 * i / n + off
            if any(abs((a - s + 180) % 360 - 180) < w for s, w in skip):
                continue
            e, t = E(a)
            q.bolt(face(e * r + yv(y), t, yv(1), e), 0, 0, 0, size)

    # ---------- the basalt columns: large upright hexagons standing round the lava, their flat tops stepped like a causeway
    seam = b.node("seams", (0, 0, 0), None, 0)

    def hexa(q, ch, x, y, rings):
        q.loft(ch, F, [[(x + math.cos(TAU * i / 6) * r, y + math.sin(TAU * i / 6) * r, z) for i in range(6)] for z, r in rings])

    HR = 1.43

    def drum(x, y, z0, z1, ch):
        hexa(p, ch, x, y, [(z0, HR - 0.2), (z0 + 0.18, HR - 0.02), (z1 - 0.18, HR - 0.02), (z1, HR - 0.2)])

    def cap(x, y, z, d, ch):
        """The flat top of a column: a lighter six-sided face, set in, with a low hump."""
        hexa(
            p,
            "Secondary" if ch == "Primary" else "Detail",
            x,
            y,
            [(z - 0.05 * d, HR - 0.42), (z + 0.1 * d, HR - 0.46)] if d > 0 else [(z - 0.1, HR - 0.46), (z + 0.05, HR - 0.42)],
        )
        hexa(p, ch, x, y, [(z + 0.05 * d, HR * 0.42), (z + 0.24 * d, HR * 0.3)] if d > 0 else [(z - 0.24, HR * 0.3), (z - 0.05, HR * 0.42)])

    def column(x, y, top, bot, ch, broken=False):
        for d, zt in ((1, top), (-1, bot)):
            if broken:
                z0, z1 = sorted((d * broken, d * zt))
                drum(x, y, z0, z1, ch)
                hexa(seam, "Glow", x, y, [(d * broken - 0.14, HR - 0.3), (d * broken + 0.14, HR - 0.3)])
            else:
                z0, z1 = sorted((d * 1.9, d * zt))
                drum(x, y, z0, z1, ch)
                hexa(seam, "Glow", x, y, [(d * 1.9 - 0.14, HR - 0.26), (d * 1.9 + 0.14, HR - 0.26)])
            cap(x, y, d * zt, d, ch)
        if not broken:
            drum(x, y, -1.74, 1.74, ch)

    # x, y, height above, height below, where the lava broke it (0 = whole). The tops stand in two tall groups with a notch over the lava.
    for x, y, up, down, br in (
        (3.35, -12.3, 5.6, 4.6, 0),
        (3.35, -9.7, 4.0, 5.9, 2.5),
        (3.35, -7.1, 3.7, 4.0, 3.1),
        (3.35, -4.5, 5.9, 5.4, 2.3),
        (3.35, -1.9, 4.5, 3.9, 0),
        (1.1, -13.6, 3.6, 3.8, 0),
        (1.1, -11.0, 6.0, 5.4, 0),
        (1.1, -8.4, 3.8, 5.9, 2.9),
        (1.1, -5.8, 5.9, 3.9, 2.6),
        (1.1, -3.2, 5.2, 6.0, 0),
        (1.1, -0.8, 3.2, 3.6, 0),
        (-1.15, -12.3, 5.9, 5.7, 0),
        (-1.15, -9.7, 4.1, 5.9, 3.0),
        (-1.15, -7.1, 3.8, 4.0, 3.0),
        (-1.15, -4.5, 6.0, 5.9, 3.0),
        (-1.15, -1.9, 4.4, 4.3, 0),
        (-3.4, -13.6, 3.6, 3.5, 0),
        (-3.4, -11.0, 5.8, 5.6, 0),
        (-3.4, -8.4, 3.8, 5.0, 0),
        (-3.4, -5.8, 5.6, 4.2, 0),
        (-3.4, -3.2, 4.6, 5.8, 0),
        (-3.4, -0.8, 3.2, 3.6, 0),
    ):
        column(x, y, up, down, "Primary" if int((x + 3.4) / 2.2 + (y + 14) / 2.6) % 2 else "Secondary", br)
    # the small columns that grew between the big ones, stepped like a causeway
    for x, y, z0, z1, ch in (
        (4.2, -13.4, -3.4, 3.0, "Primary"),
        (4.6, -12.9, -2.2, 1.6, "Secondary"),
        (4.2, -0.8, -3.0, 3.4, "Secondary"),
        (4.6, -1.2, -1.4, 2.4, "Primary"),
        (2.6, -13.9, -4.8, 4.7, "Secondary"),
        (2.4, 0.1, -4.4, 4.2, "Primary"),
    ):
        hexa(p, ch, x, y, [(z0, 0.5), (z0 + 0.12, 0.66), (z1 - 0.12, 0.66), (z1, 0.5)])
        hexa(p, "Detail", x, y, [(z1, 0.42), (z1 + 0.14, 0.26)])
        hexa(p, "Detail", x, y, [(z0 - 0.14, 0.26), (z0, 0.42)])
        hexa(seam, "Glow", x, y, [(z0 + (z1 - z0) * 0.4 - 0.09, 0.7), (z0 + (z1 - z0) * 0.4 + 0.09, 0.7)])
    # forged staples that hold neighbouring columns together
    for y, z in ((-11.6, 3.0), (-10.9, -3.7), (-2.6, -2.9), (-3.0, 3.3)):
        p.slab("Hardware", face((4.82, y, z), Y, Z, X), box(-0.95, -0.24, 0.95, 0.24, 0.1), 0.22, 0.05)
        for s_ in (-0.68, 0.68):
            p.bolt(face((5.04, y + s_, z), Y, Z, X), 0, 0, 0, 0.2, "Gold")
    # ---------- the pocket of lava, lumpy, turning
    lv = b.node("lava", (0, -7.1, 0), None, 0)
    for v in bmesh.ops.create_icosphere(lv.mesh["Glow"], subdivisions=5, radius=1)["verts"]:
        d = v.co.normalized()
        k = 1 + 0.05 * math.sin(d.x * 6 + 1) * math.cos(d.y * 7) + 0.04 * math.sin(d.z * 9 + 2)
        v.co = V3((d.x * 3.9 * k, d.y * 4.3 * k, d.z * 3.1 * k))
    # end walls of the pocket: black iron dishes, so nothing shows through
    for y0, y1 in ((-13.4, -11.4), (-2.8, -0.8)):
        spun(p, "Hardware", yv(y0), yv(y1), [(0, 3.0), (0.2, 3.5), (0.8, 3.5), (1, 3.0)], 36)
    # one forged strap behind the window at each side of the lava, so the columns stay the big shape
    for y in (-11.0, -3.2):
        for z in (-4.2, 4.2):
            p.slab("Accent", face((4.2, y, z), Y, Z, X), box(-0.75, -0.34, 0.75, 0.34, 0.14), 0.36, 0.08)
            p.bolt(face((4.56, y, z), Y, Z, X), 0, 0, 0, 0.24, "Gold")

    # the two round iron collars that close the chamber, front and back
    def collar(y, w, r):
        hoop(p, "Hardware", y - w / 2 - 0.25, y + w / 2 + 0.25, 2.2, r - 0.28, 0.14, 40)
        hoop(p, "Accent", y - w / 2, y + w / 2, 3.0, r, 0.24, 40)
        hoop(p, "Detail", y - 0.09, y + 0.09, r - 0.2, r + 0.07, 0.05, 40)
        studs(p, r - 0.06, y - w * 0.3, 20, 0.2, 9)
        studs(p, r - 0.06, y + w * 0.3, 20, 0.2, 9)
        for a in (0, 90, 180, 270):
            e, t = E(a + 18)
            p.slab("Gold", face(e * (r - 0.1) + yv(y), t, yv(1), e), box(-0.34, -w * 0.62, 0.34, w * 0.62, 0.12), 0.42, 0.07)

    collar(-14.5, 1.0, 4.9)
    collar(0.6, 1.1, 4.1)
    # ---------- the breech: a hexagon forging, a screw plug with cut threads, a crank wheel and a swing hinge
    spun(p, "Hardware", yv(-15.6), yv(-13.2), [(0, 3.5), (0.08, 4.1), (0.9, 4.5), (1, 4.2)], 36)
    spun(p, "Primary", yv(-15.2), yv(-13.7), [(0, 4.3), (0.15, 4.75), (0.85, 5.0), (1, 4.6)], 6)
    for i in range(6):
        a = 60 * i + 30
        e, t = E(a)
        p.slab("Accent", face(e * 4.1 + yv(-14.45), t, yv(1), e), box(-1.0, -0.55, 1.0, 0.55, 0.2), 0.3, 0.08)
        for s in (-1, 1):
            p.bolt(face(e * 4.4 + yv(-14.45) + t * s * 0.65, t, yv(1), e), 0, 0, 0, 0.2)
    for k in range(5):
        hoop(p, "Detail" if k % 2 else "Hardware", -16.9 + k * 0.27, -16.9 + k * 0.27 + 0.2, 1.2, 2.9 - 0.12 * (k % 2 == 0), 0.05, 36)
    spun(p, "Copper", yv(-17.35), yv(-16.8), [(0, 1.7), (0.4, 2.15), (1, 2.15)], 32)
    spun(p, "Hardware", yv(-18.2), yv(-17.3), [(0, 0.5), (0.2, 0.8), (1, 0.95)], 24)
    tube(p, "Accent", [(-18.0, 2.15), (-18.15, 2.3), (-18.0, 2.5), (-17.75, 2.3)], 32)
    for i in range(6):
        e, t = E(60 * i)
        pipe(p, "Accent", [e * 0.7 + yv(-17.8), e * 2.3 + yv(-17.95)], 0.16, 8, 1)
        spun(p, "Gold", e * 2.55 + yv(-18.25), e * 2.55 + yv(-17.55), [(0, 0.12), (0.3, 0.24), (0.7, 0.24), (1, 0.12)], 10)
    for a in (35, -35, 145, 215):
        e, t = E(a)
        spun(p, "Detail", e * 3.55 + yv(-16.4), e * 3.55 + yv(-14.6), [(0, 0.28), (0.1, 0.45), (0.9, 0.45), (1, 0.28)], 14)
        spun(p, "Hardware", e * 3.55 + yv(-17.2), e * 3.55 + yv(-16.3), [(0, 0.24), (1, 0.24)], 10)
        spun(p, "Copper", e * 3.55 + yv(-17.5), e * 3.55 + yv(-17.1), [(0, 0.3), (0.5, 0.38), (1, 0.3)], 10)
    # ---------- the barrel: a thick round gun tube of iron staves, hooped with rings of cut stone
    tube(p, "Hardware", [(0.8, 2.0), (0.8, 2.65), (15.6, 2.45), (15.6, 2.0)], 40)
    for i in range(14):
        a = 360 / 14 * i
        e, t = E(a)
        plate(p, "Primary" if i % 2 else "Secondary", a, 2.55, 8.5, 0.98, 13.8, 0.3, 0.08)

    def stone_hoop(y, w, r, n, turn, ch="Secondary"):
        hoop(p, "Hardware", y - w / 2 - 0.22, y + w / 2 + 0.22, 2.4, r - 0.42, 0.12, 40)
        for i in range(n):
            h = TAU / n * 0.5 - 0.035
            m = TAU * i / n + turn
            arc(p, ch, along((0, y, 0), (0, y + 1, 0)), 2.6, r, m - h, m + h, -w / 2, w / 2, 0.2, 5)
        for i in range(n):
            e, t = E(math.degrees(turn) + 360 / n * i)
            c = along((0, y, 0), (0, y + 1, 0)).to_3x3() @ V3((math.cos(TAU * i / n + turn), math.sin(TAU * i / n + turn), 0))
            if i % 2 == 0:
                p.bolt(face(c * (r - 0.02) + yv(y), c.cross(yv(1)), yv(1), c), 0, 0, 0, 0.28, "Gold")
            else:  # an iron cramp let into the stone
                p.slab("Hardware", face(c * (r - 0.04) + yv(y), c.cross(yv(1)), yv(1), c), box(-0.16, -w * 0.36, 0.16, w * 0.36, 0.06), 0.16, 0.04)
            for k, d_ in ((-0.6, 0.36), (0.55, -0.3)):  # pits and chisel marks
                c2 = along((0, 0, 0), (0, 1, 0)).to_3x3() @ V3(
                    (math.cos(TAU * i / n + turn + k * math.pi / n), math.sin(TAU * i / n + turn + k * math.pi / n), 0)
                )
                p.slab(
                    "Rock" if k < 0 else "Ivory",
                    face(c2 * (r - 0.04) + yv(y + d_), c2.cross(yv(1)), yv(1), c2),
                    [(-0.3, -0.04), (0.05, -0.12), (0.32, 0.06), (-0.04, 0.1)],
                    0.07,
                    0.01,
                )

    for y in (3.8, 8.2, 12.6):
        stone_hoop(y, 1.8, 3.5, 8, 0.2, "Ivory")
    for y in (6.0, 10.4):
        hoop(p, "Hardware", y - 0.55, y + 0.55, 2.4, 2.98, 0.12, 40)
        hoop(p, "Accent", y - 0.34, y + 0.34, 2.6, 3.1, 0.12, 40)
        studs(p, 3.06, y, 14, 0.16, 7)
    for y in (1.9, 14.5):
        hoop(p, "Copper", y - 0.25, y + 0.25, 2.4, 3.0, 0.1, 40)
    # the muzzle: one heavy ring of stone between iron hoops, and a small dark bore
    stone_hoop(16.7, 2.1, 4.1, 10, 0.1, "Ivory")
    hoop(p, "Accent", 15.0, 15.7, 2.3, 3.55, 0.16, 40)
    hoop(p, "Detail", 15.25, 15.45, 3.4, 3.65, 0.04, 40)
    tube(p, "Hardware", [(15.6, 1.15), (15.6, 3.2), (17.9, 3.2), (18.25, 2.9), (18.25, 1.15)], 40)
    hoop(p, "Accent", 18.0, 18.42, 2.3, 2.85, 0.1, 40)
    tube(p, "Detail", [(18.2, 1.12), (18.2, 1.6), (18.45, 1.5), (18.45, 1.22)], 36)
    for i in range(10):
        e, t = E(36 * i)
        p.bolt(face(e * 2.02 + yv(18.27), t, -e, yv(1)), 0, 0, 0, 0.26, "Gold")
    tube(p, "Rock", [(14.6, 1.1), (14.6, 1.17), (18.25, 1.17), (18.25, 1.1)], 36)
    spun(p, "Rock", yv(14.4), yv(14.7), [(0, 1.16), (1, 1.16)], 36)
    # coolant hoses from the chamber collar to the first stone hoop
    for a in (24, -24, 156, 204):
        pipe(p, "Copper", [P(a, 3.9, 0.8), P(a, 4.2, 1.9), P(a, 3.95, 2.6), P(a, 3.3, 3.1)], 0.26, 10, 5)
    # gauges on a plate on the +x side of the barrel root
    p.slab("Hardware", face((3.55, 2.2, 0), Y, Z, X), box(-1.0, -1.7, 1.0, 1.7, 0.3), 0.5, 0.1)
    for s in (-0.75, 0.75):
        gauge(p, face((4.2, 2.2, s), Y, Z, X), 0.6, "Copper", "Detail", 0.5 + s)
    # lava cracks in the barrel: thin slots between the staves near the chamber
    for a in (13, -13, 64, -64, 116, 244, 167, 193):
        plate(seam, "Glow", a, 2.72, 2.2, 0.16, 1.3, 0.12, 0.03)
    # ash vents at the rear of the chamber, above and below toward +x: they breathe the black smoke
    vents = []
    for a in (52, -52):
        e, t = E(a)
        spun(p, "Hardware", e * 5.4 + yv(-13.1), e * 6.3 + yv(-14.1), [(0, 0.55), (0.6, 0.6), (0.7, 0.82), (1, 0.78)], 14)
        spun(p, "Copper", e * 5.75 + yv(-13.5), e * 6.0 + yv(-13.77), [(0, 0.75), (1, 0.75)], 14)
        vents.append(list(e * 6.3 + yv(-14.1)))
    b.spots["vents"] = vents
    # the bearing on the mech's side, on a saddle that spans the chamber
    p.slab("Hardware", face((-4.85, -7.1, 0), -V3(Y), Z, -V3(X)), box(-5.0, -2.6, 5.0, 2.6, 0.9), 0.55, 0.18)
    for y in (-11.1, -3.1):
        for z in (-1.8, 1.8):
            p.bolt(face((-5.4, y, z), Y, Z, -V3(X)), 0, 0, 0, 0.34)
    lug(p, (-6.1, -7.1, 0), (-3.9, -7.1, 0), 3.0)
    chips(p, 40, 4, "Accent", 0.7)
    b.shine = dict(
        Primary=(0.3, 0.72),
        Secondary=(0.3, 0.66),
        Accent=(0.3, 0.45),
        Hardware=(0.75, 0.42),
        Detail=(0.92, 0.26),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.85, 0.32),
        Ivory=(0, 0.95),
        Rock=(0, 1),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
