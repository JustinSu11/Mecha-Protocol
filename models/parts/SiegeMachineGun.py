"""Siege machine gun "Hailstorm": a mitrailleuse. Nineteen barrels in a heavy six-sided cage, loaded with a whole plate of cartridges at once. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Siege"
PAINTS = {
    "Primary": "#a51d22",
    "Secondary": "#dbe2ea",
    "Accent": "#c8892e",
    "Hardware": "#17191f",
    "Detail": "#9aa4b0",
    "Copper": "#d0743a",
    "Red": "#a51d22",
    "Gold": "#e9b23c",
    "Ivory": "#e8e2d0",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Gold",))],
    "Accent": [("*", ("Accent",))],
    "Primary": [("*", ("Copper", "Secondary", "Primary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (3.504, 14.004, 3.904)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("hot0", "hot1", "hot2", "hot3", "hot4", "hot5", "hot6")


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))

    # Each barrel of the sleeve is white-hot in the middle, deep red at its ends and dark beside its neighbors.
    def shown(*c):
        s = np.array(c) / 255 / 2.6 + 55 / 255
        return ((s + 0.055) / 1.055) ** 2.4 / 0.4165

    S = 0.72
    mids = np.array([(i * S * math.sqrt(3) / 2, (j + i / 2) * S) for i in range(-2, 3) for j in range(-2, 3) if abs(i + j) <= 2])
    flat = points[:, [0, 2]]
    mid = mids[np.argmin(((flat[:, None] - mids[None]) ** 2).sum(2), axis=1)]
    out, way = mid / np.maximum(np.linalg.norm(mid, axis=1), 0.01)[:, None], flat - mid
    facing = (way / np.maximum(np.linalg.norm(way, axis=1), 0.01)[:, None] * out).sum(1)
    across_ = np.interp(facing, [-0.1, 0.45, 0.8, 1.0], [0.0, 0.35, 0.85, 1.0])
    along_ = np.interp(points[:, 1], [-3.1, -1.8, 0.0, 2.0, 3.6, 5.0], [0.3, 0.55, 1.0, 1.0, 0.55, 0.3])
    # The plain model keeps only the points at the ends of the sleeve, and this is asked for one point at a time there.
    along_ = np.full(1, 0.8) if len(points) == 1 else along_
    heat = np.where(points[:, 1] > 9, 0.6, across_ * along_)
    stops = np.array([shown(12, 3, 2), shown(110, 6, 3), shown(215, 28, 4), shown(255, 120, 14), shown(255, 250, 222)])
    return np.stack([np.interp(heat, [0.0, 0.2, 0.45, 0.7, 1.0], stops[:, i]) for i in range(3)], axis=1)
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
    E2 = across
    b = Remake("SiegeMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def fy(y):
        return frame((0, y, 0), Z, X)

    def hexp(r, turn=math.pi / 6):
        return [(math.sin(turn - TAU * i / 6) * r, math.cos(turn - TAU * i / 6) * r) for i in range(6)]  # (z, x) for fy: flat sides look to +x and -x

    def hx(a, r, y):
        return Vector((math.cos(a) * r, y, math.sin(a) * r))

    def fr(a, r, y):
        e, t = E2(a)
        return face(e * r + yv(y), t, yv(1), e)

    def hplate(q, ch, y, w, r, c=0.14):
        q.slab(ch, fy(y), hexp(r), w, c)

    def hring(q, ch, y, w, r, thick=0.55):
        q.band(ch, fy(y), hexp(r), 0, thick, 0, w)

    # ---- the nineteen barrels on a six-sided grid
    S = 0.72
    cells = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i + j) <= 2:
                cells.append((Vector((0, 0, 0)) + Vector(((j + i / 2) * S * math.sqrt(3) / 2 * 0 + i * S * math.sqrt(3) / 2, 0, (j + i / 2) * S))))
    cells.sort(key=lambda c: (round(c.length, 2), math.atan2(c.z, c.x)))
    b.spots["cells"] = []
    for k, c in enumerate(cells):
        end = 13.9 if c.length < 0.1 else 13.55 if c.length < 1 else 12.75
        spun(p, "Hardware", c + yv(-5.0), c + yv(7.4), [(0, 0.24), (1, 0.24)], 12)
        spun(p, "Detail", c + yv(7.4), c + yv(end - 0.6), [(0, 0.25), (1, 0.23)], 12)
        spun(p, "Hardware", c + yv(end - 0.7), c + yv(end), [(0, 0.25), (0.2, 0.33), (0.9, 0.33), (1, 0.3), (1, 0.2), (0.5, 0.19)], 14)
        spun(p, "Accent", c + yv(end - 0.12), c + yv(end + 0.02), ring(0.21, 0.29, 0.14, 0.02), 14)
        for y in (7.9, 10.2 + (end - 12.75)):
            spun(p, "Accent" if y > 8 else "Hardware", c + yv(y), c + yv(y + 0.3), ring(0.2, 0.3, 0.3, 0.04), 12)
        q = b.node(f"hot{k}", (0, 0, 0), None, 0)
        q.turned("Glow", c + yv(-3.1), c + yv(5.0), [(0, 0.26)] + [(t, 0.285) for t in (0.02, 0.22, 0.38, 0.5, 0.7, 0.84, 0.98)] + [(1, 0.26)], 12)
        tube(q, "Glow", [(end - 0.14, 0.03), (end - 0.14, 0.17), (end - 0.1, 0.17), (end - 0.1, 0.03)], 12, Matrix.Translation((c.x, 0, c.z)))
        b.spots["cells"].append([c.x, c.z, end])
    # ---- the cage: heavy six-sided rings, bronze rails on the corners, red armor near the muzzle
    for y, w, r, ch in ((-4.6, 1.3, 3.0, "Primary"), (0.4, 0.6, 2.7, "Hardware"), (3.9, 0.55, 2.85, "Hardware"), (6.5, 0.9, 2.95, "Primary")):
        hring(p, ch, y, w, r, 0.72)
        for k in range(6):
            a = TAU * k / 6
            apo = r * 0.866
            for s in (-1, 1):
                p.bolt(face(hx(a, apo - 0.1, y + w / 2) + E2(a)[1] * s * r * 0.3, E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.15)
    for y in (-3.3, 7.4):
        hring(p, "Secondary", y, 0.28, 2.82 if y < 0 else 2.75, 0.62)
    for y in (0.1, 3.62, 6.22):
        hring(p, "Accent", y, 0.28, 2.62, 0.5)
    for k in range(6):
        a = TAU * k / 6 + math.pi / 6
        e, t = E2(a)
        p.horn("Accent", [e * 2.5 + yv(-3.6), e * 2.5 + yv(7.0)], [0.2, 0.2], 10)
        for y in (-1.4, 2.2):
            p.slab("Hardware", fr(a, 2.25, y), box(-0.34, -0.45, 0.34, 0.45, 0.15), 0.52, 0.1)
            p.bolt(fr(a, 2.77, y), 0, 0, 0, 0.14)
        p.slab("Primary", fr(a, 2.38, 5.4), box(-0.62, -1.0, 0.62, 1.0, 0.25), 0.34, 0.1)
        p.slab("Secondary", fr(a, 2.68, 5.4), box(-0.2, -0.7, 0.2, 0.7, 0.08), 0.14, 0.04)
    for k in range(6):  # half-length red shutters on the faces above, below and on the back corners, so the barrels show
        a = TAU * k / 6
        e, t = E2(a)
        if k == 0:
            continue
        p.slab("Primary", fr(a, 2.05, -2.2), box(-1.0, -1.1, 1.0, 1.1, 0.3), 0.28, 0.1)
        for i in range(3):
            p.slab("Hardware", fr(a, 2.3, -2.75 + i * 0.55), box(-0.6, -0.13, 0.6, 0.13, 0.05), 0.12, 0.03)
    # the muzzle clamp: a thin six-sided plate near the tips, held by three tie rods, so the barrels stay bare in front of the cage
    hring(p, "Primary", 11.4, 0.5, 2.3, 0.5)
    hring(p, "Secondary", 11.9, 0.16, 2.12, 0.3)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        e, t = E2(a)
        p.horn("Accent", [e * 2.55 + yv(7.2), e * 2.05 + yv(11.5)], [0.15, 0.13], 8)
        spun(p, "Accent", e * 2.0 + yv(11.3), e * 2.0 + yv(12.3), [(0, 0.26), (0.8, 0.26), (1, 0.14)], 8)
    # ---- the breech: a square iron frame with the loading slot, and the plate that sits in it
    for y0, w, c in ((-6.0, 1.35, "Primary"), (-9.9, 1.1, "Primary")):
        p.slab(c, fy(y0), box(-2.75, -2.55, 2.75, 2.55, 0.95), w, 0.24)
        p.slab("Secondary", fy(y0 + w * 0.35), box(-2.87, -2.67, 2.87, 2.67, 1.0), w * 0.24, 0.05)
        for x in (-1.9, 1.9):
            for z in (-2.2, 2.2):
                p.bolt(face((x, y0, z), Z, X, yv(-1)), 0, 0, 0, 0.2)
    p.slab("Hardware", fy(-8.8), box(-2.0, -1.9, 2.0, 1.9, 0.6), 2.8, 0.2)
    hplate(p, "Detail", -7.95, 0.5, 3.1, 0.1)
    hplate(p, "Hardware", -8.3, 0.35, 2.7, 0.08)
    for x in (-1.7, 1.7):
        for z in (-2.3, 2.3):
            p.horn("Accent", [(x, -9.0, z), (x, -4.8, z)], [0.24, 0.24], 10)

    # ---- three spare loading plates in racks: on the outer side, above and below. Each holds nineteen rounds
    def magazine(n, u, v):
        n, u, v = Vector(n), Vector(u), Vector(v)
        o = n * (2.55 if n.x > 0.5 else 2.95) + yv(-7.55)
        f = face(o, u, v, n)
        loc = f.inverted()
        pts = [(math.cos(TAU * i / 6) * 2.3, math.sin(TAU * i / 6) * 2.3) for i in range(6)]  # flat sides towards the breech caps
        pts = [(math.cos(TAU * i / 6 + math.pi / 6) * 2.15, math.sin(TAU * i / 6 + math.pi / 6) * 2.15) for i in range(6)]
        p.slab("Detail", f, pts, 0.42, 0.09)
        p.band("Hardware", f, pts, 0, 0.26, 0.4, 0.2)
        for i in range(6):
            a = TAU * i / 6 + math.pi / 6
            p.bolt(f, math.cos(a) * 1.93, math.sin(a) * 1.93, 0.56, 0.11)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i + j) > 2:
                    continue
                x, y = (j + i / 2) * 0.66, i * 0.66 * math.sqrt(3) / 2
                c = o + (f.to_3x3() @ Vector((x, y, 0)))
                up = f.to_3x3() @ Vector((0, 0, 1))
                spun(p, "Hardware", c + up * 0.4, c + up * 0.46, [(0, 0.31), (1, 0.31)], 12)
                spun(p, "Gold", c + up * 0.42, c + up * 0.9, [(0, 0.27), (0.35, 0.28), (0.4, 0.22), (0.55, 0.22), (0.6, 0.28), (0.9, 0.28), (1, 0.22)], 14)
                spun(p, "Copper", c + up * 0.89, c + up * 0.95, [(0, 0.1), (1, 0.08)], 10)
        for s in (-1, 1):  # clips that hold the plate
            p.slab("Secondary", f @ Matrix.Translation((s * 2.02, 0, 0.1)), box(-0.22, -0.55, 0.22, 0.55, 0.08), 0.7, 0.08)
            p.bolt(f, s * 2.02, 0, 0.8, 0.14)

    magazine(X, Y, Z)
    magazine(Z, Y, X)
    magazine((0, 0, -1), Y, X)
    # ---- the rear: a locking screw with a cross of handles, between two gear wheels
    spun(p, "Hardware", yv(-10.9), yv(-9.9), [(0, 1.9), (0.3, 2.25), (1, 2.25)], 36)
    spun(p, "Primary", yv(-11.8), yv(-10.8), [(0, 1.5), (0.2, 1.85), (0.9, 1.85), (1, 1.6)], 36)
    hoop(p, "Secondary", -11.45, -11.15, 1.6, 1.98, 0.08)
    for i in range(20):
        e, t = E2(TAU * i / 20)
        p.slab("Detail", face(e * 2.0 + yv(-10.4), t, yv(1), e), box(-0.14, -0.35, 0.14, 0.35, 0.05), 0.36, 0.05)
    coil(p, "Detail", yv(-13.4), yv(-11.8), 0.72, 7, 0.16)
    spun(p, "Hardware", yv(-13.6), yv(-11.7), [(0, 0.6), (1, 0.6)], 20)
    spun(p, "Accent", yv(-14.0), yv(-13.35), [(0, 0.55), (0.2, 0.95), (0.8, 0.95), (1, 0.75)], 8)
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        a = yv(-13.65) + e * 0.8
        c = yv(-13.45) + e * 2.55
        p.horn("Detail", [a, c], [0.2, 0.16], 8)
        spun(p, "Primary", c - e * 0.1, c + e * 0.55, [(0, 0.2), (0.3, 0.36), (0.75, 0.36), (1, 0.18)], 12)
    for z in (1, -1):
        pipe(p, "Copper", [(1.5, -11.0, z * 1.9), (2.2, -10.6, z * 2.5), (2.3, -6.0, z * 2.85), (1.9, -4.0, z * 2.3)], 0.15, 8, 5)
    # the mount
    lug(p, (-4, -5.3, 0), (-2.3, -5.3, 0), 2.1)
    p.slab("Secondary", frame((-2.5, -5.3, 0), (0, -1, 0), Z), box(-1.9, -1.7, 1.9, 1.7, 0.7), 0.4, 0.1)
    chips(p, 34, 9, "Primary", 0.5)
    b.shine = dict(
        Primary=(0.35, 0.4),
        Secondary=(0.35, 0.38),
        Accent=(0.9, 0.3),
        Hardware=(0.7, 0.4),
        Detail=(0.92, 0.28),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.92, 0.26),
        Ivory=(0.1, 0.5),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *(at, turn)) for n, q, at, turn in b.nodes if n not in GONE]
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
