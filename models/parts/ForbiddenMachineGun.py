"""Endless Scream. Six thin barrels are the throats of a choir of pale masks, and a ribbed cage holds what they scream and draw back in

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.shell import SECTION

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#15181d",
    "Secondary": "#2b3b34",
    "Accent": "#c7ab62",
    "Hardware": "#0a0c0d",
    "Detail": "#76877f",
    "Ivory": "#d3e2cb",
    "Copper": "#b08c4c",
    "Gold": "#e3c16a",
    "Red": "#3c4a42",
    "Foam": "#b6f58c",
}
MESHES = {
    "Detail.HaloA": [("spin", ("Accent", "Detail", "Hardware", "Primary"))],
    "Detail.HaloB": [
        ("mask*", ("Accent", "Foam", "Hardware", "Ivory", "Primary", "Secondary")),
        ("rib*", ("Accent", "Foam", "Hardware", "Ivory", "Primary", "Secondary")),
    ],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Hardware", "Primary", "Secondary", "Gold"))],
    "Detail": [("*", ("Detail", "Ivory"))],
    "Accent": [("*", ("Accent", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#a1ad99"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 11000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "shroudA": ((0.0, 2.591, 2.66), (0.0, -0.0, 0.0)),
    "shroudAlit": ((0.0, 2.591, 2.66), (0.0, -0.0, 0.0)),
    "shroudB": ((0.0, 2.592, -2.66), (0.0, -0.0, 0.0)),
    "shroudBlit": ((0.0, 2.592, -2.66), (0.0, -0.0, 0.0)),
    "rib0": ((0.0, -3.094, 4.838), (0.0, -0.0, 0.0)),
    "rib1": ((0.0, -7.729, 4.727), (-0.0008, -0.0294, 0.051)),
    "rib2": ((0.0, -9.859, 0.0), (0.0, -0.0636, 0.0)),
    "rib3": ((0.0, -7.576, -4.462), (0.0, -0.0049, -0.0086)),
    "rib4": ((0.0, -3.065, -4.912), (-0.0005, -0.0194, 0.0493)),
    "mask0": ((1.0, -1.57, 3.199), (0.0, -0.0, 0.0)),
    "mask1": ((1.121, -5.321, 4.595), (0.0, 0.0311, 0.0022)),
    "mask2": ((0.9, -8.766, 2.54), (0.0002, 0.0158, 0.0235)),
    "mask3": ((0.963, -1.563, -3.205), (0.0, 0.0038, 0.004)),
    "mask4": ((1.131, -5.339, -4.856), (-0.0001, 0.0332, -0.0023)),
    "mask5": ((0.928, -8.95, -2.664), (-0.0001, 0.0138, -0.0205)),
    "spin": ((0.0, -1.0, 0.0), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (3.403, 15.007, 4.606)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # A maelstrom: a white middle, bright arms that wind out of it, and dark gaps between them. The rest is green.
    y, z = points[:, 1] + 5, points[:, 2]
    far = np.sqrt(y * y + z * z) / 2.1
    core = np.sqrt(points[:, 0] ** 2 + y * y + z * z) < 2.25
    arm = between(0.2, 0.95, 0.5 + 0.5 * np.sin(3 * np.arctan2(z, y) + 10 * far))
    heart = np.exp(-((far / 0.34) ** 2))
    swirl = np.array((0.015, 0.07, 0.01)) + arm[:, None] * (0.16, 0.55, 0.1) + heart[:, None] * (0.9, 0.9, 0.7)
    soft = (0.42 + 0.58 * between(0.3, 0.62, grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4))[:, None]
    base = np.where(core[:, None], swirl / soft, base * (0.3, 0.75, 0.2))
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}

# These stand past the block, at the preview's distance and size. They are not pressed into it.
LOOSE_NODES = ("mask0", "mask1", "mask2", "mask3", "mask4", "mask5", "rib0", "rib1", "rib2", "rib3", "rib4")
LOOSE_MESHES = ("Detail.HaloB",)
STICKS_OUT = (0, 0, 3.2)


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        if _name in LOOSE_NODES:
            continue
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
    b = Remake("ForbiddenMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    Y3 = Vector((0, 1, 0))
    H = Vector((0, -5.0, 0))

    def rad(a):
        return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))  # around the barrel axis, 0 = +x, 90 = up

    def on(a, r, y):
        return rad(a)[0] * r + Vector((0, y, 0))

    D = math.radians

    # ---- the bearing and the receiver: an eight-sided breech with its heart window, spade grips of bone at the back
    lug(p, (-4, -10.6, 0), (-2.0, -10.6, 0), 2.1)
    tube(p, "Hardware", [(-13.0, 0.4), (-13.0, 1.5), (-12.6, 1.9), (-9.4, 1.9), (-9.0, 1.5), (-8.4, 1.5), (-8.4, 0.4)], 40)
    hoop(p, "Accent", -12.5, -12.25, 1.7, 2.04, 0.05)
    hoop(p, "Accent", -9.5, -9.25, 1.7, 2.04, 0.05)
    for i, a in enumerate((45, 90, 135, 225, 270, 315)):
        a = D(a)
        e, t = rad(a)
        f = face(on(a, 1.86, -10.9), t, Y3, e)
        p.slab("Primary", f, box(-0.62, -1.45, 0.62, 1.45, 0.26), 0.34, 0.08)
        p.band("Accent", f, box(-0.62, -1.45, 0.62, 1.45, 0.26), 0.05, 0.13, 0.34, 0.05)
        for y in (-0.95, 0.95):
            p.bolt(f, 0, y, 0.34, 0.13, "Detail")
    f = face(on(0, 1.92, -10.9), Vector((0, 0, 1)), Y3, Vector((1, 0, 0)))
    p.slab("Hardware", f, box(-1.05, -1.4, 1.05, 1.4, 0.4), 0.2, 0.05)
    p.band("Accent", f, box(-1.05, -1.4, 1.05, 1.4, 0.4), 0.02, 0.14, 0.2, 0.06)
    for k in range(5):
        p.slab("Detail", f @ Matrix.Translation((-0.72 + 0.36 * k, 0, 0.14)), box(-0.07, -1.1, 0.07, 1.1, 0.03), 0.14, 0.03)
    for s in (1, -1):
        p.horn("Primary", [(0, -12.4, s * 1.5), (0, -13.6, s * 2.7), (0, -15.0, s * 2.9)], [0.5, 0.34, 0.03], 4, 0.6, X)
        p.horn("Accent", [(0, -12.2, s * 1.95), (0, -13.6, s * 3.06), (0, -15.0, s * 2.94)], [0.07, 0.09, 0.02], 6)
        p.horn("Hardware", [(0, -13.0, s * 1.0), (0, -14.4, s * 1.25), (0, -14.7, s * 0.1)], [0.26, 0.22, 0.2], 8)
        spun(p, "Detail", (0, -13.6, s * 1.2), (0, -14.2, s * 1.24), [(0, 0.3), (0.2, 0.38), (0.8, 0.38), (1, 0.3)], 14)
    # the belt: linked rounds that come over the near side, from under the breech to over it
    for i in range(15):
        a = D(-78 + 156 * i / 14)
        e, t = rad(a)
        r = 2.55 + 0.55 * math.cos(a)
        c = e * r + Vector((0, -9.9, 0))
        spun(p, "Copper", c + Y3 * -0.85, c + Y3 * 0.45, [(0, 0.17), (0.06, 0.23), (0.1, 0.18), (0.14, 0.23), (1, 0.22)], 14)
        spun(p, "Gold", c + Y3 * 0.44, c + Y3 * 0.62, [(0, 0.19), (1, 0.17)], 14)
        spun(p, "Ivory", c + Y3 * 0.6, c + Y3 * 1.25, [(0, 0.16), (0.4, 0.14), (0.8, 0.07), (1, 0.01)], 14)
        for y in (-0.5, 0.15):
            tube(p, "Hardware", [(-0.1, 0.22), (-0.1, 0.29), (0.1, 0.29), (0.1, 0.22)], 14, Matrix.Translation(c + Y3 * y))
        if i < 14:
            a2 = D(-78 + 156 * (i + 1) / 14)
            c2 = rad(a2)[0] * (2.55 + 0.55 * math.cos(a2)) + Vector((0, -9.9, 0))
            for y in (-0.5, 0.15):
                pipe(p, "Detail", [c + Y3 * y + e * 0.22, c2 + Y3 * y + rad(a2)[0] * 0.22], 0.08, 6, 1)
    for s in (1, -1):
        q_ = D(78) * s
        e, t = rad(q_)
        p.slab("Primary", face(e * 2.5 + Vector((0, -10.0, 0)), t, Y3, e), box(-0.55, -0.85, 0.55, 0.85, 0.25), 0.35, 0.08)

    # ---- the ribbed cage: bone ribs from a collar behind to a collar in front, open towards the side that players see
    for y, r in ((-8.2, 1.9), (-1.9, 2.05)):
        tube(p, "Hardware", [(y - 0.42, 0.5), (y - 0.42, r - 0.2), (y - 0.22, r), (y + 0.22, r), (y + 0.42, r - 0.2), (y + 0.42, 0.5)], 40)
        hoop(p, "Accent", y - 0.13, y + 0.13, r - 0.2, r + 0.13, 0.05)
        boltring(p, (0, y + 0.43, 0), Z, X, r - 0.5, 10, 0.1)
    for a in (42, 90, 138, 222, 270, 318):
        a = D(a)
        e, t = rad(a)
        L = [on(a, 1.6, -8.0), on(a, 2.65, -7.0), on(a, 3.0, -5.0), on(a, 2.7, -3.0), on(a, 1.75, -2.0)]
        p.horn("Primary", L, [0.34, 0.3, 0.24, 0.3, 0.34], 6, 0.75, t)
        p.horn("Accent", [v + e * 0.26 for v in L], [0.05, 0.08, 0.08, 0.08, 0.05], 5)
        for y, r in ((-6.6, 2.78), (-5.0, 3.02), (-3.4, 2.8)):
            spun(p, "Detail", on(a, r - 0.1, y), on(a, r + 0.42, y + 0.1), [(0, 0.2), (0.4, 0.18), (1, 0.02)], 8)
    for s in (1, -1):  # short ribs that curl into the open side, over and under the window
        for y, k in ((-6.6, 0.9), (-5.0, 1.0), (-3.4, 0.9)):
            a = D(42 * s)
            p.horn(
                "Ivory",
                [on(a, 2.8 * k + 0.1, y), on(D(22 * s), 3.0 * k + 0.15, y + 0.25), on(D(12 * s), 2.45 * k + 0.25, y + 0.55)],
                [0.19, 0.14, 0.02],
                6,
                0.7,
                Y,
            )

    # ---- the barrels: six slim throats that turn around a spindle, with star clamps and a pale lip at each mouth
    q = b.node("spin", (0, 0, 0), None, 0.03)
    spun(q, "Hardware", (0, -1.6, 0), (0, 13.0, 0), [(0, 0.55), (0.95, 0.45), (1, 0.2)], 20)
    for i in range(6):
        a = D(30 + 60 * i)
        o = rad(a)[0] * 1.25
        spun(q, "Primary", o + Y3 * -1.6, o + Y3 * 13.2, [(0, 0.52), (0.14, 0.52), (0.16, 0.4), (1, 0.36)], 28)
        for y0, y1 in ((-0.9, 0.9), (4.4, 5.4), (8.9, 9.7)):
            spun(q, "Detail", o + Y3 * y0, o + Y3 * y1, [(0, 0.4), (0.15, 0.52), (0.85, 0.52), (1, 0.4)], 28)
        for k in range(4):
            spun(q, "Hardware", o + Y3 * (1.3 + 0.42 * k), o + Y3 * (1.5 + 0.42 * k), ring(0.4, 0.55, 0.2, 0.04), 20)
        tube(q, "Hardware", [(13.0, 0.2), (13.0, 0.46), (13.5, 0.5), (14.0, 0.46), (14.0, 0.24), (13.6, 0.2)], 28, Matrix.Translation(o))
        tube(q, "Accent", [(13.62, 0.42), (13.62, 0.56), (13.86, 0.58), (13.92, 0.44)], 28, Matrix.Translation(o))
        spun(q, "Glow", o + Y3 * 13.58, o + Y3 * 13.66, [(0, 0.17), (1, 0.17)], 20)
    for y0, y1 in ((1.3, 2.5), (5.8, 6.6), (10.1, 11.0)):
        spun(q, "Glow", (0, y0, 0), (0, y1, 0), [(0, 0.5), (0.2, 0.74), (0.8, 0.74), (1, 0.5)], 20)
    for y, big in ((3.2, 1.0), (7.3, 1.0), (11.7, 0.92)):
        prof = [(math.cos(TAU * i / 36) * (2.02 if i % 6 == 3 else 1.6) * big, math.sin(TAU * i / 36) * (2.02 if i % 6 == 3 else 1.6) * big) for i in range(36)]
        f = frame((0, y + 0.28, 0), X, Z)
        q.slab("Primary", f, prof, 0.56, 0.1)
        q.band("Accent", f, prof, 0.04, 0.17, 0.56, 0.07)
        for i in range(6):
            c = on(D(60 * i), 1.25 * big, y - 0.28)
            spun(q, "Detail", c, c + Y3 * -0.16, [(0, 0.16), (1, 0.11)], 6)
            c = c + Y3 * 0.56
            spun(q, "Detail", c, c + Y3 * 0.24, [(0, 0.16), (1, 0.11)], 6)
    spun(q, "Accent", (0, 13.0, 0), (0, 15.0, 0), [(0, 0.4), (0.3, 0.48), (0.45, 0.2), (1, 0.01)], 16)

    # ---- the long jacket: black plates with a gold ridge that float close over and under the barrels, green light in their slots
    for name, a in (("shroudA", 90), ("shroudB", 270)):
        a = D(a)
        e, t = rad(a)
        c = on(a, 2.55, 4.5)
        q = b.node(name, c, None, 0.04)
        g_ = b.node(name + "lit", c, None, 0)
        for j, (y0, L, w) in enumerate(((-5.3, 4.7, 1.45), (-0.25, 4.4, 1.25), (4.5, 3.9, 1.02))):
            P_ = [Vector((0, y0, 0)), Vector((0, y0 + L * 0.5, 0)) + e * 0.12, Vector((0, y0 + L, 0)) - e * 0.14]
            shell(q, "Primary", P_, [(w * 0.85, 0.42), (w, 0.62), (w * 0.55, 0.34)], e, 0, 1, t, SECTION)
            q.horn("Accent", [P_[0] + e * 0.42, P_[1] + e * 0.66, P_[2] + e * 0.34], [0.07, 0.12, 0.05], 6)
            for s_ in (1, -1):
                q.horn(
                    "Accent",
                    [P_[0] + t * s_ * w * 0.86 - e * 0.12, P_[1] + t * s_ * w * 1.0 - e * 0.12, P_[2] + t * s_ * w * 0.56 - e * 0.12],
                    [0.06, 0.08, 0.05],
                    5,
                )
                pipe(g_, "Glow", [Vector((0, y0 + L * u, 0)) + t * s_ * w * 0.5 + e * (0.46 - 0.25 * abs(u - 0.5)) for u in (0.2, 0.5, 0.78)], 0.075, 6, 3)
            shell(q, "Secondary", [v - e * 0.3 for v in P_], [(w * 1.02, 0.3), (w * 1.18, 0.34), (w * 0.72, 0.22)], e, 0, 1, t, SECTION)
            # the side that faces the barrels: a black channel, cross straps and slats, so it is as rich from above as from below
            q.slab("Hardware", face(Vector((0, y0 + L * 0.5, 0)) - e * 0.5, t, Y3, -e), box(-w * 0.7, -L * 0.36, w * 0.7, L * 0.36, 0.18), 0.14, 0.04)
            for u in (0.24, 0.5, 0.76):
                f_ = face(Vector((0, y0 + L * u, 0)) - e * 0.62, t, Y3, -e)
                q.slab("Accent", f_, box(-w * 0.82, -0.11, w * 0.82, 0.11, 0.05), 0.1, 0.03)
                for s_ in (1, -1):
                    q.bolt(f_, s_ * w * 0.62, 0, 0.1, 0.12, "Detail")
            for u in (0.37, 0.63):
                f_ = face(Vector((0, y0 + L * u, 0)) - e * 0.62, t, Y3, -e)
                for k in (-2, -1, 0, 1, 2):
                    q.slab("Detail", f_ @ Matrix.Translation((k * w * 0.2, 0, 0)), box(-0.07, -0.3, 0.07, 0.3, 0.03), 0.09, 0.02)
            for u in (0.14, 0.86):
                for s_ in (1, -1):
                    q.rivet(face(Vector((0, y0 + L * u, 0)) + e * 0.6 + t * s_ * 0.3, t, Y3, e), 0, 0, -0.03, 0.12, 0.08)
            q.horn("Detail", [Vector((0, y0 + L * 0.5, 0)) - e * 0.2, Vector((0, y0 + L * 0.5, 0)) - e * 0.62], [0.28, 0.18], 10)
        q.horn("Primary", [Vector((0, 8.2, 0)), Vector((0, 9.8, 0)) - e * 0.1, Vector((0, 11.4, 0)) - e * 0.75], [0.42, 0.28, 0.02], 4, 0.55, t)
        q.horn("Accent", [Vector((0, 8.3, 0)) + e * 0.3, Vector((0, 9.8, 0)) + e * 0.14, Vector((0, 11.4, 0)) - e * 0.68], [0.08, 0.08, 0.02], 5)

    # ---- a broken ribcage floats around the choir: long calm ribs of black armor with a gold edge, one between a mask and the next
    for i, (a0, a1, r) in enumerate(((55, 82, 5.1), (107, 133, 5.2), (158, 202, 4.8), (227, 253, 5.2), (278, 305, 5.1))):
        am = D((a0 + a1) / 2)
        d = Vector((0, math.cos(am), math.sin(am)))
        c = H + d * r
        q = b.node(f"rib{i}", c, None, 0.04)
        wide = i == 2

        def at(u, dr=0.0, x=0.0):
            aa = D(a0 + (a1 - a0) * u)
            rr_ = r + dr + 0.3 * math.sin(math.pi * u)
            return Vector((x, H.y + math.cos(aa) * rr_, math.sin(aa) * rr_)) - c

        L = [at(u, 0, 0.55) for u in (-0.06, 0.25, 0.5, 0.75, 1.06)]
        shell(q, "Primary", L, [(0.16, 0.12), (0.55, 0.42), (0.62, 0.5), (0.55, 0.42), (0.16, 0.12)], d, 0, 1, X, KEEL)
        q.horn("Accent", [v + d * h for v, h in zip(L, (0.12, 0.42, 0.5, 0.42, 0.12))], [0.04, 0.09, 0.1, 0.09, 0.04], 6)
        for sx in (0.5, -0.5):
            q.horn("Accent", [v + Vector((sx * k, 0, 0)) - d * 0.12 for v, k in zip(L, (0.3, 1.05, 1.18, 1.05, 0.3))], [0.03, 0.065, 0.07, 0.065, 0.03], 5)
        q.horn("Ivory", [at(u, -0.34, 0.55) for u in (0.04, 0.3, 0.5, 0.7, 0.96)], [0.02, 0.17, 0.2, 0.17, 0.02], 6)
        M_ = [at(0.5, 0.2, 0.55), at(0.5, 0.7, 0.55), at(0.34 if i < 2 else 0.66 if i > 2 else 0.5, 1.15, 0.45)]
        q.horn("Primary", M_, [0.3, 0.2, 0.015], 4, 0.5, X)
        q.horn("Accent", [v + Vector((0.13, 0, 0)) for v in M_], [0.05, 0.06, 0.012], 5)

    # ---- the masks. A face is a shell with a brow, a long nose, hollow slanted eyes and a mouth stretched wide open
    def mask(q, seed, hw=1.25, hh=1.8):
        """A carved stage mask of a singer: heavy lids, a straight nose with wings, high cheeks, a small sharp chin and a round mouth held open. Built in its own frame: x across, y up, z out of the face."""
        rr = random.Random(seed)
        NU, NV = 26, 34
        kind = seed % 3
        mw, mh, my = ((0.27, 0.2, -0.47), (0.21, 0.26, -0.48), (0.33, 0.16, -0.45))[kind]
        lid = (0.06, 0.045, 0.075)[kind]
        lean = (0.16, 0.28, -0.06)[kind]

        def halfw(v):
            return (
                math.sqrt(max(0, 1 - ((v - 0.08) / 0.95) ** 2)) * 0.98
                if v > 0.08
                else math.sqrt(max(0, 1 - ((v - 0.08) / 1.12) ** 2)) * 0.98 * (1 - 0.22 * min(1, (0.08 - v) / 0.8) ** 1.5)
            )

        def bump(u, v, cu, cv, su, sv):
            return math.exp(-(((u - cu) / su) ** 2 + ((v - cv) / sv) ** 2))

        def depth(u, v):
            h = halfw(v)
            k = min(1, abs(u) / max(h, 1e-4))
            z = 0.72 * (1 - k**2.6) ** 0.55 * (1 - 0.24 * v * v)
            au = abs(u)
            z += 0.25 * bump(au, v, 0.36, 0.43 - 0.5 * (au - 0.36) ** 2, 0.28, 0.06)  # brows, arched
            z -= 0.12 * bump(au, v, 0.37, 0.27, 0.24, 0.1)
            z += 0.14 * bump(au, v, 0.37, 0.25, 0.19, 0.085) + 0.07 * bump(au, v, 0.37, 0.315, 0.2, 0.03)  # socket, ball and lid
            ridge = 0.44 * min(1, max(0, (0.42 - v) / 0.48))
            if v > -0.1:
                z += ridge * math.exp(-((u / (0.07 + 0.06 * max(0, 0.1 - v))) ** 2)) * (1 if v > -0.04 else max(0, (v + 0.1) / 0.06))
            z += 0.12 * bump(au, v, 0.13, -0.04, 0.075, 0.055) + 0.14 * bump(au, v, 0.55, -0.04, 0.17, 0.13) - 0.09 * bump(au, v, 0.42, -0.3, 0.14, 0.2)
            d = math.hypot(u / (mw + 0.07), (v - my) / (mh + 0.07))
            z += 0.15 * math.exp(-(((d - 1) / 0.16) ** 2))  # full lips around the open mouth
            z += 0.15 * bump(u, v, 0, -0.9, 0.17, 0.09)
            return z

        holes = [(-0.37, 0.245, 0.19, lid, -lean), (0.37, 0.245, 0.19, lid, lean), (0, my, mw, mh, 0)]

        def inhole(u, v):
            for cu, cv, a, c, th in holes:
                du, dv = u - cu, v - cv
                x, y = du * math.cos(th) + dv * math.sin(th), -du * math.sin(th) + dv * math.cos(th)
                d = math.hypot(x / a, y / c)
                if d < 1:
                    k = 1 / max(d, 0.05)
                    x, y = x * k, y * k
                    return (cu + x * math.cos(th) - y * math.sin(th), cv + x * math.sin(th) + y * math.cos(th))
            return None

        grid, inside = [], []
        for j in range(NV + 1):
            v = -1 + 2 * j / NV
            v = max(-0.985, min(0.985, v))
            row, ins = [], []
            for i in range(NU + 1):
                u = (-1 + 2 * i / NU) * halfw(v)
                s = inhole(u, v)
                ins.append(s is not None)
                row.append(s or (u, v))
            grid.append(row)
            inside.append(ins)
        bm = q.mesh["Ivory"]
        place = lambda u, v, dz=0: Vector((u * hw, v * hh, depth(u, v) + dz))
        front = [[bm.verts.new(place(*g)) for g in row] for row in grid]
        back = [[bm.verts.new(place(*g, -0.16)) for g in row] for row in grid]
        kept = set()
        for j in range(NV):
            for i in range(NU):
                c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                if all(inside[a][b_] for a, b_ in c):
                    continue
                bm.faces.new([front[a][b_] for a, b_ in c])
                bm.faces.new([back[a][b_] for a, b_ in reversed(c)])
                kept.add((j, i))
        for j, i in kept:
            for (a, b_), (c, d), nb in (
                ((j, i), (j, i + 1), (j - 1, i)),
                ((j, i + 1), (j + 1, i + 1), (j, i + 1)),
                ((j + 1, i + 1), (j + 1, i), (j + 1, i)),
                ((j + 1, i), (j, i), (j, i - 1)),
            ):
                if nb not in kept:
                    bm.faces.new([front[a][b_], back[a][b_], back[c][d], front[c][d]])
        # gilded lids and lips, a diadem across the brow, inlay that curls over the cheeks
        for n_, (cu, cv, a, c, th) in enumerate(holes):
            L = []
            for k in range(29):
                w = TAU * k / 28
                x, y = math.cos(w) * a * 1.04, math.sin(w) * c * 1.05
                u, v = cu + x * math.cos(th) - y * math.sin(th), cv + x * math.sin(th) + y * math.cos(th)
                L.append(place(u, v, 0.02))
            pipe(q, "Accent" if n_ == 2 else "Hardware", L, 0.045 if c < 0.1 else 0.055, 8, 2)
        edge = [place(math.sin(TAU * k / 48) * halfw(0.985 * math.cos(TAU * k / 48)) * 0.995, 0.985 * math.cos(TAU * k / 48), -0.05) for k in range(49)]
        pipe(q, "Primary", edge, 0.1, 8, 2)
        for dv, r_ in ((0.6, 0.065), (0.73, 0.04)):
            pipe(q, "Accent", [place(u * halfw(dv), dv + 0.06 * abs(u), 0.04) for u in (-0.98, -0.66, -0.33, 0, 0.33, 0.66, 0.98)], r_, 6, 4)
        q.slab("Accent", frame(place(0, 0.665, 0.02), X, Y), [(0, -0.17), (0.11, 0), (0, 0.17), (-0.11, 0)], 0.09, 0.03)
        for s_ in (1, -1):
            L = [place(s_ * u, v, 0.012) for u, v in ((0.86, 0.14), (0.62, -0.12), (0.5, -0.3), (0.52, -0.45), (0.64, -0.46), (0.67, -0.37), (0.61, -0.33))]
            pipe(q, "Accent", L, lambda t: 0.035 * (1 - t) + 0.012, 5, 4)
            pipe(
                q,
                "Secondary",
                [place(s_ * u, v, 0.012) for u, v in ((0.2, 0.47), (0.42, 0.53), (0.66, 0.47), (0.8, 0.34))],
                lambda t: 0.045 * math.sin(math.pi * t) + 0.008,
                5,
                4,
            )
        u, v = rr.uniform(-0.45, 0.45), 0.95
        L = [place(u * halfw(v), v, 0.015)]
        while v > -0.2:
            v -= 0.1
            u += rr.uniform(-0.09, 0.09)
            L.append(place(u * halfw(v), v, 0.015))
        pipe(q, "Hardware", L, lambda t: 0.022 * (1 - t) + 0.005, 5, 1)
        # a hood of black blades that sweeps back from the brow
        for k in (-2, -1, 0, 1, 2):
            L = [
                place(k * 0.24, 0.9 - 0.05 * abs(k), -0.1),
                Vector((k * hw * 0.46, hh * (1.1 - 0.07 * abs(k)), -0.18)),
                Vector((k * hw * 0.66, hh * (1.14 - 0.12 * abs(k)), -0.95)),
            ]
            q.horn("Primary", L, [0.24, 0.17, 0.012], 4, 0.45, X)
            q.horn("Accent", [v_ + Vector((0, 0.05, 0.09)) for v_ in L], [0.03, 0.04, 0.01], 5)
        q.slab(
            "Hardware",
            frame((0, 0, -0.02), X, Y),
            [(math.cos(TAU * k / 20) * hw * 0.66, math.sin(TAU * k / 20) * hh * 0.74 - 0.05) for k in range(20)],
            0.1,
            0.03,
        )
        gl = q.mesh["Foam"]
        for cu, cv, ru, rv in ((0, -0.47, 0.1, 0.1),):
            vs = [gl.verts.new((cu * hw + math.cos(TAU * k / 16) * ru * hw, cv * hh + math.sin(TAU * k / 16) * rv * hh, 0.1)) for k in range(16)]
            gl.faces.new(vs)
        # the back of the head: bone ridges around the throat socket
        for k in range(7):
            w = TAU * k / 7 + 0.2
            q.horn(
                "Primary",
                [(math.cos(w) * hw * 0.72, math.sin(w) * hh * 0.72, 0.05), (math.cos(w) * hw * 0.5, math.sin(w) * hh * 0.5, -0.42), (0, 0, -0.62)],
                [0.13, 0.2, 0.3],
                6,
            )
        spun(q, "Hardware", (0, 0, -0.45), (0, 0, -0.95), [(0, 0.42), (0.3, 0.52), (0.75, 0.52), (1, 0.42)], 24)
        tube(
            q,
            "Accent",
            [(-0.82, 0.5), (-0.82, 0.6), (-0.66, 0.6), (-0.66, 0.5)],
            24,
            frame((0, 0, 0), X, Z) if False else Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Identity(4),
        )

    # the choir: three over, three under, all turned towards the side that players see. Chins point at the cage that feeds them
    masks, mouths = [], []
    for i, (ang, size, bar) in enumerate(((43, 1.0, 30), (94, 1.08, 90), (146, 0.98, 150), (-43, 1.0, -30), (-94, 1.08, -90), (-146, 0.98, -150))):
        a = D(ang)
        radial = Vector((0, math.cos(a), math.sin(a)))
        c = H + radial * 4.55 + Vector((1.0, 0, 0))
        n = Vector((1.0, radial.y * 0.34, radial.z * 0.34)).normalized()
        up = (radial - n * radial.dot(n)).normalized()
        right = up.cross(n)
        M = frame(c, right, up)
        q = b.node(f"mask{i}", c, None, 0)
        q2 = q
        with q.placed(M.to_quaternion().to_matrix().to_4x4() @ Matrix.Diagonal((size * 1.1, size * 1.1, size * 1.1, 1))):
            mask(q, (0, 1, 2, 2, 0, 1)[i], 1.22, 1.55)
        neck = c - n * 0.85 * size
        root = on(D(bar), 1.25, -1.5)
        mid = (neck + root) * 0.5 - Vector((0.5, 0, 0)) + radial * 0.55
        pts = [neck, neck - n * 0.8, mid, root + Vector((0, -1.0, 0)) + rad(D(bar))[0] * 0.55, root]
        P_ = pipe(p, "Hardware", pts, lambda t: 0.34 * (1 + 0.14 * (int(t * 34) % 2)) * (1 - 0.18 * t), 12, 6)
        for k in range(3, len(P_) - 3, 7):
            d = (P_[k + 1] - P_[k - 1]).normalized()
            spun(p, "Accent" if k % 14 == 3 else "Detail", P_[k] - d * 0.09, P_[k] + d * 0.09, ring(0.3, 0.46, 0.18, 0.04), 16)
        masks.append([round(v, 3) for v in n])
        mouths.append([round(v, 3) for v in (c + n * 0.55 * size - up * 0.82 * size)])
    b.spots["masks"] = masks
    b.spots["mouths"] = mouths
    b.spots["hub"] = [0, -5.0, 0]

    # ---- the heart of it
    core = b.node("core", H, None, 0)
    core.ball("Glow", (0, 0, 0), 2.1, 56)
    for name, tilt_ in (("loopA", 0.5), ("loopB", -0.6)):
        q = b.node(name, H, None, 0.02)
        f = along((0, 0, -0.12), (0, 0, 0.12))
        arc(q, "Accent", Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(tilt_, 4, "X"), 2.32, 2.46, 0, TAU, -0.07, 0.07, 0.03, 64)

    b.shine = dict(
        Primary=(0.75, 0.3),
        Secondary=(0.4, 0.4),
        Accent=(0.9, 0.28),
        Detail=(0.85, 0.35),
        Hardware=(0.55, 0.45),
        Ivory=(0.1, 0.42),
        Gold=(0.9, 0.25),
        Copper=(0.9, 0.3),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    fit = b._fit

    def press(objects):
        free = [o for o in objects if re.sub(r"\.\d+$", "", o.name) in LOOSE_MESHES]
        fit([o for o in objects if o not in free])
        for o in free:
            o.data.transform(Matrix.Diagonal((*b.squeezed, 1)))

    b._fit = press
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
