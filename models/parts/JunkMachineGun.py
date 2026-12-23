"""Junk machine gun, "Rivet Gun". A shipyard air hammer that shoots rivets from its own little forge. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Junk"
PAINTS = {
    "Primary": "#b8281c",
    "Secondary": "#1f8087",
    "Accent": "#eeb01e",
    "Hardware": "#17181b",
    "Detail": "#c3c6c4",
    "Copper": "#d8803c",
    "Red": "#d63a22",
    "Gold": "#f4bc24",
    "Ivory": "#efe6cc",
    "Foam": "#3a3230",
}
MESHES = {
    "Detail.HaloA": [("plate", ("Accent", "Detail", "Hardware", "Primary", "Red"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Secondary", "Accent"))],
    "Hardware": [("*", ("Hardware", "Ivory", "Foam", "Gold"))],
    "Primary": [("*", ("Primary", "Copper", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad6f44"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "link0": ((2.95, -1.57, -2.05), (-1.4922, -0.0, 0.0)),
    "link1": ((2.95, -1.376, -2.521), (-0.864, -0.0, 0.0)),
    "link2": ((2.95, -0.908, -2.719), (-0.0786, -0.0, 0.0)),
    "link3": ((2.95, -0.386, -2.736), (-0.0308, -0.0, 0.0)),
    "link4": ((2.95, 0.135, -2.752), (-0.0308, -0.0, 0.0)),
    "link5": ((2.95, 0.657, -2.768), (-0.0308, -0.0, 0.0)),
    "link6": ((2.95, 1.178, -2.784), (-0.0308, -0.0, 0.0)),
    "link7": ((2.95, 1.7, -2.8), (-0.0308, -0.0, 0.0)),
    "link8": ((2.95, 2.221, -2.816), (-0.0308, -0.0, 0.0)),
    "link9": ((2.95, 2.743, -2.832), (-0.0308, -0.0, 0.0)),
    "link10": ((2.95, 3.264, -2.848), (-0.0308, -0.0, 0.0)),
    "link11": ((2.95, 3.786, -2.864), (-0.0308, -0.0, 0.0)),
    "link12": ((2.95, 4.307, -2.88), (-0.0308, -0.0, 0.0)),
    "link13": ((2.95, 4.829, -2.896), (-0.0308, -0.0, 0.0)),
    "link14": ((2.95, 5.35, -2.912), (-0.0308, -0.0, 0.0)),
    "link15": ((2.95, 5.865, -2.867), (0.3927, -0.0, 0.0)),
    "link16": ((2.95, 6.243, -2.524), (1.1781, -0.0, 0.0)),
    "link17": ((2.95, 6.294, -2.016), (1.8064, -0.0, 0.0)),
    "link18": ((2.95, 5.998, -1.602), (2.5918, -0.0, 0.0)),
    "link19": ((2.95, 5.506, -1.44), (2.9077, -0.0, 0.0)),
    "link20": ((2.95, 4.998, -1.319), (2.9077, -0.0, 0.0)),
    "link21": ((2.95, 4.491, -1.198), (2.9077, -0.0, 0.0)),
    "link22": ((2.95, 3.983, -1.077), (2.9077, -0.0, 0.0)),
    "link23": ((2.95, 3.476, -0.956), (2.9077, -0.0, 0.0)),
    "link24": ((2.95, 2.968, -0.835), (2.9077, -0.0, 0.0)),
    "link25": ((2.95, 2.461, -0.714), (2.9077, -0.0, 0.0)),
    "link26": ((2.95, 1.953, -0.593), (2.9077, -0.0, 0.0)),
    "link27": ((2.95, 1.446, -0.472), (2.9077, -0.0, 0.0)),
    "link28": ((2.95, 0.934, -0.385), (-3.063, -0.0, 0.0)),
    "link29": ((2.95, 0.458, -0.589), (-2.6623, -0.0, 0.0)),
    "link30": ((2.95, -0.005, -0.83), (-2.6623, -0.0, 0.0)),
    "link31": ((2.95, -0.468, -1.071), (-2.6623, -0.0, 0.0)),
    "link32": ((2.95, -0.931, -1.311), (-2.6623, -0.0, 0.0)),
    "link33": ((2.95, -1.376, -1.579), (-2.2776, -0.0, 0.0)),
    "slug0": ((2.95, -1.486, -2.577), (2.2776, -0.0, 0.0)),
    "clip0": ((2.95, -1.395, -2.499), (2.2776, -0.0, 0.0)),
    "slug1": ((2.95, 0.508, -2.676), (3.1108, -0.0, 0.0)),
    "clip1": ((2.95, 0.512, -2.763), (3.1108, -0.0, 0.0)),
    "slug2": ((2.95, 2.478, -2.676), (3.1108, -0.0, 0.0)),
    "clip2": ((2.95, 2.482, -2.824), (3.1108, -0.0, 0.0)),
    "slug3": ((2.95, 4.449, -2.676), (3.1108, -0.0, 0.0)),
    "clip3": ((2.95, 4.452, -2.885), (3.1108, -0.0, 0.0)),
    "slug4": ((2.95, 6.365, -2.543), (-1.9635, -0.0, 0.0)),
    "clip4": ((2.95, 6.254, -2.497), (-1.9635, -0.0, 0.0)),
    "slug5": ((2.95, 5.111, -1.222), (-0.2339, -0.0, 0.0)),
    "clip5": ((2.95, 5.083, -1.339), (-0.2339, -0.0, 0.0)),
    "slug6": ((2.95, 3.193, -0.765), (-0.2339, -0.0, 0.0)),
    "clip6": ((2.95, 3.165, -0.882), (-0.2339, -0.0, 0.0)),
    "slug7": ((2.95, 1.276, -0.308), (-0.2339, -0.0, 0.0)),
    "clip7": ((2.95, 1.248, -0.425), (-0.2339, -0.0, 0.0)),
    "slug8": ((2.95, -0.601, -1.004), (0.4793, -0.0, 0.0)),
    "clip8": ((2.95, -0.545, -1.111), (0.4793, -0.0, 0.0)),
    "plate": ((0.0, -12.913, 0.0), None),
    "ram": ((0.0, -0.1, 0.0), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (3.473, 14.004, 4.003)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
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
    b = Remake("JunkMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    rr = random.Random(5)

    def xf(x, y, z, s=1):
        return frame((x, y, z), (0, s, 0), (0, 0, 1))  # a plane that looks out to +x (s=1) or -x

    def ring_bolts(q, y, r, n, size=0.14, a0=0.0, d=1):
        for i in range(n):
            e, t = E2(TAU * i / n + a0)
            q.bolt(face(e * r + yv(y), e.cross(yv(d)), e, yv(d)), 0, 0, 0, size)

    def wheel(q, at, n, r, ch="Red", spokes=4):
        at, n = Vector(at), Vector(n).normalized()
        f = along(at, at + n)
        pipe(q, ch, [f @ Vector((math.cos(TAU * i / 24) * r, math.sin(TAU * i / 24) * r, 0)) for i in range(25)], r * 0.16, 8, 1)
        for i in range(spokes):
            a = TAU * i / spokes + 0.4
            pipe(q, ch, [f @ Vector((0, 0, 0)), f @ Vector((math.cos(a) * r, math.sin(a) * r, 0))], r * 0.11, 6, 1)
        spun(q, "Hardware", at - n * r * 0.8, at + n * r * 0.25, [(0, r * 0.22), (0.7, r * 0.22), (0.75, r * 0.34), (1, r * 0.26)], 10)

    # ---- the joint on the mech
    lug(p, (-4, -3.4, 0), (-2.5, -3.4, 0), 2.0)
    spun(p, "Hardware", (-2.8, -3.4, 0), (-1.6, -3.4, 0), [(0, 1.5), (1, 1.9)], 32)
    p.slab("Secondary", xf(-2.75, -3.4, 0, -1), box(-2.6, -2.5, 2.6, 2.5, 0.9), 0.3, 0.1)
    [p.bolt(xf(-3.05, -3.4, 0, -1), sx * 1.9, sz * 1.8, 0, 0.2) for sx in (1, -1) for sz in (1, -1)]

    # ---- the forge: a cut boiler drum, open to the outside, lined with fire brick. y from -8.4 to -1.6
    C0 = -8.2
    C1 = -1.8
    R = 2.6
    G = 1.12  # half opening in radians
    ax = along(yv(C0), yv(C1))
    L = C1 - C0
    arc(p, "Primary", ax, R - 0.34, R, math.pi + G, 3 * math.pi - G, 0, L, 0.08, 34)
    arc(p, "Hardware", ax, R - 0.7, R - 0.3, math.pi + G, 3 * math.pi - G, 0.1, L - 0.1, 0.05, 30)
    for y, ch in ((C0, "Secondary"), (C1 - 0.6, "Secondary")):
        hoop(p, ch, y, y + 0.6, R - 0.5, R + 0.3, 0.14, 44)
        hoop(p, "Hardware", y + 0.16, y + 0.44, R, R + 0.44, 0.05, 44)
        ring_bolts(p, y + (0.6 if y > C0 else 0), R - 0.1, 12, 0.15, 0.26, 1 if y > C0 else -1)
    spun(p, "Hardware", yv(C0 + 0.05), yv(C0 + 0.5), [(0, R - 0.5), (1, R - 0.5)], 36)
    spun(p, "Hardware", yv(C1 - 0.5), yv(C1 - 0.05), [(0, R - 0.5), (1, R - 0.5)], 36)

    def P(a, y, r):
        return E2(a)[0] * r + yv(y)

    # the cut edges: riveted steel lips above and below the mouth
    for s in (1, -1):
        a = s * G
        e, t = E2(a)
        t = t * s
        p.bent("Detail", [P(a + s * 0.03, C0 + 0.5, R + 0.02), P(a + s * 0.03, C1 - 0.5, R + 0.02)], [0.55, 0.55], 0.24, E2(a)[1], 0.07)
        for i in range(9):
            y = C0 + 0.9 + i * 0.56
            p.rivet(face(P(a + s * 0.03, y, R + 0.14), yv(1), E2(a)[1], E2(a)[0]), 0, 0, 0, 0.14)
    # a hinged door swung away from the mouth, above and a weighted flap below, so both sides look alike
    for s in (1, -1):
        a = s * (G + 0.16)
        e, t = E2(a)
        for y in (C0 + 1.3, C1 - 1.3):
            spun(
                p,
                "Hardware",
                P(a, y - 0.45, R + 0.25),
                P(a, y + 0.45, R + 0.25),
                [(0, 0.24), (0.3, 0.3), (0.35, 0.22), (0.65, 0.22), (0.7, 0.3), (1, 0.24)],
                10,
            )
        pts = [P(s * (G + 0.2), 0, R + 0.2), P(s * (G + 0.34), 0, R + 0.75), P(s * (G + 0.52), 0, R + 0.9)]
        pos = yv((C0 + C1) / 2)
        for k in (-1, 1):
            pipe(p, "Hardware", [q_ + yv((C0 + C1) / 2 + k * 1.7) for q_ in pts], 0.14, 8, 3)
        p.bent("Accent", [P(s * (G + 0.34), C0 + 1.2, R + 0.72), P(s * (G + 0.34), C1 - 1.2, R + 0.72)], [1.25, 1.25], 0.2, E2(s * (G + 0.34))[1], 0.08)
        f = face(P(s * (G + 0.34), (C0 + C1) / 2, R + 0.82), yv(s), E2(s * (G + 0.34))[1] * 1, E2(s * (G + 0.34))[0])
        stripes(p, f, 3.2, 0.8, 6, "Accent", "Hardware")
    # outside of the drum: patches, straps, a serial plate, draft holes with light in them
    for a, y, w, h, ch in (
        (2.05, -6.2, 2.4, 1.9, "Ivory"),
        (-2.15, -4.6, 2.0, 2.3, "Secondary"),
        (3.0, -3.4, 1.6, 1.4, "Accent"),
        (1.75, -3.6, 1.5, 1.3, "Secondary"),
    ):
        e, t = E2(a)
        f = face(P(a, y, R - 0.04), t, yv(1), e)
        p.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, 0.2), 0.16, 0.05)
        for sx in (1, -1):
            for sy in (1, -1):
                p.rivet(f, sx * (w / 2 - 0.2), sy * (h / 2 - 0.2), 0.16, 0.12)
    for a in (2.55, -2.6, 1.45, -1.55):
        for y in (C0 + 1.15, C1 - 1.15):
            pass
    for a in (1.5, -1.5):
        e, t = E2(a)
        for i in range(4):
            y = -6.6 + i * 1.15
            c = P(a, y, R - 0.02)
            spun(p, "Hardware", c, c + e * 0.16, [(0, 0.4), (1, 0.34)], 12)
    h = b.node("holes", (0, 0, 0), None, 0)
    for a in (1.5, -1.5):
        e, t = E2(a)
        for i in range(4):
            c = P(a, -6.6 + i * 1.15, R + 0.14)
            spun(h, "Glow", c, c + e * 0.05, [(0, 0.24), (1, 0.22)], 12)
    # ---- inside: the coals and the rivets that wait in them
    co = b.node("coals", (0, 0, 0), None, 0)
    rk = b.node("char", (0, 0, 0), None, 0)

    def lump(q, ch, c, r, sq=1.0):
        for v in bmesh.ops.create_icosphere(q.mesh[ch], subdivisions=1, radius=1)["verts"]:
            d = v.co.normalized()
            k = r * (0.7 + 0.55 * rr.random())
            v.co = Vector(c) + Vector((d.x * k * sq, d.y * k, d.z * k))

    spun(co, "Glow", yv(C0 + 0.5), yv(C1 - 0.5), [(0, 0.6), (1, 0.6)], 16)
    p.bent("Hardware", [Vector((-1.7, C0 + 0.5, 0)), Vector((-1.7, C1 - 0.5, 0))], [3.0, 3.0], 0.3, Z, 0.05)
    co.slab("Glow", xf(-1.62, (C0 + C1) / 2, 0), box(-2.7, -1.5, 2.7, 1.5, 0.5), 0.1, 0.02)
    for i in range(110):
        y = rr.uniform(C0 + 0.8, C1 - 0.8)
        z = rr.uniform(-1.75, 1.75)
        x = -1.25 + 0.9 * (abs(z) / 1.75) ** 2 + rr.uniform(-0.1, 0.45) - 0.25
        hot = rr.random() < 0.26
        lump(co if hot else rk, "Glow" if hot else "Foam", (x, y, z), rr.uniform(0.26, 0.46))
    # rivets: a thick shank and a domed head, stuck in the coals
    hv = b.node("hotrivets", (0, 0, 0), None, 0)

    def rivet_shape(q, ch, a, d, s=1.0):
        a, d = Vector(a), Vector(d).normalized()
        spun(q, ch, a, a + d * 1.25 * s, [(0, 0.2 * s), (0.1, 0.25 * s), (1, 0.25 * s)], 10)
        spun(q, ch, a + d * 1.2 * s, a + d * 1.72 * s, [(0, 0.55 * s), (0.25, 0.56 * s), (0.6, 0.46 * s), (0.85, 0.3 * s), (1, 0.08 * s)], 14)

    # seen from the side they show their shape: they lean in the coals, heads out, mostly in the plane of the mouth
    for y, z, ang, lean in (
        (-7.1, 0.2, 1.9, 0.35),
        (-6.0, -0.55, -1.2, 0.4),
        (-5.2, 0.1, 1.15, 0.45),
        (-4.0, -0.5, -2.3, 0.35),
        (-3.1, 0.15, 2.2, 0.4),
        (-6.3, 0.75, 0.4, 0.5),
        (-3.6, 0.7, 0.7, 0.5),
    ):
        d = Vector((lean, math.cos(ang), math.sin(ang)))
        c = Vector((0.95, y, z * 1.1))
        rivet_shape(hv, "Glow", c - d.normalized() * 0.9, Vector((d.x * 0.6, d.y, d.z)), 1.0)
    # a few bars across the mouth hold the coals in
    for i in range(3):
        y = C0 + 1.7 + i * 1.5
        pipe(
            p,
            "Hardware",
            [P(a, y, R + 0.12 + 0.42 * math.cos(a / G * math.pi / 2)) for a in (-G - 0.05, -G * 0.6, -G * 0.2, G * 0.2, G * 0.6, G + 0.05)],
            0.09,
            8,
            3,
        )
        for s in (1, -1):
            p.bolt(face(P(s * (G + 0.08), y, R + 0.12), yv(1), E2(s * G)[1], E2(s * G)[0]), 0, 0, 0, 0.17)

    # ---- the bellows behind the forge, that breathe on the fire
    p.slab("Secondary", frame((0, C0 - 0.35, 0), Z, X), box(-2.0, -2.0, 2.0, 2.0, 0.85), 0.4, 0.1)
    spun(p, "Copper", yv(C0 - 0.9), yv(C0 - 0.3), [(0, 0.7), (0.4, 0.7), (0.5, 1.0), (1, 1.05)], 20)
    q = b.node("bellows", (0, C0 - 0.9, 0), None, 0.03)  # its origin is the front face, JS squeezes it along y
    for i in range(5):
        y = -0.25 - i * 0.72
        tube(q, "Ivory", [(y + 0.22, 1.0), (y - 0.06, 2.2), (y - 0.2, 2.25), (y - 0.5, 1.0)], 8)
        tube(q, "Hardware", [(y - 0.02, 2.1), (y - 0.06, 2.3), (y - 0.2, 2.33), (y - 0.24, 2.15)], 8)
    e_ = b.node("plate", (0, -13.0, 0), None, 0.05)
    e_.slab("Primary", frame((0, -0.35, 0), Z, X), box(-2.1, -2.1, 2.1, 2.1, 0.85), 0.6, 0.14)
    e_.slab("Accent", frame((0, -0.6, 0), Z, X), box(-1.4, -1.4, 1.4, 1.4, 0.55), 0.3, 0.08)
    for s in (1, -1):
        for t in (1, -1):
            e_.bolt(face((s * 1.5, -0.35, t * 1.5), Z, X, (0, -1, 0)), 0, 0, 0, 0.2)
    wheel(e_, (0, -0.85, 0), (0, -1, 0), 0.95, "Red")
    for s in (1, -1):  # the push rods that work the bellows, out to the sides
        spun(e_, "Detail", (s * 0.0 + 2.45, -0.1, s * 1.2), (2.45, 3.6, s * 1.2), [(0, 0.17), (1, 0.17)], 10)
        e_.slab("Hardware", xf(1.95, 0, s * 1.2), box(-0.45, -0.45, 0.45, 0.45, 0.15), 0.75, 0.08)
        e_.bolt(face((2.7, 0, s * 1.2), Y, Z, X), 0, 0, 0, 0.2)
        spun(p, "Hardware", (2.45, C0 - 0.7, s * 1.2), (2.45, C0 + 0.5, s * 1.2), [(0, 0.3), (0.1, 0.4), (0.9, 0.4), (1, 0.3)], 14)
        p.slab("Secondary", xf(1.7, C0 + 0.1, s * 1.2), box(-0.3, -0.45, 0.3, 0.45, 0.1), 0.5, 0.06)

    # ---- the hammer: the breech block, the teal air cylinder and its clamps
    p.slab("Hardware", frame((0, C1 + 0.9, 0), Z, X), box(-2.0, -1.9, 2.0, 1.9, 0.7), 1.6, 0.14)
    p.slab("Accent", frame((0, C1 + 1.2, 0), Z, X), box(-2.2, -2.1, 2.2, 2.1, 0.8), 0.4, 0.1)
    for s in (1, -1):
        p.slab("Detail", xf(1.92, 0.0, s * 0.0), box(-0.75, -1.3, 0.75, 1.3, 0.25), 0.2, 0.06)
    for sy in (-0.5, 0.5):
        for sz in (-1, 1):
            p.bolt(face((2.12, sy, sz), Y, Z, X), 0, 0, 0, 0.18)
    spun(p, "Secondary", yv(0.6), yv(5.0), [(0, 1.45), (0.04, 1.62), (0.96, 1.62), (1, 1.4)], 36)
    for y in (0.9, 2.55, 4.3):
        hoop(p, "Hardware", y, y + 0.5, 1.5, 1.9, 0.1, 36)
        p.slab("Hardware", xf(-0.2, y + 0.25, 1.85), box(-0.3, -0.25, 0.3, 0.25), 0.4, 0.05)
        p.bolt(face((0.2, y + 0.25, 1.92), X, Y, Z), 0, 0, 0, 0.17)
        p.bolt(face((0.2, y + 0.25, -1.92), X, -Vector(Y), -Vector(Z)), 0, 0, 0, 0.17)
    hoop(p, "Copper", 1.6, 1.85, 1.5, 1.78, 0.06, 36)
    hoop(p, "Copper", 2.05, 2.3, 1.5, 1.78, 0.06, 36)
    hoop(p, "Ivory", 3.15, 4.2, 1.55, 1.7, 0.04, 36)
    for i in range(10):
        e, t = E2(TAU * i / 10 + 0.2)
        p.slab("Primary", face(e * 1.68 + yv(3.68), t, yv(1), e), [(-0.42, -0.46), (-0.02, -0.46), (0.42, 0.46), (0.02, 0.46)], 0.08, 0.02)
    gauge(p, face((2.05, 1.9, 0.25), Y, Z, X), 0.75, "Red")
    spun(p, "Hardware", (1.3, 1.9, 0.25), (2.1, 1.9, 0.25), [(0, 0.4), (1, 0.4)], 14)
    for i in range(3):
        for a in (0.55, -0.55):
            e, t = E2(a)
            p.slab("Hardware", face(e * 1.6 + yv(2.8 + i * 0.3), yv(1), t, e), box(-0.08, -0.4, 0.08, 0.4, 0.05), 0.07, 0.02)
    hoop(p, "Primary", 4.85, 5.85, 0.9, 1.75, 0.25, 36)
    ring_bolts(p, 5.85, 1.38, 8, 0.15)
    # ---- the slim barrel with its big retainer spring, two guide rods and the rivet set at the nose
    q = b.node("ram", (0, 0, 0), None, 0.03)
    spun(q, "Hardware", yv(5.8), yv(12.6), [(0, 0.6), (1, 0.55)], 28)
    spun(q, "Detail", yv(5.8), yv(6.9), [(0, 0.85), (0.7, 0.85), (0.75, 0.65), (1, 0.65)], 24)
    for y in (6.9, 9.05, 11.6):
        hoop(q, "Copper", y, y + 0.22, 0.5, 0.76, 0.05, 28)
    coil(q, "Detail", yv(7.3), yv(12.1), 0.9, 9.2, 0.13, 8, 22)
    hoop(q, "Primary", 9.2, 9.9, 0.5, 1.18, 0.14, 36)
    ring_bolts(q, 9.9, 0.9, 6, 0.12)
    hoop(q, "Ivory", 9.4, 9.7, 1.05, 1.24, 0.03, 36)
    spun(q, "Accent", yv(12.1), yv(12.8), [(0, 0.85), (0.12, 1.22), (0.8, 1.22), (1, 0.95)], 6)
    spun(
        q, "Hardware", yv(12.75), yv(14.0), [(0, 0.8), (0.2, 0.8), (0.25, 0.62), (0.65, 0.62), (0.75, 0.92), (0.95, 0.92), (1, 0.8), (1, 0.42), (0.8, 0.4)], 24
    )
    spun(q, "Copper", yv(13.5), yv(14.1), [(0, 0.4), (0.45, 0.4), (0.75, 0.3), (1, 0.1)], 16)
    for s in (1, -1):
        pipe(p, "Detail", [(0, 5.6, s * 1.35), (0, 12.45, s * 1.12)], 0.17, 10, 1)
        for y, ch in ((6.4, "Primary"), (8.3, "Secondary"), (10.7, "Accent")):
            p.slab(ch, frame((0, y, s * (1.0 if s > 0 else 1.34)), X, Y), box(-0.4, -0.2, 0.4, 0.2, 0.08), 0.34, 0.05)
        spun(p, "Hardware", (0, 12.3, s * 1.12), (0, 12.75, s * 1.12), [(0, 0.26), (0.6, 0.3), (1, 0.18)], 6)

    # ---- the rivet belt: a taut chain on three sprockets under the hammer, it lifts hot rivets from the forge into the breech
    S = [(-0.9, -2.05, 0.55), (5.6, -2.2, 0.6), (1.0, -0.95, 0.45)]  # (y, z, radius) of the sprockets
    XC = 2.95
    for k, (y, z, r) in enumerate(S):
        w = b.node(f"sprocket{k}", (XC, y, z), None, 0.02)
        spun(w, "Hardware", (-0.14, 0, 0), (0.14, 0, 0), [(0, r * 0.8), (0.2, r), (0.8, r), (1, r * 0.8)], 24)
        for i in range(10):
            a = TAU * i / 10
            w.slab(
                "Detail",
                frame((-0.08, 0, 0), Y, Z),
                [
                    (math.cos(a - 0.17) * r * 0.95, math.sin(a - 0.17) * r * 0.95),
                    (math.cos(a - 0.08) * r * 1.22, math.sin(a - 0.08) * r * 1.22),
                    (math.cos(a + 0.08) * r * 1.22, math.sin(a + 0.08) * r * 1.22),
                    (math.cos(a + 0.17) * r * 0.95, math.sin(a + 0.17) * r * 0.95),
                ],
                0.16,
                0.02,
            )
        spun(w, "Red", (0.1, 0, 0), (0.38, 0, 0), [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.4)], 16)
        w.bolt(face((0.38, 0, 0), Y, Z, X), 0, 0, 0, r * 0.22)
        for i in range(3):
            a = TAU * i / 3
            w.bolt(face((0.14, math.cos(a) * r * 0.72, math.sin(a) * r * 0.72), Y, Z, X), 0, 0, 0, r * 0.14)
        spun(p, "Detail", (1.0, y, z), (XC, y, z), [(0, 0.22), (1, 0.22)], 10)
    for y, z, r in S[:2]:
        p.slab("Hardware", xf(0.9, y, z), box(-0.55, -0.55, 0.55, 0.55, 0.2), 0.55, 0.08)
    p.bent("Secondary", [Vector((1.0, -0.9, -2.05)), Vector((1.0, 5.6, -2.2))], [0.7, 0.7], 0.3, Z, 0.08)
    p.bent("Secondary", [Vector((1.0, -0.9, -2.05)), Vector((1.0, 1.0, -0.95))], [0.6, 0.6], 0.26, Y, 0.06)
    p.bent("Secondary", [Vector((1.0, 1.0, -0.95)), Vector((1.0, 5.6, -2.2))], [0.55, 0.55], 0.24, Z, 0.06)
    for y in (1.6, 3.8):
        p.slab("Hardware", xf(0.3, y, -1.45), box(-0.3, -0.9, 0.3, 0.9, 0.1), 0.8, 0.06)

    # the loop around the sprockets (counterclockwise outline), saved for the effect
    def hull(circles, n=40):
        pts = [(c[0] + math.cos(TAU * i / n) * (c[2] + 0.12), c[1] + math.sin(TAU * i / n) * (c[2] + 0.12)) for c in circles for i in range(n)]
        pts.sort()
        cr = lambda o, a, c: (a[0] - o[0]) * (c[1] - o[1]) - (a[1] - o[1]) * (c[0] - o[0])

        def half(P_):
            H = []
            for q_ in P_:
                while len(H) > 1 and cr(H[-2], H[-1], q_) <= 0:
                    H.pop()
                H.append(q_)
            return H[:-1]

        return half(pts) + half(pts[::-1])

    H = hull(S)
    b.spots["loop"] = [[XC, a, c] for a, c in H]
    b.spots["spr"] = [[XC, a, c, r] for a, c, r in S]
    # the chain itself: many short links, and every few links a clip that carries a rivet. JS moves them
    for i in range(2):
        pipe(p, "Hardware", [(XC + (i * 2 - 1) * 0.2, a, c) for a, c in H + H[:1]], 0.09, 6, 1)
    N = 34
    for i in range(N):
        q = b.node(f"link{i}", (0, 0, 0), None, 0.02)
        q.slab("Detail" if i % 2 else "Hardware", frame((-0.27, 0, 0), Y, Z), box(-0.2, -0.17, 0.2, 0.17, 0.09), 0.54, 0.04)
    for i in range(9):
        q = b.node(f"slug{i}", (0, 0, 0), None, 0.02)
        rivet_shape(q, "Glow", (0, 0, 0.05), (0, 0, 1), 0.74)
        c = b.node(f"clip{i}", (0, 0, 0), None, 0.02)
        c.slab("Accent", frame((-0.34, 0, -0.02), Y, X), box(-0.28, -0.02, 0.28, 0.7, 0.1), 0.2, 0.04)

    # ---- the air bottle above, with its valve and the braided hose to the breech
    AZ = 2.95
    spun(p, "Ivory", (0.1, -1.0, AZ), (0.1, 5.6, AZ), [(0, 0.3), (0.04, 0.7), (0.1, 0.92), (0.9, 0.92), (0.96, 0.7), (1, 0.35)], 28)
    for y in (0.2, 4.2):
        tube(p, "Primary", [(y, 0.9), (y, 1.04), (y + 0.5, 1.04), (y + 0.5, 0.9)], 28, Matrix.Translation((0.1, 0, AZ)))
        p.slab("Hardware", frame((0.1, y + 0.25, 1.3), Y, Z) if False else xf(-0.25, y + 0.25, 2.0), box(-0.3, -0.55, 0.3, 0.55, 0.08), 0.7, 0.06)
        p.bolt(face((1.15, y + 0.25, AZ), Y, Z, X), 0, 0, 0, 0.18)
    hoop_ = tube(p, "Secondary", [(2.0, 0.9), (2.0, 0.98), (2.9, 0.98), (2.9, 0.9)], 28, Matrix.Translation((0.1, 0, AZ)))
    label(p, face((1.09, 2.45, AZ), Y, Z, X), 1.2, 0.9, "Gold", 3, 3)
    spun(p, "Copper", (0.1, 5.5, AZ), (0.1, 6.5, AZ), [(0, 0.4), (0.3, 0.4), (0.35, 0.55), (0.7, 0.55), (0.75, 0.3), (1, 0.3)], 8)
    wheel(p, (0.1, 6.3, AZ + 0.72), (0, 0, 1), 0.5, "Red")
    braid(p, [(0.1, 6.4, AZ), (0.6, 7.0, 2.7), (1.1, 6.6, 2.0), (1.45, 5.4, 1.3), (1.2, 4.6, 0.9)], 0.2, "Gold")
    braid(p, [(0.1, -0.9, AZ), (0.9, -1.9, 3.1), (1.6, -1.2, 2.4), (1.7, -0.2, 1.5)], 0.17, "Red")
    pipe(p, "Copper", [(1.3, 0.9, 0.9), (1.9, 1.4, 1.35), (1.9, 3.0, 1.35), (1.45, 3.6, 1.05)], 0.14, 8, 4)
    # a small exhaust stub that puffs
    spun(p, "Copper", (0, 4.6, -1.4), (0.9, 4.6, -2.0), [(0, 0.3), (0.8, 0.3), (0.85, 0.44), (1, 0.4)], 12)
    b.spots["puff"] = [1.1, 4.6, -2.15]
    b.shine = dict(
        Primary=(0.25, 0.48),
        Secondary=(0.3, 0.45),
        Accent=(0.25, 0.45),
        Detail=(0.85, 0.3),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.4),
        Gold=(0.3, 0.4),
        Ivory=(0.05, 0.55),
        Foam=(0.1, 0.9),
        Hardware=(0.55, 0.45),
    )
    chips(p, 90, 3, "Primary", 0.9)
    chips(p, 40, 4, "Secondary", 0.9)
    chips(p, 30, 7, "Ivory", 0.8)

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
