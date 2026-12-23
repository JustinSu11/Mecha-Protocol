"""ForbiddenCannon

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#2a2023",
    "Secondary": "#6e241a",
    "Accent": "#d9a548",
    "Hardware": "#100d0e",
    "Detail": "#8d7364",
    "Red": "#a3301c",
    "Copper": "#c26b34",
    "Gold": "#f0bd55",
    "Rock": "#3a1a14",
    "Ivory": "#ffffff",
}
MESHES = {
    "Detail.HaloA": [("float*", ("Accent", "Primary", "Rock", "Secondary"))],
    "Detail.HaloB": [("rubble", ("Red", "Rock"))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Accent", "Gold", "Red"))],
    "Primary": [("*", ("Hardware", "Primary"))],
    "Secondary": [("*", ("Detail", "Rock", "Secondary", "Copper", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad93ad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "crown0": ((0.148, -1.001, 0.061), (0.0, -0.0, 0.0)),
    "crown1": ((0.046, -0.5, 0.111), (0.0, -0.0, 0.0)),
    "crown2": ((-0.061, -1.001, 0.148), (0.0, -0.0, 0.0)),
    "crown3": ((-0.111, -0.5, 0.046), (0.0, -0.0, 0.0)),
    "crown4": ((-0.148, -1.001, -0.061), (0.0, -0.0, 0.0)),
    "crown5": ((-0.046, -0.5, -0.111), (0.0, -0.0, 0.0)),
    "crown6": ((0.061, -1.001, -0.148), (0.0, -0.0, 0.0)),
    "crown7": ((0.111, -0.5, -0.046), (0.0, -0.0, 0.0)),
    "leaf0": ((2.333, 10.6, 2.987), (0.0, -0.0, 0.0)),
    "leaf1": ((-2.383, 10.6, 3.05), (0.0, -0.0, 0.0)),
    "leaf2": ((-2.33, 10.6, -2.983), (0.0, -0.0, 0.0)),
    "leaf3": ((2.284, 10.6, -2.924), (0.0, -0.0, 0.0)),
    "float0": ((0.0, -7.0, 7.7), (0.0, -0.0, 0.0)),
    "float1": ((0.0, -7.0, -7.87), (0.0, -0.0, -0.0589)),
    "float2": ((0.182, -1.522, 5.108), (0.001, 0.0465, 0.0435)),
    "float3": ((0.028, -12.486, 5.116), (0.0, -0.0072, 0.0067)),
    "float4": ((-0.151, -12.686, -5.302), (0.0007, 0.0387, 0.0361)),
    "float5": ((-0.192, -1.452, -5.174), (-0.0011, -0.0491, 0.0458)),
    "crust0": ((-0.231, -6.96, 0.112), (0.3046, -0.1719, -0.0537)),
    "crust1": ((-0.121, -7.307, -0.106), (0.3046, -0.1719, -0.0537)),
    "crust2": ((0.076, -6.864, -0.076), (0.3046, -0.1719, -0.0537)),
    "crust3": ((-0.097, -7.054, 0.237), (0.3046, -0.1719, -0.0537)),
    "crust4": ((-0.054, -6.767, 0.25), (0.3046, -0.1719, -0.0537)),
    "crust5": ((0.034, -6.995, -0.169), (0.3046, -0.1719, -0.0537)),
    "crust6": ((0.242, -6.902, 0.033), (0.3046, -0.1719, -0.0537)),
    "crust7": ((0.262, -7.196, 0.109), (0.3046, -0.1719, -0.0537)),
    "crust8": ((-0.128, -7.108, 0.034), (0.3046, -0.1719, -0.0537)),
    "crust9": ((-0.069, -6.857, -0.212), (0.3046, -0.1719, -0.0537)),
    "crust10": ((-0.303, -6.922, -0.142), (0.3046, -0.1719, -0.0537)),
    "crust11": ((0.139, -7.047, -0.087), (0.3046, -0.1719, -0.0537)),
    "crust12": ((0.136, -6.965, 0.227), (0.3046, -0.1719, -0.0537)),
    "crust13": ((0.126, -7.3, -0.107), (0.3046, -0.1719, -0.0537)),
    "crust14": ((-0.061, -7.075, -0.139), (0.3046, -0.1719, -0.0537)),
    "moon": ((1.118, -11.431, 4.51), (0.0, -0.0, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (5.0, 20.008, 6.357)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The heart of the world is blue-white. It fades up the broken walls of the crust, so the seams are soft. The rest is fire.
    r = np.sqrt(points[:, 0] ** 2 + (points[:, 1] + 7) ** 2 + points[:, 2] ** 2)
    up = between(3.95, 4.4, r)[:, None]
    deep = between(0.25, 0.75, grain(points, 0.55))[:, None]
    soft = (0.42 + 0.58 * between(0.3, 0.62, grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4))[:, None]
    heart = ((0.16, 0.66, 1) + deep * (0.8, 0.34, 0)) / soft * (0.75 + 0.25 * deep) * (1 - up) + np.array((0.85, 0.16, 0.02)) * up
    base = base * np.where((r < 4.7)[:, None], heart, (1, 0.35, 0.06))
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}

# These stand past the block, at the preview's distance and size. They are not pressed into it.
LOOSE_NODES = ("float0", "float1", "float2", "float3", "float4", "float5", "rubble")
LOOSE_MESHES = ("Detail.HaloA", "Detail.HaloB")
STICKS_OUT = (2.5, 0, 3.8)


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
    F = FLAT
    X_ = lambda v: Vector((v, 0, 0))
    from mathutils import noise as N_

    # World-Breaker. A small dying planet is the powder charge: the breech is a cradle around it, and the barrel drinks its blue-white core
    b = Remake("ForbiddenCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    C = Vector((0, -7.0, 0))
    Y3 = Vector((0, 1, 0))
    I4 = Matrix.Identity(4)

    def rad(a):
        return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))  # a: around the barrel, 0 = +x, 90 = up

    def onbarrel(a, r, y):
        return rad(a)[0] * r + Vector((0, y, 0))

    def plate_on(q, ch, a, r, y, w, L, d, cut=0.12, ch2=None):
        """A plate lying on a cylinder of radius r, its outside facing away from the axis."""
        e, t = rad(a)
        f = face(e * r + Vector((0, y, 0)), t, Y3, e)
        q.slab(ch, f, box(-w / 2, -L / 2, w / 2, L / 2, cut), d, min(0.1, d * 0.4))
        return f

    def trimmed(q, a, r, y, w, L, d, bolts=True):
        f = plate_on(q, "Primary", a, r, y, w, L, d, min(w, L) * 0.2)
        q.band("Accent", f, box(-w / 2, -L / 2, w / 2, L / 2, min(w, L) * 0.2), 0.08, 0.2, d, 0.08)
        if bolts:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    q.bolt(f, sx * (w / 2 - 0.38), sy * (L / 2 - 0.38), d, 0.13, "Detail")
        return f

    # ---- the bearing on the mech's side, and the trunnion block where the barrel begins
    lug(p, (-6, 1.6, 0), (-3.4, 1.6, 0), 3.1)
    spun(p, "Hardware", (-3.6, 1.6, 0), (-2.4, 1.6, 0), [(0, 2.5), (1, 3.0)], 32)
    tube(p, "Hardware", [(-2.6, 1.6), (-2.6, 3.0), (-2.1, 3.4), (-1.5, 3.4), (-1.3, 2.9), (4.3, 2.9), (4.6, 3.3), (5.4, 3.3), (5.4, 1.9)], 40)
    hoop(p, "Accent", -2.4, -2.0, 3.0, 3.56, 0.1)
    hoop(p, "Accent", 4.7, 5.05, 3.0, 3.44, 0.08)
    boltring(p, (0, 5.42, 0), Z, X, 2.75, 16, 0.17)
    for a in (90, 270):
        a = math.radians(a)
        e, t = rad(a)
        for u, w_ in ((0, 0.48), (0.52, 1)):
            shell(
                p,
                "Primary",
                [e * 3.0 + Vector((0, -1.6, 0)), e * 3.75 + Vector((0, 0.9, 0)), e * 3.5 + Vector((0, 4.4, 0))],
                [(1.5, 0.6), (2.1, 0.9), (1.6, 0.6)],
                e,
                u,
                w_,
                t,
                SQUARE,
            )
        shell(
            p,
            "Accent",
            [e * 3.9 + Vector((0, 0.6, 0)), e * 4.15 + Vector((0, 1.0, 0)), e * 4.05 + Vector((0, 1.4, 0))],
            [(1.5, 0.6), (1.6, 0.65)],
            e,
            0,
            1,
            t,
            SQUARE,
        )
        for s in (1, -1):
            f = face(e * 4.55 + Vector((s * 0.8 * (1), 3.0, 0)), t, Y3, e)
            p.slab("Hardware", f, box(-0.34, -0.75, 0.34, 0.75, 0.14), 0.16, 0.04)
            [p.slab("Detail", f @ Matrix.Translation((0, -0.5 + 0.34 * k, 0.14)), box(-0.3, -0.07, 0.3, 0.07, 0.03), 0.1, 0.02) for k in range(4)]
    # +x cheek: the face that players see, with a charge gauge, a hatch, vents and coolant pipes
    for a0, y, w, L in ((0, 1.6, 3.0, 4.2),):
        f = trimmed(p, 0, 2.75, y, w, L, 0.7)
        gauge(p, face((3.62, 0.55, 0.35), Y3, Z, X), 0.72, "Gold", "Ivory", 0.9)
        q_ = face((3.5, 2.55, -0.1), Z, Y3 * -1, X)
        vent_f = face((3.45, 2.6, 0), Y3, Z, X)
        p.slab("Hardware", vent_f, box(-0.9, -1.1, 0.9, 1.1, 0.2), 0.14, 0.04)
        for k in range(5):
            p.slab("Detail", vent_f @ Matrix.Translation((-0.72 + 0.36 * k, 0, 0.1)), box(-0.08, -0.92, 0.08, 0.92, 0.03), 0.16, 0.03)
        stripes(p, face((3.47, 0.7, -1.05), Y3, Z, X), 1.7, 0.5, 5, "Gold")
        label(p, face((3.47, 0.7, 1.45), Y3, Z, X), 1.6, 0.65, "Copper", 3, 7)
    for s in (1, -1):
        braid(p, [(3.0, -1.9, s * 1.9), (3.9, -0.6, s * 2.55), (3.95, 2.0, s * 2.6), (3.2, 4.6, s * 2.3), (2.4, 5.8, s * 2.0)], 0.22, "Gold", "Copper")
        pipe(p, "Red", [(2.6, -2.2, s * 2.4), (3.3, -1.0, s * 3.2), (2.8, 1.6, s * 3.55), (2.0, 4.0, s * 3.2), (1.6, 5.6, s * 2.8)], 0.18, 8, 5)
        for y in (-0.6, 2.0):
            spun(p, "Hardware", (3.85, y, s * 2.55), (3.85, y + 0.5, s * 2.57), [(0, 0.36), (0.2, 0.42), (0.8, 0.42), (1, 0.36)], 14)

    # ---- four recoil cylinders, two over and two under
    for s in (1, -1):
        for sx in (1, -1):
            o = Vector((sx * 1.75, 0, s * 3.55))
            spun(p, "Hardware", o + Vector((0, 3.4, 0)), o + Vector((0, 8.6, 0)), [(0, 0.45), (0.05, 0.72), (0.92, 0.72), (0.94, 0.84), (1, 0.8)], 28)
            for y in (3.9, 5.9, 7.7):
                spun(p, "Accent", o + Vector((0, y, 0)), o + Vector((0, y + 0.28, 0)), ring(0.55, 0.86, 0.28, 0.07), 28)
            spun(p, "Detail", o + Vector((0, 8.5, 0)), o + Vector((0, 11.6, 0)), [(0, 0.34), (0.9, 0.34), (0.92, 0.55), (1, 0.5)], 16)
            spun(p, "Gold", o + Vector((0, 8.55, 0)), o + Vector((0, 8.95, 0)), [(0, 0.5), (1, 0.46)], 20)

    # ---- the barrel: one heavy built-up gun, thick at the root, with the planet's light running in channels down it, and a great mouth
    tube(p, "Hardware", [(5.3, 1.7), (5.3, 3.0), (5.6, 3.2), (7.3, 3.2), (7.6, 2.9), (7.6, 1.7)], 48)
    hoop(p, "Accent", 5.75, 6.05, 2.9, 3.34, 0.07)
    hoop(p, "Primary", 6.2, 7.2, 2.9, 3.36, 0.2)
    boltring(p, (0, 7.62, 0), Z, X, 2.55, 14, 0.17)
    l = b.node("veins", (0, 0, 0), None, 0)
    tube(l, "Glow", [(7.5, 1.7), (7.5, 2.08), (11.0, 2.0), (11.0, 1.7)], 48)
    tube(l, "Glow", [(11.7, 1.65), (11.7, 1.86), (13.9, 1.8), (13.9, 1.65)], 48)

    def stave(q, a, y0, y1, r0, r1, w, th, ch):
        e, t = rad(a)
        rings = []
        for y, r, k in ((y0, r0 - 0.12, 0.8), (y0 + 0.25, r0, 1), ((y0 + y1) / 2, (r0 + r1) / 2 + 0.06, 0.92), (y1 - 0.25, r1, 1), (y1, r1 - 0.12, 0.8)):
            rings.append(
                [
                    tuple(e * rr + t * x + Vector((0, y, 0)))
                    for x, rr in (
                        (-w / 2 * k, r - th),
                        (w / 2 * k, r - th),
                        (w / 2 * k, r - 0.14),
                        (w / 2 * k - 0.16, r),
                        (-w / 2 * k + 0.16, r),
                        (-w / 2 * k, r - 0.14),
                    )
                ]
            )
        q.loft(ch, F, rings)

    for i in range(8):
        a = TAU * (i + 0.5) / 8
        stave(p, a, 7.5, 11.1, 2.6, 2.45, 1.45, 0.5, "Primary" if i % 2 else "Secondary")
        e, t = rad(a)
        pipe(p, "Accent", [onbarrel(a, 2.66, 7.9), onbarrel(a, 2.55, 10.7)], 0.09, 8, 1)
        for y in (8.2, 10.4):
            p.rivet(face(e * 2.62 + Vector((0, y, 0)), t, Y3, e), 0.42, 0, -0.03, 0.13, 0.08)
        stave(p, a, 11.6, 14.0, 2.3, 2.18, 1.22, 0.45, "Primary")
        plate_on(p, "Hardware", a, 2.22, 12.8, 0.5, 1.4, 0.18, 0.14)
        [plate_on(p, "Detail", a, 2.36, 12.35 + 0.45 * k, 0.4, 0.14, 0.1, 0.04) for k in range(3)]
    for y0, y1, r in ((11.0, 11.7, 2.95), (13.9, 14.5, 2.75)):
        tube(p, "Hardware", [(y0, 1.7), (y0, r - 0.2), (y0 + 0.15, r), (y1 - 0.15, r), (y1, r - 0.2), (y1, 1.7)], 48)
        hoop(p, "Accent", y0 + 0.22, y1 - 0.22, r - 0.2, r + 0.14, 0.05)
        boltring(p, (0, y1 + 0.02, 0), Z, X, r - 0.5, 12, 0.14)
    # the muzzle: a flared crown of eight broken blocks around a deep bore, fire far down inside
    tube(p, "Hardware", [(14.4, 1.6), (14.4, 2.5), (15.6, 2.7), (15.9, 2.3), (15.9, 1.6)], 48)
    tube(p, "Hardware", [(14.2, 1.55), (18.0, 1.95), (18.0, 2.4), (15.4, 2.3), (14.2, 1.9)], 48)
    l = b.node("throat", (0, 0, 0), None, 0)
    spun(l, "Glow", (0, 12.6, 0), (0, 12.8, 0), [(0, 1.62), (1, 1.62)], 40)
    tube(l, "Glow", [(12.8, 1.52), (12.8, 1.58), (15.2, 1.66), (15.2, 1.52)], 40)
    for y, r in ((15.9, 1.72), (17.0, 1.84)):
        tube(p, "Detail", [(y, r - 0.14), (y, r + 0.06), (y + 0.3, r + 0.08), (y + 0.3, r - 0.12)], 40)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        e, t = rad(a)
        q = b.node(f"crown{i}", (0, 0, 0), None, 0.05)
        w = TAU / 16 - 0.04
        rings = []
        for y, r0, r1, k in (
            (14.9, 2.35, 2.9, 0.72),
            (15.5, 2.4, 3.45, 0.9),
            (17.2, 2.35, 4.05 if i % 2 == 0 else 3.8, 1),
            (18.2, 2.2, 3.75, 0.95),
            (18.5, 2.2, 3.05, 0.7),
        ):
            rings.append([tuple(onbarrel(a + w * k * s, r, y)) for s, r in ((-1, r0), (1, r0), (1, r1 - 0.2), (0.6, r1), (-0.6, r1), (-1, r1 - 0.2))])
        q.loft("Primary", F, rings)
        q.horn(
            "Accent",
            [onbarrel(a, 3.0, 15.0), onbarrel(a, 3.5, 15.6), onbarrel(a, 4.08 if i % 2 == 0 else 3.84, 17.2), onbarrel(a, 3.8, 18.25)],
            [0.1, 0.14, 0.16, 0.1],
            6,
        )
        q.slab(
            "Secondary",
            face(onbarrel(a, 3.72 if i % 2 == 0 else 3.55, 16.5), t, Y3, e),
            [(-0.55, -0.6), (0.1, -0.85), (0.6, -0.3), (0.45, 0.7), (-0.2, 0.95), (-0.6, 0.3)],
            0.2,
            0.07,
        )
        if i % 2 == 0:
            q.horn("Accent", [onbarrel(a, 3.7, 16.8), onbarrel(a, 4.55, 17.6), onbarrel(a, 4.5, 19.0)], [0.42, 0.3, 0.02], 4, 0.6, t)
    # four long armor leaves that float over the barrel, black with a gold keel, scorched red underneath
    for i, a in enumerate((52, 128, 232, 308)):
        a = math.radians(a)
        e, t = rad(a)
        c = onbarrel(a, 3.55, 10.6)
        q = b.node(f"leaf{i}", c, None, 0.05)
        L = [Vector((0, -4.0, 0)) + e * 0.25, Vector((0, -1.2, 0)) + e * 0.3, Vector((0, 1.6, 0)), Vector((0, 3.9, 0)) - e * 0.25]
        shell(q, "Primary", L, [(0.75, 0.35), (1.3, 0.6), (1.15, 0.55), (0.3, 0.22)], e, 0, 1, t, KEEL)
        shell(q, "Secondary", [v - e * 0.2 for v in L], [(0.95, 0.2), (1.55, 0.32), (1.4, 0.3), (0.45, 0.15)], e, 0, 1, t, KEEL)
        q.horn("Accent", [L[0] + e * 0.68, L[1] + e * 0.95, L[2] + e * 0.9, L[3] + e * 0.42], [0.11, 0.14, 0.11, 0.03], 6)
        for s in (1, -1):
            q.horn(
                "Accent",
                [L[0] + e * 0.08 + t * s * 0.78, L[1] + e * 0.1 + t * s * 1.34, L[2] + e * 0.08 + t * s * 1.2, L[3] + e * 0.05 + t * s * 0.34],
                [0.05, 0.07, 0.07, 0.02],
                5,
            )
        for y in (-2.5, -0.2, 2.0):
            q.horn("Hardware", [Vector((0, y, 0)) - e * 0.1, Vector((0, y - 0.3, 0)) - e * 1.0], [0.3, 0.22], 8)

    # ---- the throat: the barrel opens backwards into a funnel that drinks the core
    tube(p, "Hardware", [(-3.1, 1.5), (-3.55, 2.5), (-3.3, 2.75), (-2.5, 2.4), (-2.5, 1.5)], 48)
    tube(p, "Accent", [(-3.62, 2.3), (-3.62, 2.72), (-3.36, 2.86), (-3.36, 2.3)], 48)
    l = b.node("gullet", (0, 0, 0), None, 0)
    spun(l, "Glow", (0, -3.0, 0), (0, -2.9, 0), [(0, 1.55), (1, 1.55)], 40)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        e, t = rad(a)
        p.horn("Hardware", [onbarrel(a, 2.5, -2.4), onbarrel(a, 3.5, -3.2), onbarrel(a, 3.3, -4.4)], [0.45, 0.34, 0.06], 6, 0.6, t)
        p.horn("Accent", [onbarrel(a, 2.75, -2.4), onbarrel(a, 3.82, -3.2), onbarrel(a, 3.55, -4.2)], [0.1, 0.11, 0.02], 5)

    # ---- the cradle: two great yokes over and under the planet, from the breech to the barrel
    def yoke(s):
        pts = [
            Vector((0, -2.0, s * 3.0)),
            Vector((0, -3.3, s * 4.7)),
            Vector((0, -5.2, s * 5.5)),
            Vector((0, -7.0, s * 5.72)),
            Vector((0, -8.8, s * 5.5)),
            Vector((0, -10.8, s * 4.7)),
            Vector((0, -12.6, s * 2.6)),
        ]
        for sx in (1, -1):
            L = [v + Vector((sx * 1.0, 0, 0)) for v in pts]
            p.horn("Hardware", L, [0.55, 0.5, 0.42, 0.38, 0.42, 0.5, 0.6], 8, 0.8, X)
            p.horn("Accent", [v + Vector((sx * 0.42, 0, 0)) + Vector((0, 0, s * 0.05)) for v in L[1:-1]], [0.1, 0.13, 0.1], 6)
        for y, z in ((-3.3, 4.7), (-5.0, 5.45), (-9.0, 5.45), (-10.8, 4.7)):
            d = Vector((0, y, 0)) - C
            d.z = s * z
            d = d.normalized()
            t = d.cross(X_(1)).normalized()
            f = face(Vector((0, y, s * z)) + d * 0.28, X, t, d)
            p.slab("Primary", f, box(-1.65, -0.62, 1.65, 0.62, 0.25), 0.42, 0.1)
            p.band("Accent", f, box(-1.65, -0.62, 1.65, 0.62, 0.25), 0.07, 0.18, 0.42, 0.07)
            for x in (-1.2, 1.2):
                p.bolt(f, x, 0, 0.42, 0.17, "Detail")
        for y in (-6.0, -8.0):  # teeth that grip the crust
            d = (Vector((0, y, s * 5.6)) - C).normalized()
            p.horn("Detail", [C + d * 5.55, C + d * 4.85], [0.34, 0.04], 4, 0.7, X)
        l = b.node(f"rail{'A' if s > 0 else 'B'}", (0, 0, 0), None, 0)
        pipe(l, "Glow", [v + d * 0 for v, d in zip(pts, pts)], 0.2, 8, 6)

    yoke(1)
    yoke(-1)

    # ---- the breech: a great screw block behind the planet, with its threads cut away in steps, and a lever
    tube(p, "Hardware", [(-13.6, 1.2), (-13.6, 2.6), (-13.1, 3.1), (-12.3, 3.1), (-11.7, 2.4), (-11.7, 1.2)], 48)
    hoop(p, "Accent", -13.0, -12.6, 2.8, 3.26, 0.1)
    l = b.node("furnace", (0, 0, 0), None, 0)
    spun(l, "Glow", (0, -11.65, 0), (0, -11.55, 0), [(0, 1.3), (1, 1.3)], 36)
    for i in range(6):
        a = TAU * i / 6
        p.horn("Hardware", [onbarrel(a, 1.9, -12.0), onbarrel(a, 2.5, -11.2), onbarrel(a, 2.0, -10.6)], [0.3, 0.24, 0.03], 6)
    q = b.node("screw", (0, 0, 0), None, 0.05)
    spun(q, "Hardware", (0, -17.0, 0), (0, -13.4, 0), [(0, 1.1), (0.08, 1.7), (0.3, 1.75), (0.34, 1.9), (1, 1.9)], 40)
    for i in range(9):
        a = TAU * i / 9
        r = (2.55, 2.35, 2.15)[i % 3]
        for k in range(4):
            arc(q, "Detail", along((0, -15.9 + 0.5 * k, 0), (0, -14.9 + 0.5 * k, 0)), 1.8, r, a, a + TAU / 9 - 0.07, 0, 0.3, 0.06, 4)
    hoop(q, "Accent", -16.3, -15.95, 1.7, 2.66, 0.09)
    spun(q, "Gold", (0, -18.0, 0), (0, -16.9, 0), [(0, 0.35), (0.3, 0.9), (0.7, 1.0), (1, 1.35)], 32)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        e, t = rad(a)
        q.horn("Detail", [onbarrel(a, 0.8, -17.3), onbarrel(a, 2.6, -17.6), onbarrel(a, 3.1, -17.0)], [0.24, 0.2, 0.14], 8)
        q.ball("Accent", onbarrel(a, 3.12, -16.95), 0.38, 14)
    for a in (45, 135, 225, 315):
        a = math.radians(a)
        e, t = rad(a)
        shell(
            p,
            "Primary",
            [onbarrel(a, 3.0, -15.6), onbarrel(a, 3.55, -13.4), onbarrel(a, 3.4, -11.2)],
            [(0.5, 0.35), (1.25, 0.65), (0.8, 0.45)],
            e,
            0,
            1,
            t,
            KEEL,
        )
        p.horn("Accent", [onbarrel(a, 3.55, -15.4), onbarrel(a, 4.2, -13.4), onbarrel(a, 3.95, -11.4)], [0.08, 0.13, 0.08], 5)
        p.horn("Accent", [onbarrel(a, 3.3, -14.6), onbarrel(a, 4.2, -16.0), onbarrel(a, 4.3, -17.9)], [0.34, 0.22, 0.02], 4, 0.6, t)

    for s in (1, -1):
        p.horn("Primary", [Vector((0, -14.0, s * 2.9)), Vector((0, -16.4, s * 4.6)), Vector((0, -20.0, s * 5.4))], [0.75, 0.5, 0.04], 4, 0.55, X)
        p.horn("Accent", [Vector((0, -13.8, s * 3.5)), Vector((0, -16.4, s * 5.12)), Vector((0, -20.0, s * 5.45))], [0.1, 0.12, 0.02], 6)
        p.horn("Secondary", [Vector((0, -15.0, s * 3.2)), Vector((0, -16.8, s * 3.9)), Vector((0, -18.8, s * 3.7))], [0.45, 0.28, 0.03], 4, 0.55, X)

    # ---- broken continent armor that floats outside the yokes: black slabs with gold edges, raw red rock underneath
    def slabfloat(name, ang, r, span, wx, seed, spike):
        """ang: in the side plane, 90 = over the planet. A thick curved slab."""
        rr = random.Random(seed)
        a = math.radians(ang)
        d = Vector((0, math.cos(a), math.sin(a)))
        q = b.node(name, C + d * r, None, 0.05)

        def at(u, x, h):
            aa = a + math.radians(span) * (u - 0.5)
            return Vector((x, math.cos(aa) * (r + h), math.sin(aa) * (r + h))) - d * r

        for x0, x1, ch, h0, h1 in ((-wx, -0.14, "Primary", 0, 1.05), (0.14, wx, "Primary", 0, 1.05)):
            rings = []
            for k in range(8):
                u = k / 7
                e = 0.55 if k in (0, 7) else 1.0
                m, hw = (x0 + x1) / 2, (x1 - x0) / 2 * e
                rings.append([tuple(at(u, m + s * hw, h)) for s, h in ((-1, h0 + 0.1), (1, h0 + 0.1), (1, h1 - 0.2), (0.75, h1), (-0.75, h1), (-1, h1 - 0.2))])
            q.loft(ch, F, rings)
        for x in (-wx, wx):
            q.horn("Accent", [at(u, x, 0.86) for u in (0.04, 0.3, 0.5, 0.7, 0.96)], [0.09, 0.14, 0.15, 0.14, 0.09], 6)
        for x in (-wx, wx):
            q.horn("Secondary", [at(u, x * 1.02, 0.42) for u in (0.08, 0.5, 0.92)], [0.2, 0.28, 0.2], 6)
        for k in range(11):  # raw rock that hangs under it
            u, x = 0.1 + 0.8 * (k + rr.random() * 0.5) / 11, rr.uniform(-0.7, 0.7) * wx
            o = at(u, x, -0.05)
            for v in bmesh.ops.create_icosphere(q.mesh["Rock"], subdivisions=1, radius=1)["verts"]:
                n = v.co.normalized()
                v.co = o + n * rr.uniform(0.45, 1.05)
        for u in (0.3, 0.7):
            q.slab(
                "Secondary",
                face(
                    at(u, 0, 1.03) + Vector((wx * 0.52 * (1 if u < 0.5 else -1), 0, 0)),
                    X,
                    (at(u + 0.05, 0, 0) - at(u - 0.05, 0, 0)).normalized(),
                    at(u, 0, 1) - at(u, 0, 0),
                ),
                [(-0.6, -0.5), (0.2, -0.75), (0.65, 0.1), (0.1, 0.7), (-0.5, 0.45)],
                0.18,
                0.06,
            )
        for sx in (-1, 1):
            q.horn(
                "Accent",
                [at(0.5, sx * wx * 0.5, 0.95), at(0.5 + spike * 0.38, sx * wx * 0.66, 1.75), at(0.5 + spike * 1.0, sx * wx * 0.7, 1.55)],
                [0.36, 0.22, 0.02],
                4,
                0.6,
                X,
            )

    slabfloat("float0", 90, 7.55, 40, 2.6, 1, 1)
    slabfloat("float1", 270, 7.55, 40, 2.6, 2, -1)
    slabfloat("float2", 43, 7.45, 25, 1.9, 3, 1)
    slabfloat("float3", 137, 7.45, 25, 1.9, 4, -1)
    slabfloat("float4", 223, 7.45, 25, 1.9, 5, 1)
    slabfloat("float5", 317, 7.45, 25, 1.9, 6, -1)

    # ---- the ring of rubble that the world has lost, tilted, as the preview has it. The effect turns it.
    q, dice = b.node("rubble", C, None, 0), random.Random(31)
    lean = Matrix.Rotation(-0.36, 3, "X") @ Matrix.Rotation(-0.52, 3, "Z")
    for i in range(64):
        big = i % 6 == 0
        r, a = dice.uniform(7.6, 8.4) if big else dice.uniform(6.8, 9.2), TAU * i / 64 + dice.uniform(0, 0.2)
        s = lean @ Vector((math.cos(a) * r, dice.uniform(-0.5, 0.5), math.sin(a) * r))
        at, size = Vector((s.x, -s.z, s.y)), dice.uniform(0.7, 1.0) if big else dice.uniform(0.34, 0.54)
        for v in bmesh.ops.create_icosphere(q.mesh[("Red", "Rock", "Red")[dice.randrange(3)]], subdivisions=2, radius=1)["verts"]:
            v.co = at + v.co * size * dice.uniform(0.75, 1.2)
    core = b.node("core", C, None, 0)
    core.ball("Glow", (0, 0, 0), 3.55, 64)
    rr = random.Random(11)
    K = 17
    seeds = []
    while len(seeds) < K:
        v = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
        if all(v.angle(s) > 0.62 for s in seeds):
            seeds.append(v)
        elif rr.random() < 0.02:
            seeds.append(v)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    bm.verts.ensure_lookup_table()

    def nz(v, k, o=0.0):
        return N_.noise(Vector(v) * k + Vector((o, o * 1.7, o * 0.3)))

    def owner(d):
        w = d + Vector((nz(d, 2.6, 1), nz(d, 2.6, 5), nz(d, 2.6, 9))) * 0.22
        return max(range(K), key=lambda i: w.normalized().dot(seeds[i]))

    own = [owner(f.calc_center_median().normalized()) for f in bm.faces]
    gone = {3, 9}
    dirs = []

    def surf(d):
        h = nz(d, 1.6, 3) * 0.34 + abs(nz(d, 3.8, 7)) * 0.42 + nz(d, 9, 2) * 0.09
        for cr, size in zip(craters, sizes):
            x = d.angle(cr) / size
            if x < 1:
                h -= 0.22 * (1 - x * x)
            elif x < 1.3:
                h += 0.14 * (1 - abs(x - 1.15) / 0.15) if abs(x - 1.15) < 0.15 else 0
        return 4.2 + h

    craters = [Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized() for _ in range(16)]
    sizes = [rr.uniform(0.12, 0.3) for _ in craters]
    n = 0
    for k in range(K):
        faces = [f for f, o in zip(bm.faces, own) if o == k]
        if k in gone or len(faces) < 30:
            continue
        mid = sum((f.calc_center_median() for f in faces), Vector()).normalized()
        q = b.node(f"crust{n}", C, None, 0)
        n += 1
        dirs.append([round(v, 3) for v in mid])
        vs = {v for f in faces for v in f.verts}
        ring_ = {}
        for f in faces:
            for e_ in f.edges:
                if sum(1 for o in e_.link_faces if own[o.index] == k) == 1:
                    for a_, b_ in (e_.verts, tuple(e_.verts)[::-1]):
                        ring_.setdefault(a_, set()).add(b_)
        at_ = {v: v.co.normalized() for v in vs}
        for _ in range(5):
            at_.update({v: (at_[v] * 2 + sum((at_[o] for o in nb), Vector())).normalized() for v, nb in ring_.items()})

        def put(v, r):
            return mid.lerp(at_[v], 0.835).normalized() * r

        top = {v: q.mesh["Rock"].verts.new(put(v, surf(at_[v]))) for v in vs}
        low = {v: q.mesh["Primary"].verts.new(put(v, 3.82)) for v in vs}
        for f in faces:
            q.mesh["Rock"].faces.new([top[v] for v in f.verts])
            q.mesh["Primary"].faces.new([low[v] for v in reversed(f.verts)])
            for lp in f.loops:
                if sum(1 for o in lp.edge.link_faces if own[o.index] == k) == 1:
                    a_, b_ = lp.vert, lp.link_loop_next.vert
                    G = q.mesh["Glow"]
                    ha, hb = surf(at_[a_]), surf(at_[b_])
                    G.faces.new([G.verts.new(put(b_, hb - 0.02)), G.verts.new(put(a_, ha - 0.02)), G.verts.new(put(a_, 3.82)), G.verts.new(put(b_, 3.82))])
        dice = random.Random(40 + k)
        for _ in range(3):
            v, way = dice.choice(list(vs)), []
            for _ in range(7):
                way.append(put(v, surf(at_[v]) + 0.03))
                v = dice.choice(sorted((e.other_vert(v) for e in v.link_edges if e.other_vert(v) in top), key=lambda o: o.index))
            pipe(q, "Glow", way, lambda t: 0.02 + 0.06 * math.sin(math.pi * t), 5, 1)
    bm.free()
    b.spots["crust"] = dirs
    b.spots["hub"] = [0, -7, 0]

    # ---- the moon: cratered and grey, with one scar of fire
    q = b.node("moon", C + Vector((0, 0, 8.0)), None, 0)
    mc = [Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized() for _ in range(14)]
    for v in bmesh.ops.create_icosphere(q.mesh["Detail"], subdivisions=4, radius=1)["verts"]:
        d = v.co.normalized()
        h = 1 + 0.09 * nz(d, 2.5, 4)
        for c_ in mc:
            x = d.angle(c_) / 0.42
            if x < 1:
                h -= 0.11 * (1 - x * x)
            elif x < 1.25:
                h += 0.035
        v.co = d * 1.45 * h
    for a_, c_ in (("Glow", (0, 0, 0)),):
        pipe(
            q,
            "Glow",
            [Vector((math.cos(u) * 0.9, math.sin(u) * 0.9, 0.5 * math.sin(u * 2.3))).normalized() * 1.44 for u in (0, 0.35, 0.7, 1.0, 1.4, 1.9)],
            0.05,
            6,
            3,
        )

    b.shine = dict(
        Primary=(0.72, 0.34),
        Secondary=(0.35, 0.55),
        Accent=(0.9, 0.28),
        Detail=(0.8, 0.42),
        Hardware=(0.6, 0.5),
        Gold=(0.9, 0.24),
        Copper=(0.9, 0.3),
        Red=(0.35, 0.4),
        Rock=(0.15, 0.85),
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
