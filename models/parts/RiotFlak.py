"""Riot flak, "Flare Gun". Four break-open flare barrels in two pairs, and between the pairs a glass case where the spare flares already burn. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Riot"
PAINTS = {
    "Primary": "#f25c0a",
    "Secondary": "#e9e6dc",
    "Accent": "#ffc414",
    "Hardware": "#141416",
    "Detail": "#b4babf",
    "Copper": "#d9a04a",
    "Red": "#c11424",
    "Gold": "#e9b22c",
    "Ivory": "#f1ece0",
    "Foam": "#34353b",
}
MESHES = {
    "Accent.HaloA": [("rack", ("Detail", "Gold", "Hardware", "Ivory", "Red"))],
    "Glow.HaloA": [("rack", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Red"))],
    "Accent": [("*", ("Secondary", "Gold", "Accent", "Copper", "Ivory", "Foam"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.143, 15.126, 7.054)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("pane",)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Flare flames: white-hot at the foot, then orange, then deep red tips.
    t = between(-0.3, 1.5, points[:, 2])
    base = np.stack([np.ones_like(t), 0.16 * (1 - between(-0.1, 0.2, t)) + 0.33 - 0.28 * between(0.3, 0.8, t), 0.2 * (1 - between(-0.1, 0.15, t)) + 0.1], 1)
    return base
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
    b = Remake("RiotFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main

    def T_(x, y, z):
        return Matrix.Translation((x, y, z))

    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=0.2, cut=0.15):
        q.slab(ch, frame((0, y0, 0), Z, X), box(z0, x0, z1, x1, cut), y1 - y0, min(c, (y1 - y0) * 0.4))

    def side(x, y, z):
        return face((x, y, z), Y, Z, X)

    def rod(q, ch, a, c, r, n=16):
        spun(q, ch, a, c, [(0, r * 0.8), (0.04, r), (0.96, r), (1, r * 0.8)], n)

    HY = -1.0
    mouths = []
    for s in (1, -1):
        for x, z, end in ((-1.5, s * 5.55, 12.3), (1.35, s * 3.0, 15.0)):
            A = T_(x, 0, z)
            # the barrel: thick at the chamber, then long and thin, with a rib on top and bands
            tube(p, "Secondary", [(HY, 0.3), (HY, 0.98), (1.4, 0.98), (1.75, 0.66), (end - 2.3, 0.56), (end - 2.3, 0.4), (HY + 0.3, 0.3)], 28, A)
            tube(p, "Primary", [(1.9, 0.6), (1.9, 0.86), (4.0, 0.84), (4.0, 0.6)], 28, A)
            for i in range(8):
                a = TAU * (i + 0.5) / 8
                e = Vector((math.cos(a), 0, math.sin(a)))
                p.slab("Hardware", face(Vector((x, 2.2, z)) + e * 0.83, Vector((-e.z, 0, e.x)), yv(1), e), box(-0.14, 0, 0.14, 1.45, 0.13), 0.07, 0.02)
            coil(p, "Detail", (x, 4.5, z), (x, 7.6, z), 0.8, 8, 0.13, 7, 18)
            for y in (4.25, 7.6):
                tube(p, "Hardware", [(y, 0.5), (y, 0.9), (y + 0.1, 1.0), (y + 0.3, 0.9), (y + 0.3, 0.5)], 24, A)
            for y in (8.6, 9.2):
                tube(p, "Primary", [(y, 0.5), (y, 0.74), (y + 0.3, 0.74), (y + 0.3, 0.5)], 24, A)
            # the flash cone: a flared black funnel with a white collar, an orange lip and petals of cooling slots
            tube(
                p,
                "Hardware",
                [(end - 2.5, 0.5), (end - 2.5, 0.76), (end - 1.8, 0.78), (end - 0.25, 1.45), (end - 0.25, 1.27), (end - 1.7, 0.55), (end - 2.4, 0.42)],
                36,
                A,
            )
            tube(p, "Secondary", [(end - 2.3, 0.7), (end - 2.3, 0.94), (end - 1.85, 0.96), (end - 1.85, 0.7)], 32, A)
            tube(
                p,
                "Primary",
                [(end - 0.4, 1.24), (end - 0.4, 1.5), (end - 0.2, 1.6 if z * s < 4 else 1.45), (end, 1.5 if z * s < 4 else 1.4), (end, 1.3), (end - 0.4, 1.2)],
                36,
                A,
            )
            for i in range(6):
                a = TAU * i / 6
                e = Vector((math.cos(a), 0, math.sin(a)))
                pipe(
                    p,
                    "Primary",
                    [Vector((x, end - 1.75, z)) + e * 0.82, Vector((x, end - 1.0, z)) + e * 1.05, Vector((x, end - 0.3, z)) + e * 1.46],
                    0.13,
                    6,
                    2,
                )
            mouths.append([x, end - 0.15, z])
            # the hinge knuckle of this barrel
            rod(p, "Gold", (x - 0.75, HY, z - s * 0.95), (x + 0.75, HY, z - s * 0.95), 0.42)
        # the yoke that ties the two barrels of a pair, far forward
        for y in (8.0, 3.9):
            a, c = Vector((-1.5, y, s * 5.55)), Vector((1.35, y, s * 3.0))
            if y > 5:
                p.horn("Hardware", [a, c], [0.3, 0.3], 8)
            else:
                p.horn("Foam", [a, c], [0.42, 0.42], 8)
        # ---- the breech of the pair: a solid orange block behind the hinge, with its latch, hammers and loops of shells
        z0, z1 = sorted((s * 2.55, s * 6.35))
        bx(p, "Primary", -2.3, 2.0, -9.2, -1.7, z0, z1, 0.45, 0.9)
        bx(p, "Hardware", -2.45, 2.15, -1.85, -1.1, z0 - 0.12, z1 + 0.12, 0.12, 0.9)
        for y in (-8.9, -5.9):
            bx(p, "Secondary", -2.45, 2.15, y, y + 0.5, z0 - 0.12, z1 + 0.12, 0.1, 0.9)
        # the hinge cheeks and the big pin
        for x in (-2.55, 2.25):
            p.slab("Detail", frame((x, -2.6, s * 3.4), Y, Z), box(0, -1.0, 2.3, 1.0, 0.7) if s > 0 else box(0, -1.0, 2.3, 1.0, 0.7), 0.3, 0.08)
        rod(p, "Detail", (-2.8, HY + 0.05, s * 3.4), (2.85, HY + 0.05, s * 3.4), 0.3)
        for x in (-2.8, 2.6):
            spun(p, "Hardware", (x, HY + 0.05, s * 3.4), (x + 0.28, HY + 0.05, s * 3.4), [(0, 0.62), (1, 0.58)], 6)
        # a bandolier: five spare shells in loops on the outer face
        f = side(2.0, -4.8, s * 4.9)
        p.slab("Foam", f, box(-1.7, -1.15, 2.4, 1.15, 0.2), 0.16, 0.04)
        for i in range(5):
            y = -5.95 + i * 0.82
            c = Vector((2.45, y, s * 4.9))
            rod(p, "Red", c + Vector((0, 0, -0.75)), c + Vector((0, 0, 0.95)), 0.34, 14)
            for dz in (-1.0 if s > 0 else 1.0,):
                spun(
                    p,
                    "Gold",
                    c + Vector((0, 0, -0.75 if s > 0 else 0.95)),
                    c + Vector((0, 0, -1.15 if s > 0 else 1.35)),
                    [(0, 0.38), (0.8, 0.38), (1, 0.42)],
                    14,
                )
            spun(p, "Secondary", c + Vector((0, 0, 0.1)), c + Vector((0, 0, 0.4)), [(0, 0.37), (1, 0.37)], 14)
        for dz in (-0.45, 0.5):
            p.slab("Hardware", f @ T_(0, dz, 0.16), box(-1.7, -0.14, 2.4, 0.14, 0.05), 0.7, 0.1)
        # latch lever and a cocked hammer behind
        p.horn("Detail", [(2.2, -7.2, s * 5.6), (2.85, -7.4, s * 5.9), (2.8, -8.6, s * 6.2)], [0.3, 0.24, 0.2], 8)
        p.ball("Accent", (2.8, -8.75, s * 6.22), 0.34, 12)
        for z in (s * 3.0, s * 5.55):
            x = 1.35 if abs(z) < 4 else -1.5
            spun(p, "Hardware", (x, -9.2, z), (x, -9.75, z), [(0, 0.9), (1, 0.8)], 20)
            spun(p, "Copper", (x, -9.7, z), (x, -10.0, z), [(0, 0.6), (1, 0.5)], 16)
            p.horn(
                "Detail", [(x, -9.3, z + s * 0.5), (x, -10.4, z + s * 0.75), (x, -11.2, z + s * 0.55), (x, -11.45, z + s * 0.05)], [0.34, 0.34, 0.3, 0.18], 8
            )
        chips_at = None
        stripes(p, face((-0.2, -7.2, s * 6.36), Y, X, (0, 0, s)), 2.2, 3.4, 6, "Accent", "Hardware")
        label(p, face((-0.2, -3.8, s * 6.36), Y, X, (0, 0, s)), 2.0, 2.6, "Secondary", 4, 3)

    # ---- the spine behind: the mech's bearing, the grip of a flare pistol and its lanyard
    lug(p, (-6, -5.6, 0), (-3.4, -5.6, 0), 2.4)
    spun(p, "Hardware", (-3.6, -5.6, 0), (-2.0, -5.6, 0), [(0, 1.8), (1, 2.0)], 28)
    bx(p, "Hardware", -2.2, -0.9, -9.4, -1.6, -2.6, 2.6, 0.3, 0.4)
    p.slab("Primary", frame((-1.1, 0, 0), Y, Z), [(-13.6, -2.6), (-9.0, -2.4), (-9.0, 2.4), (-13.6, 2.6), (-15.0, 1.5), (-15.0, -1.5)], 1.9, 0.35)
    p.slab("Foam", frame((0.8, 0, 0), Y, Z), [(-13.4, -2.0), (-9.5, -1.9), (-9.5, 1.9), (-13.4, 2.0), (-14.4, 1.1), (-14.4, -1.1)], 0.28, 0.08)
    for k in range(8):
        y = -13.1 + k * 0.47
        p.slab("Hardware", side(1.08, y, 0), box(-0.1, -1.6, 0.1, 1.6, 0.05), 0.1, 0.02)
    for y, z in ((-13.9, 0), (-9.9, 1.3), (-9.9, -1.3)):
        p.bolt(side(1.08, y, z), 0, 0, 0, 0.28)
    # a white medallion with a red flare shell seen end on, and two brass straps over the grip
    spun(p, "Secondary", (1.0, -11.7, 0), (1.35, -11.7, 0), [(0, 1.2), (0.7, 1.2), (1, 1.05)], 32)
    spun(p, "Gold", (1.3, -11.7, 0), (1.5, -11.7, 0), [(0, 0.82), (1, 0.76)], 32)
    spun(p, "Red", (1.45, -11.7, 0), (1.62, -11.7, 0), [(0, 0.52), (1, 0.45)], 24)
    spun(p, "Copper", (1.6, -11.7, 0), (1.72, -11.7, 0), [(0, 0.18), (1, 0.14)], 12)
    boltring(p, (1.36, -11.7, 0), Y, Z, 1.02, 8, 0.1)
    for y in (-13.3, -10.1):
        p.slab("Gold", side(1.08, y, 0), box(-0.22, -2.15, 0.22, 2.15, 0.08), 0.2, 0.05)
    pipe(p, "Gold", [Vector((math.cos(TAU * i / 20) * 0.7 - 0.1, -15.0 + 0.02 * i, math.sin(TAU * i / 20) * 0.7)) for i in range(21)], 0.14, 6, 1)

    # ---- the glass case between the two breeches: an armored frame, a floor and a lid, and inside it five flares that burn
    CY, CX = -3.9, 2.0

    def ringz(q, ch, z0, z1, r0, r1, c=0.1, n=8, ph=math.pi / 8):
        q.loft(
            ch,
            F,
            [
                [(CX + math.cos(TAU * i / n + ph) * r, CY + math.sin(TAU * i / n + ph) * r * 1.35, z) for i in range(n)]
                for z, r in ((z0, r0), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0), (z0, r0))
            ],
            False,
        )

    for s in (1, -1):
        ringz(p, "Secondary", min(s * 2.05, s * 2.55), max(s * 2.05, s * 2.55), 0.05, 3.45)
        ringz(p, "Primary", min(s * 1.7, s * 2.0), max(s * 1.7, s * 2.05), 2.95, 3.35)
        ringz(p, "Hardware", min(s * 1.55, s * 1.72), max(s * 1.55, s * 1.72), 2.8, 3.15)
    post = [(CX + math.cos(TAU * i / 8 + math.pi / 8) * 3.2, CY + math.sin(TAU * i / 8 + math.pi / 8) * 3.2 * 1.35) for i in range(8)]
    for i, (x, y) in enumerate(post):
        rod(p, "Detail", (x, y, -2.0), (x, y, 2.0), 0.2, 10)
        for z in (-1.55, 1.25):
            spun(p, "Hardware", (x, y, z), (x, y, z + 0.3), [(0, 0.33), (1, 0.33)], 8)
    b.spots["case"] = [CX, CY, 0]
    bx(p, "Red", -1.0, -0.35, CY - 3.2, CY + 3.2, -1.75, 1.75, 0.15, 0.2)
    g = b.node("pane", (CX, CY, 0), None, 0)
    g.loft(
        "Glow",
        F,
        [
            [(math.cos(TAU * i / 8 + math.pi / 8) * r, math.sin(TAU * i / 8 + math.pi / 8) * r * 1.35, z) for i in range(8)]
            for z, r in ((-1.75, 3.04), (1.75, 3.04), (1.75, 3.0), (-1.75, 3.0), (-1.75, 3.04))
        ],
        False,
    )
    q = b.node("rack", (CX, CY, 0), None, 0.03)
    tips = []
    spun(q, "Hardware", (0, 0, -2.0), (0, 0, -1.5), [(0, 2.6), (1, 2.4)], 32)
    spun(q, "Gold", (0, 0, -1.5), (0, 0, -1.25), [(0, 0.7), (1, 0.5)], 16)
    rod(q, "Detail", (0, 0, -1.5), (0, 0, 1.9), 0.2, 10)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        c = Vector((math.cos(a) * 1.85, math.sin(a) * 2.4, 0))
        h = (-0.35, -0.7, -0.15, -0.5, -0.85)[i]
        spun(q, "Gold", c + Vector((0, 0, -1.55)), c + Vector((0, 0, -0.95)), [(0, 0.78), (0.3, 0.78), (0.35, 0.68), (1, 0.68)], 18)
        rod(q, "Red", c + Vector((0, 0, -1.0)), c + Vector((0, 0, h)), 0.48, 18)
        spun(q, "Ivory", c + Vector((0, 0, -0.85)), c + Vector((0, 0, -0.55)), [(0, 0.65), (1, 0.65)], 18)
        spun(q, "Hardware", c + Vector((0, 0, h)), c + Vector((0, 0, h + 0.25)), [(0, 0.65), (0.6, 0.5), (1, 0.2)], 14)
        tips.append([c.x, c.y, h + 0.3])
    b.spots["tips"] = tips
    # smoke stacks on the case: two short pipes on the outer side of the lid and floor, and a red hose to each breech
    vents = []
    for s in (1, -1):
        pipe(p, "Detail", [(CX + 1.2, CY + 2.0, s * 2.4), (CX + 2.5, CY + 2.6, s * 2.45), (CX + 3.3, CY + 3.4, s * 2.3)], 0.3, 10, 4)
        spun(p, "Hardware", (CX + 3.2, CY + 3.3, s * 2.3), (CX + 3.75, CY + 3.85, s * 2.2), [(0, 0.34), (0.3, 0.5), (1, 0.55), (0.9, 0.36)], 16)
        vents.append([CX + 3.8, CY + 3.9, s * 2.2])
        braid(
            p, [(CX - 0.4, CY - 3.7, s * 1.8), (CX + 0.6, CY - 5.0, s * 2.0), (CX + 0.7, CY - 5.0, s * 2.9), (CX - 0.2, CY - 4.2, s * 3.0)], 0.2, "Gold", "Red"
        )
        gauge(p, side(2.4, -8.3, s * 3.3), 0.6, "Secondary")
    b.spots["vents"] = vents
    b.spots["mouths"] = mouths
    chips(p, 30, 13, "Primary", 0.9)
    b.shine = dict(
        Primary=(0.2, 0.42),
        Secondary=(0.25, 0.42),
        Accent=(0.3, 0.42),
        Detail=(0.92, 0.25),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.35),
        Gold=(0.75, 0.3),
        Ivory=(0.1, 0.55),
        Foam=(0.3, 0.55),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *(at, turn)) for n, q, at, turn in b.nodes if n not in GONE]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The flames that burn on the spare flares.
    w = [q_ for name, q_, _, _ in b.nodes if name == "rack"][0]
    for i, (x, y, z) in enumerate(tips):
        w.turned(
            "Glow",
            Vector((x, y, z - 0.1)),
            Vector((x + 0.12 * (-1) ** i, y, z + 1.25 + 0.12 * (i % 3))),
            [(0, 0.25), (0.2, 0.55), (0.45, 0.45), (0.7, 0.24), (1, 0.03)],
            12,
        )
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
