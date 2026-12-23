"""Siege blade, "Gate Cutter": a row of cutting torches behind a tungsten edge, fed by two gas bottles through a mixing furnace

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Siege"
PAINTS = {
    "Primary": "#e8a615",
    "Secondary": "#3a3a42",
    "Hardware": "#16171a",
    "Detail": "#c9ced3",
    "Copper": "#d5763a",
    "Red": "#c32a1d",
    "Gold": "#e3b044",
    "Ivory": "#e9e3cd",
    "Accent": "#ffffff",
}
MESHES = {
    "Detail.HaloA": [("wheel", ("Gold", "Hardware", "Red"))],
    "Glow": [("*", ("Glow",))],
    "Secondary": [("*", ("Hardware", "Ivory", "Secondary", "Copper"))],
    "Hardware": [("*", ("Gold", "Red"))],
    "Primary": [("*", ("Accent", "Primary"))],
    "Detail": [("*", ("Detail",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"lip": ((0.0, -0.005, 0.067), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.094, 22.009, 6.001)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    hue_ = np.array([(0.2, 0.105, 0.1), (0.42, 0.13, 0.105), (0.72, 0.22, 0.11), (1, 0.45, 0.15), (1, 0.75, 0.5)])
    pick_ = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(hue_)), hue_[:, i]) for i in range(3)], 1)
    x, y, z = points.T
    # The steel is hottest right under each torch. The furnace behind the porthole swirls blue.
    torch = abs(np.mod(y + 4.2 + 2.0, 4.0) - 2.0)
    heat = 0.3 + 0.7 * np.exp(-torch * torch * 0.9)
    base = pick_(np.clip(np.where(z < -3.9, heat * 0.5 + 0.45, heat), 0, 1))
    out, turn = np.hypot(y + 13.4, z), np.arctan2(z, y + 13.4)
    swirl = np.interp(out, [0, 0.6, 1.4, 2.0], [1.0, 0.82, 0.5, 0.22]) + 0.26 * np.sin(turn * 3 + out * 3.4)
    blue_ = np.array([(0.1, 0.16, 0.36), (0.12, 0.36, 0.9), (0.25, 0.65, 1), (0.6, 0.88, 1), (0.95, 1, 1)])
    blue = np.stack([np.interp(np.clip(swirl, 0, 1), np.linspace(0, 1, len(blue_)), blue_[:, i]) for i in range(3)], 1)
    base = np.where(((abs(x) > 1.15) & (y < -10.0) & (abs(z) < 2.2))[:, None], blue, base)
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
    b = Remake("SiegeBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def yz(y, z, x=0):
        return Vector((x, y, z))

    def plate(q, ch, pts, x0, x1, c=0.1):
        q.slab(ch, frame((x0, 0, 0), Y, Z), pts, x1 - x0, c, both=True)

    def sides(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def on(s, x, y, z):
        return frame((s * x, y, z), Y, Z) if s > 0 else frame((-x, y, z), (0, -1, 0), Z)

    def bolts(q, x, pts, r=0.2, ch="Detail"):
        for s in (1, -1):
            for y, z in pts:
                q.bolt(on(s, x, y, z), 0, 0, 0, r, ch)

    def edge(q, outer, inner, t, ch="Detail"):
        """A ground edge: thick at the inner line, a thin bright line at the outer."""
        q.loft(ch, F, [[(-t, i[0], i[1]), (-0.05, o[0], o[1]), (0.05, o[0], o[1]), (t, i[0], i[1])] for o, i in zip(outer, inner)])

    def rod(q, ch, a, b_, r, n=20):
        spun(q, ch, a, b_, [(0, r * 0.85), (0.02, r), (0.98, r), (1, r * 0.85)], n)

    def collar(q, ch, at, d, r, h, n=20):
        at, d = Vector(at), Vector(d)
        spun(q, ch, at - d * h / 2, at + d * h / 2, [(0, r * 0.86), (0.2, r), (0.8, r), (1, r * 0.86)], n)

    # ---- the mount
    lug(p, (0, -21.55, 0), (0, -19.7, 0), 1.95)
    p.slab("Hardware", frame((0, -18.8, 0), X, Z), box(-1.9, -5.2, 1.9, 5.2, 0.8), 0.9, 0.16, both=True)
    for x in (-1.3, 1.3):
        for z in (-4.4, -2.4, 0, 2.4, 4.4):
            p.bolt(frame((x, -19.7, z), X, Z), 0, 0, 0, 0.22)
    # ---- two gas bottles, above and below, strapped to the frame
    for z, ch in ((4.25, "Red"), (-4.25, "Red")):
        spun(p, ch, yz(-18.8, z), yz(-8.6, z), [(0, 1.3), (0.04, 1.6), (0.8, 1.6), (0.87, 1.45), (0.94, 1.0), (0.97, 0.55), (1, 0.5)], 32)
        for y in (-17.6, -13.6, -10.9):
            tube(p, "Hardware", [(y - 0.3, 1.55), (y - 0.3, 1.74), (y + 0.3, 1.74), (y + 0.3, 1.55)], 32, Matrix.Translation((0, 0, z)))
        for y in (-17.0, -16.6):
            hoop(p, "Ivory", y, y + 0.22, 1.5, 1.66, 0.03, 32, Matrix.Translation((0, 0, z)))
        for y in (-17.6, -13.6, -10.9):
            for s in (1, -1):
                p.bolt(on(s, 1.7, y, z), 0, 0, 0, 0.2, "Gold")
        spun(p, "Gold", yz(-8.7, z), yz(-7.6, z), [(0, 0.55), (0.3, 0.75), (0.5, 0.55), (0.8, 0.55), (1, 0.38)], 8)
        d = 1 if z > 0 else -1
        pipe(p, "Gold", [(0, -8.1, z + d * 0.4), (0, -8.1, z + d * 1.25)], 0.16, 8, 1)
        q_ = b.node(f"knob{'A' if z > 0 else 'B'}", (0, -8.1, z + d * 1.45), None, 0)
        q_.loft(
            "Hardware",
            F,
            [
                [(math.cos(TAU * i / 12) * r, math.sin(TAU * i / 12) * r, h * d) for i in range(12)]
                for r, h in ((0.5, -0.14), (0.62, -0.05), (0.62, 0.14), (0.45, 0.22))
            ],
        )
    # ---- the mixing chamber: a round furnace seen through a porthole on both sides
    C = Vector((0, -13.4, 0))
    rod(p, "Secondary", C + Vector((-1.25, 0, 0)), C + Vector((1.25, 0, 0)), 2.95, 40)
    for s in (1, -1):
        f = on(s, 0, C.y, C.z)
        A = lambda x: C + Vector((s * x, 0, 0))
        spun(p, "Primary", A(1.2), A(1.75), [(0, 3.05), (0.6, 3.05), (1, 2.8), (1, 2.15), (0, 2.15)], 40)
        spun(p, "Gold", A(1.6), A(1.86), [(0, 2.3), (0.5, 2.3), (1, 2.15), (1, 1.95), (0, 1.95)], 40)
        boltring(p, A(1.78), Y, Z, 2.62, 12, 0.2, 0.26, "Detail")
        g = b.node(f"port{'A' if s > 0 else 'B'}", (0, 0, 0), None, 0)
        spun(g, "Glow", A(1.22), A(1.34), [(0, 2.0), (1, 1.95)], 40)
    # a three spoked hand wheel in front of each porthole, both on one shaft
    w = b.node("wheel", tuple(C), None, 0.03)
    for s in (1, -1):
        tube_ = [Vector((s * 1.9, math.cos(TAU * i / 32) * 1.75, math.sin(TAU * i / 32) * 1.75)) for i in range(34)]
        pipe(w, "Hardware", tube_, 0.17, 8, 1)
        for k in range(3):
            a = TAU * k / 3 + 0.5
            e = Vector((0, math.cos(a), math.sin(a)))
            pipe(w, "Hardware", [Vector((s * 1.86, 0, 0)), Vector((s * 1.95, 0, 0)) + e * 0.9, Vector((s * 1.9, 0, 0)) + e * 1.75], 0.14, 8, 3)
            spun(w, "Red", Vector((s * 1.8, 0, 0)) + e * 1.75, Vector((s * 2.0, 0, 0)) + e * 1.75, [(0, 0.34), (0.6, 0.34), (1, 0.2)], 10)
        spun(w, "Gold", (s * 1.3, 0, 0), (s * 2.05, 0, 0), [(0, 0.5), (0.7, 0.5), (1, 0.3)], 6)
    # frame straps from the chamber to the end plate and to the blade
    for s in (1, -1):
        for d in (1, -1):
            x0, x1 = (0.85, 1.35) if s > 0 else (-1.35, -0.85)
            plate(p, "Primary", [(-18.8, d * 1.3), (-15.8, d * 1.9), (-15.6, d * 2.7), (-18.8, d * 2.6)][::d], x0, x1, 0.1)
            plate(p, "Primary", [(-11.2, d * 1.7), (-8.2, d * 1.6), (-7.2, d * 2.8), (-10.6, d * 2.75)][::d], x0, x1, 0.1)
            bolts(p, 1.35, [(-17.9, d * 2.0), (-8.5, d * 2.25)], 0.22)
        gauge(p, on(s, 1.15, -18.1, 0), 0.7)
        for d in (1, -1):
            braid(
                p,
                [(s * 0.5, -16.0, d * 2.75), (s * 1.6, -16.4, d * 2.55), (s * 1.7, -10.6, d * 2.35), (s * 1.2, -8.6, d * 2.7), (s * 0.9, -7.4, d * 3.1)],
                0.22,
                "Gold",
                "Hardware" if d < 0 else "Copper",
            )

    # ---- the blade: a gas spine on top that slopes down to the point, torches in the window, and a deep tungsten knife below
    def solid(q, ch, rings):
        """A closed loft with its normals made certain."""
        bm = bmesh.new()
        made = [[bm.verts.new(v) for v in ring] for ring in rings]
        n = len(made[0])
        for lo, hi in zip(made, made[1:]):
            for i in range(n):
                bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
        bm.faces.new(made[0])
        bm.faces.new(made[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("s")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    TY = [-4.2, -0.2, 3.8, 7.8]
    plate(p, "Hardware", [(-8.6, -3.0), (-7.0, -3.6), (-6.4, -1.5), (-6.4, 1.5), (-7.0, 3.6), (-8.6, 3.0)], -1.5, 1.5, 0.2)
    bolts(p, 1.5, [(-7.7, -2.4), (-7.6, -0.8), (-7.6, 0.8), (-7.7, 2.4)], 0.28)
    # the spine: flat over the torches, then a clip point down to the blade
    plate(p, "Primary", [(-7.4, 2.6), (9.6, 2.6), (10.6, 3.95), (-7.4, 3.95)], -1.05, 1.05, 0.18)
    plate(p, "Primary", [(9.6, 2.6), (17.4, -2.3), (19.6, -2.3), (18.6, -1.2), (10.6, 3.95)], -0.9, 0.9, 0.18)
    edge(p, [(9.9, 4.5), (15.0, 1.55), (20.4, -2.45)], [(9.9, 3.8), (14.7, 0.95), (19.3, -2.45)], 0.7)
    for s in (1, -1):
        x0, x1 = (0.85, 1.15) if s > 0 else (-1.15, -0.85)
        plate(p, "Hardware", [(10.7, 2.9), (16.9, -0.9), (16.2, -1.35), (10.2, 2.35)], x0, x1, 0.08)
        bolts(p, 1.15, [(11.3, 2.3), (13.6, 0.9), (15.8, -0.5)], 0.24, "Gold")
        for y in TY:
            plate(p, "Hardware", [(y - 1.25, 2.75), (y + 1.25, 2.75), (y + 0.95, 3.8), (y - 0.95, 3.8)], x0 + s * 0.15, x1 + s * 0.15, 0.08)
            bolts(p, 1.32, [(y - 0.65, 3.25), (y + 0.65, 3.25)], 0.2)
        pipe(p, "Copper", [(s * 1.45, -7.0, 2.25), (s * 1.45, 9.2, 2.25), (s * 1.3, 10.6, 1.6), (s * 1.15, 15.6, -1.6)], 0.27, 12, 2)
        for y in [t + 2.0 for t in TY] + [-6.2]:
            collar(p, "Gold", (s * 1.45, y, 2.25), Y, 0.42, 0.45, 14)
    rod(p, "Red", yz(-7.6, 4.45), yz(9.6, 4.45), 0.44)
    rod(p, "Copper", yz(-7.6, 4.0, 0.75), yz(9.8, 4.0, 0.75), 0.22, 12)
    rod(p, "Copper", yz(-7.6, 4.0, -0.75), yz(9.8, 4.0, -0.75), 0.22, 12)
    spun(p, "Gold", yz(9.5, 4.45), yz(10.5, 4.45), [(0, 0.62), (0.6, 0.6), (1, 0.3)], 16)
    for i, y in enumerate(TY):
        if i in (0, 3):
            collar(p, "Hardware", yz(y, 4.45), Y, 0.68, 1.0)
            collar(p, "Gold", yz(y, 4.45), Y, 0.74, 0.22)
            spun(p, "Gold", yz(y, 4.8), yz(y, 5.45), [(0, 0.35), (0.6, 0.35), (0.7, 0.22), (1, 0.22)], 8)
            tube(
                p, "Hardware", [(5.45, 0.32), (5.45, 0.6), (5.75, 0.6), (5.75, 0.32)], 16, Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            )
            for k in range(3):
                a = TAU * k / 3 + i
                pipe(p, "Hardware", [(0, y, 5.6), (math.cos(a) * 0.48, y + math.sin(a) * 0.48, 5.6)], 0.09, 6, 1)
        # the torch: a brass body, a finned collar, a copper nozzle
        spun(p, "Gold", yz(y, 2.7), yz(y, 1.3), [(0, 0.8), (0.2, 0.9), (0.35, 0.62), (0.7, 0.62), (1, 0.78)], 24)
        for k in range(3):
            z = 1.95 - k * 0.26
            spun(p, "Detail", yz(y, z), yz(y, z - 0.13), [(0, 0.95 - 0.06 * k), (1, 0.95 - 0.06 * k)], 24)
        spun(p, "Copper", yz(y, 1.3), yz(y, -0.15), [(0, 0.76), (0.15, 0.8), (0.3, 0.56), (0.75, 0.45), (0.8, 0.56), (1, 0.33)], 24)
        for s in (1, -1):
            pipe(p, "Detail", [(s * 1.4, y - 0.9, 2.2), (s * 1.0, y - 0.85, 1.3), (s * 0.5, y - 0.3, 1.0)], 0.13, 8, 4)
            spun(p, "Red", yz(y - 0.9, 1.9, s * 1.45), yz(y - 0.9, 1.9, s * 1.9), [(0, 0.2), (0.4, 0.3), (1, 0.2)], 10)
    # one raked post in the middle of the window
    for s in (1, -1):
        x0, x1 = (0.55, 1.15) if s > 0 else (-1.15, -0.55)
        plate(p, "Primary", [(0.7, -1.8), (2.2, -1.8), (2.6, 2.7), (1.4, 2.7)], x0, x1, 0.12)
        bolts(p, 1.15, [(1.45, -0.8), (1.9, 1.9)], 0.2)
    # the nose is closed by a solid web with two slanted vents
    plate(p, "Secondary", [(10.0, -1.7), (17.6, -1.7), (10.0, 2.8)], -0.5, 0.5, 0.1)
    for s in (1, -1):
        x0, x1 = (0.4, 0.66) if s > 0 else (-0.66, -0.4)
        # a bolted cheek in yellow with three vents that show the heat inside
        plate(p, "Primary", [(10.4, -1.15), (15.6, -1.15), (10.4, 1.95)], x0 + s * 0.14, x1 + s * 0.1, 0.06)
        for y, h in ((10.95, 1.75), (12.15, 1.1), (13.35, 0.5)):
            plate(p, "Hardware", [(y, -0.85), (y + 0.65, -0.85), (y + 0.9, -0.85 + h - 0.35), (y + 0.3, -0.85 + h)], x0 + s * 0.24, x1 + s * 0.16, 0.02)
        pipe(p, "Gold", [(s * 0.8, 10.3, -1.25), (s * 0.8, 16.2, -1.25), (s * 0.8, 10.3, 2.3), (s * 0.8, 10.3, -1.25)], 0.14, 8, 1)
        bolts(p, 0.76, [(14.6, -0.85), (10.75, 1.35), (10.75, -0.85)], 0.22, "Gold")
    # ---- the tungsten knife: more than a third of the height, solid, with big raked teeth and a point
    plate(p, "Secondary", [(-8.6, -4.3), (16.0, -4.3), (19.4, -4.0), (22.0, -3.4), (19.2, -1.5), (-8.6, -1.5)], -1.1, 1.1, 0.2)

    def tooth(y0, y1, root, tip, yt, zt=-4.0):
        """One tooth: a thick root on the blade, ground down to a thin edge."""
        top = [(y0, zt), ((y0 + yt) / 2, zt), (yt, zt), (y1, zt)]
        low = [(y0 + 0.05, root), ((y0 + yt) / 2 + 0.2, (root + tip) / 2 - 0.2), (yt, tip), (y1 - 0.02, root)]
        solid(p, "Detail", [[(-1.1, t[0], t[1]), (-0.07, l[0], l[1]), (0.07, l[0], l[1]), (1.1, t[0], t[1])] for t, l in zip(top, low)])

    TEETH = [(-7.2 + 5.5 * k, -7.2 + 5.5 * (k + 1)) for k in range(4)]
    for k in range(4):
        y = -7.2 + 5.5 * k
        for s in (1, -1):
            pipe(p, "Secondary", [(s * 0.9, y + 0.5, -4.45), (s * 0.48, y + 4.55, -5.35)], 0.1, 6, 1)
    for y0, y1 in TEETH:
        tooth(y0, y1, -4.3, -5.98, y1 - 0.8)
    # the point: a long ground wedge
    solid(
        p,
        "Detail",
        [
            [(-1.1, y, zt), (-0.07, yl, zl), (0.07, yl, zl), (1.1, y, zt)]
            for (y, zt), (yl, zl) in (((14.8, -4.0), (14.85, -4.3)), ((17.0, -4.0), (17.8, -5.5)), ((19.4, -3.95), (19.9, -4.8)), ((21.6, -3.35), (22.0, -3.4)))
        ],
    )
    edge(p, [(22.0, -3.4), (19.3, -1.4)], [(21.0, -3.6), (18.8, -1.9)], 1.0)
    for s in (1, -1):
        x0, x1 = (1.05, 1.32) if s > 0 else (-1.32, -1.05)
        for y0, y1 in ((-7.6, -0.3), (0.1, 7.4), (7.8, 15.2)):
            plate(p, "Hardware", [(y0, -3.85), (y1 - 0.5, -3.85), (y1, -2.35), (y0 + 0.5, -2.35)], x0, x1, 0.1)
            bolts(p, 1.32, [(y0 + 1.0, -3.1), ((y0 + y1) / 2, -3.1), (y1 - 1.0, -3.1)], 0.3, "Gold")
        plate(p, "Primary", [(15.7, -3.9), (19.0, -3.75), (20.6, -3.35), (18.9, -2.1), (15.4, -2.1)], x0, x1, 0.1)
        for k in range(3):
            y = 16.0 + k * 1.05
            plate(p, "Hardware", [(y, -3.75), (y + 0.45, -3.7), (y + 1.0, -2.25), (y + 0.55, -2.25)], x0 + s * 0.2, x1 + s * 0.12, 0.02)
        pipe(p, "Copper", [(s * 1.18, -7.8, -1.95), (s * 1.18, 14.8, -1.95)], 0.17, 8, 1)
        for y in (-6.0, -2.2, 1.8, 5.8, 9.8, 13.8):
            collar(p, "Gold", (s * 1.18, y, -1.95), Y, 0.28, 0.35, 12)
    h = b.node("heat", (0, 0, 0), None, 0)
    lip = b.node("lip", (0, 0, 0), None, 0)
    for y0, y1 in TEETH:
        pipe(lip, "Glow", [(0, y0 + 0.1, -4.33), (0, (y0 + y1 - 0.8) / 2 + 0.2, -5.36), (0, y1 - 0.8, -5.99)], 0.08, 8, 1)
    pipe(lip, "Glow", [(0, 14.9, -4.3), (0, 17.8, -5.5), (0, 19.9, -4.8), (0, 21.96, -3.42)], 0.08, 8, 1)
    plate(h, "Glow", [(-6.6, -1.53), (9.8, -1.53), (9.8, -1.27), (-6.6, -1.27)], -0.8, 0.8, 0.04)
    for s in (1, -1):
        x0, x1 = (1.08, 1.18) if s > 0 else (-1.18, -1.08)
        plate(h, "Glow", [(-6.6, -4.25), (15.0, -4.25), (15.0, -4.02), (-6.6, -4.02)], x0, x1, 0.02)
    # the regulator in the middle of the spine: a brass block with two dials that stands proud
    plate(p, "Hardware", [(3.3, 3.9), (8.7, 3.9), (8.1, 5.2), (3.9, 5.2)], -1.25, 1.25, 0.2)
    for s in (1, -1):
        for y in (4.85, 7.15):
            gauge(p, on(s, 1.3, y, 4.75), 0.78)
        label(p, on(s, 1.28, 6.0, 4.45), 0.7, 0.8, "Ivory", 3, 2)
    plate(p, "Gold", [(4.4, 5.1), (7.6, 5.1), (7.2, 5.75), (4.8, 5.75)], -0.7, 0.7, 0.12)
    b.spots["torches"] = TY
    b.shine = dict(Primary=(0.3, 0.45), Secondary=(0.75, 0.4), Detail=(0.93, 0.24), Copper=(0.95, 0.25), Gold=(0.9, 0.3), Red=(0.35, 0.35), Ivory=(0.1, 0.5))

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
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
