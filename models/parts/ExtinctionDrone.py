"""Extinction drone, "Last Witness". (Night Raid set): an owl with a body of night sky. Its armor feathers have let go and float around it. y forward, floats upright"""

from kit.specials import *  # noqa: F403
from mathutils import noise

GRADE = "Extinction"
# Where the shots leave: between the tips of the two guns.
MUZZLE = (0, 4.9, -2.2)
PAINTS = dict(Primary="#1a1d28", Secondary="#565d74", Accent="#b9a268", Hardware="#101116", Detail="#3a3e4a")
# The floating armor breathes: the breast feathers and the loose ring as one piece, the wing blades as the other. Their lines of
# light are part of the glow and stay put, so both only slide along the feathers, up and down.
MESHES = {
    "Secondary.HaloA": [("featA", None)],
    "Secondary.HaloB": [("featB", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#9296ff"
# Where the darker feathers lie inside the two moving meshes, which have one paint.
DARK = []
# How much narrower than drawn the bird is.
SLIM = 0.84


def _feathers(at, _normal):
    """The darker of the two feathers, painted into the one slate paint of a moving mesh."""
    for line in DARK:
        for a, c in zip(line, line[1:]):
            along = c - a
            way = min(max((at - a).dot(along) / along.length_squared, 0), 1)
            if (at - a - along * way).length < 0.62:
                return (0.13, 0.14, 0.2)
    return (0.62, 0.62, 0.72)


def _night(at):
    """The body is a night sky: deep blue with drifting patches and a few stars. The eyes are nearly white, the lines of light blue."""
    deep, blue, pale = (0.01, 0.01, 0.28), (0.07, 0.08, 0.85), (0.3, 0.34, 1.0)
    # the eyes: lamps, pale in the middle and saturated blue at the rim
    v = Vector((abs(at.x) / SLIM - 0.98, at.y - 1.25, at.z - 3.35))
    axis = Vector((0.22, 1, 0)).normalized()
    out = (v - axis * v.dot(axis)).length
    if out < 0.9 and 0 < v.dot(axis) < 0.85:
        return [(0.8, 0.82, 1.0), (0.3, 0.36, 1.0), (0.1, 0.12, 0.8)], min(1, out / 0.78)
    if math.hypot(at.x / SLIM, at.y + 0.1) < 1.95 and -2.6 < at.z < 3.4:
        cloud = 0.5 + 0.9 * noise.noise(at * 1.1) + 0.35 * noise.noise(at * 2.9)
        star = noise.noise(at * 4.7 + Vector((3.1, 0.4, 1.7))) > 0.43
        return [deep, blue, pale], 1.0 if star else (cloud - 0.3) * 0.9
    return [deep, blue, pale], 0.93


SHADES = {"Glow": lit(GLOW, _night), "Secondary.HaloA": _feathers, "Secondary.HaloB": _feathers}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("ExtinctionDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V_ = Vector

    def face_(o, t, u, e):
        return frame(o, t, u) if V_(t).cross(V_(u)).dot(V_(e)) > 0 else frame(o, -V_(t), u)

    OW = V_((0, -0.3, 0.8))
    HD = V_((0, 0.1, 3.1))
    Zs = V_((0, 0, 0.7))

    def feather(q, ch, a, d, up, L, w, th=0.12):  # a blade of a feather: from a, along d, facing up
        a, d, up = V_(a), V_(d).normalized(), V_(up)
        s = d.cross(up).normalized()
        up = s.cross(d)
        fr = Matrix((d, s, up)).transposed().to_4x4()
        fr.translation = a
        q.slab(
            ch,
            fr,
            [(0, -0.25 * w), (0.3 * L, -0.5 * w), (0.78 * L, -0.42 * w), (L, 0), (0.78 * L, 0.5 * w), (0.3 * L, 0.5 * w), (0, 0.25 * w)],
            th,
            0.05,
            both=True,
        )
        return up

    featA = b.node("featA", (0, 0, 0), None, 0)
    featB = b.node("featB", (0, 0, 0), None, 0)
    DARK.clear()

    def loose(
        q, ch, a, d, up, L, w, spine=True
    ):  # a feather that floats: it goes into a moving mesh, its line of light stays behind in the glow
        n = feather(q, "Secondary", a, d, up, L, w, 0.18)
        if ch == "Primary":
            DARK.append([V_(a) + V_(d).normalized() * L * u for u in (0.05, 0.3, 0.55, 0.8, 0.97)])
        if spine:
            p.horn("Glow", [V_(a) + V_(d).normalized() * L * u + n * 0.16 for u in (0.16, 0.5, 0.84)], [0.08, 0.13, 0.04], 5)

    # the perch: a dark disc with a ring of light, and three claws of armor around it
    spun(p, "Hardware", (0, 0, -6), (0, 0, -4.7), [(0, 3.4), (0.3, 3.4), (0.5, 2.9), (1, 2.5)], 32)
    spun(p, "Primary", (0, 0, -5.55), (0, 0, -5.0), ring(3.0, 3.45, 0.55, 0.12), 32)
    spun(p, "Accent", (0, 0, -5.04), (0, 0, -4.96), ring(3.14, 3.24, 0.08, 0.02), 32)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        e = V_((math.cos(a), math.sin(a), 0))
        t = V_((-math.sin(a), math.cos(a), 0))
        shell(
            p,
            "Hardware",
            [e * 3.0 + V_((0, 0, -5.4)), e * 3.75 + V_((0, 0, -4.8)), e * 3.55 + V_((0, 0, -3.95))],
            [(0.8, 0.45), (0.8, 0.5), (0.15, 0.12)],
            e + Zs,
            0,
            1,
            t,
            KEEL,
        )
    spun(p, "Glow", (0, 0, -4.75), (0, 0, -4.6), ring(1.75, 2.2, 0.15, 0.03), 32)
    # the body: an egg of night sky
    p.turned(
        "Glow",
        OW + V_((0, 0.1, -3.2)),
        OW + V_((0, -0.3, 2.4)),
        [(0, 0.1), (0.06, 0.75), (0.18, 1.35), (0.45, 1.82), (0.75, 1.6), (0.92, 0.9), (1, 0.5)],
        32,
    )
    # its own breast feathers, lifted off it
    for k in range(4):
        z = 1.5 - k * 1.05
        m = 7 if k % 2 else 6
        for i in range(m):
            a = math.pi * (-0.15 + 1.3 * i / (m - 1))
            e = V_((math.cos(a), math.sin(a), 0))
            r = [1.75, 2.0, 1.95, 1.55][k] + 0.24
            loose(
                featA,
                "Secondary" if (i + k) % 3 else "Primary",
                OW + e * r + V_((0, 0, z + 0.3)),
                V_((e.x * 0.25, e.y * 0.25, -1)),
                e,
                1.7,
                0.92,
                spine=(i + k) % 2 == 0,
            )
    for i in range(5):
        feather(
            p, "Primary", OW + V_(((i - 2) * 0.55, -1.6, -1.6)), ((i - 2) * 0.22, -0.75, -1.0), (0, -1, 0.7), 3.5 - 0.3 * abs(i - 2), 1.0
        )  # tail
    shell(
        p,
        "Primary",
        [OW + V_((0, -1.4, 2.6)), OW + V_((0, -2.35, 0.6)), OW + V_((0, -1.9, -1.8))],
        [(1.3, 0.6), (1.9, 0.9), (1.0, 0.5)],
        (0, -1, 0),
        0,
        1,
        X,
        KEEL,
    )
    # the head: two round dishes that meet in the middle
    p.turned("Hardware", HD + V_((0, 0, -1.2)), HD + V_((0, 0, 1.3)), [(0, 0.9), (0.3, 1.6), (0.7, 1.6), (1, 0.9)], 24)
    shell(
        p,
        "Primary",
        [HD + V_((0, 1.0, 1.5)), HD + V_((0, -0.6, 1.9)), HD + V_((0, -1.9, 0.4))],
        [(1.0, 0.4), (1.7, 0.7), (1.2, 0.5)],
        (0, -0.3, 1),
        0,
        1,
        X,
        KEEL,
    )
    b.spots["eyes"] = []
    for s in (1, -1):
        d = V_((s * 0.22, 1, 0)).normalized()
        c = HD + V_((s * 0.98, 1.15, 0.25))
        p.turned("Primary", c - d * 0.4, c + d * 0.5, [(0, 1.0), (0.5, 1.42), (1, 1.42), (1, 1.25), (0.6, 0.8)], 28)
        f = along(c, c + d)
        # slim dark feathers that radiate around the lamp
        for i in range(18):
            a = TAU * i / 18
            far = 1.5 if i % 2 else 1.32
            p.horn(
                "Primary",
                [f @ V_((math.cos(a) * r, math.sin(a) * r, z)) for r, z in ((0.86, 0.6), (1.1, 0.68), (far, 0.55))],
                [0.07, 0.11, 0.02],
                5,
            )
        p.turned("Accent", c + d * 0.3, c + d * 0.68, ring(0.79, 0.89, 0.38, 0.04), 28)
        dome = [(0, 0.8), (0.3, 0.77), (0.55, 0.67), (0.76, 0.52), (0.9, 0.35), (0.98, 0.18), (1, 0.02)]
        p.turned("Glow", c + d * 0.35, c + d * 0.82, dome, 28)
        # a stern brow over the top of the lamp, slanting down to the beak
        p.horn(
            "Hardware",
            [HD + V_((s * x, y, z)) for x, y, z in ((2.05, 1.5, 1.35), (1.25, 2.0, 0.95), (0.18, 2.12, 0.5))],
            [0.08, 0.27, 0.16],
            8,
        )
        b.spots["eyes"].append(list(c + d * 0.9))
        feather(p, "Primary", HD + V_((s * 0.75, 0.6, 1.5)), (s * 0.55, -0.15, 1.0), (0, 1, 0.2), 1.55, 0.75, 0.16)
        feather(p, "Primary", HD + V_((s * 0.5, 0.4, 1.6)), (s * 0.3, -0.2, 1.0), (0, 1, 0.2), 1.3, 0.6, 0.16)
        for i in range(3):
            feather(
                p,
                "Accent",
                HD + V_((s * (0.35 + 0.5 * i), 1.75 - 0.1 * i, 1.5 - 0.1 * i)),
                (s * 0.8, -0.1, 0.75 - 0.1 * i),
                (0, 1, 0.3),
                1.45 + 0.15 * i,
                0.36,
                0.12,
            )
    p.horn("Accent", [HD + V_(v) for v in ((0, 1.5, 0.35), (0, 2.25, 0.0), (0, 2.0, -0.8))], [0.42, 0.32, 0.03], 7, 0.8, X)
    # six loose feathers that follow the body's rows, points down
    for k, angle in enumerate((-8, 188, 30, 150, 235, 305)):
        a = math.radians(angle)
        e = V_((math.cos(a), math.sin(a), 0))
        r = 2.62 if k < 2 else 2.4
        loose(
            featA,
            "Primary" if k % 2 else "Secondary",
            OW + e * r + V_((0, 0, -1.0 - 0.45 * (k % 3))),
            (e.x * 0.2, e.y * 0.2, -1),
            e,
            1.5,
            0.66,
            spine=False,
        )
    # the bird is drawn in, so that the blades of its wings get the room to each side that the block has
    for q in (p, featA):
        for bm in q.mesh.values():
            for v in bm.verts:
                if v.co.z > -3.3:
                    v.co.x *= SLIM
    for line in DARK:
        for at in line:
            at.x *= SLIM
    # two slim guns held in gold talons
    for s in (1, -1):
        a = OW + V_((s * 1.0, -1.2, -3.0))
        c = OW + V_((s * 1.0, 5.2, -3.0))
        p.turned(
            "Hardware",
            a,
            c,
            [
                (0, 0.3),
                (0.04, 0.52),
                (0.36, 0.52),
                (0.38, 0.3),
                (0.62, 0.27),
                (0.63, 0.38),
                (0.68, 0.38),
                (0.69, 0.24),
                (0.9, 0.23),
                (0.91, 0.4),
                (0.99, 0.4),
                (1, 0.32),
                (1, 0.17),
                (0.93, 0.17),
            ],
            16,
        )
        for u in (0.4, 0.8):
            p.turned("Accent", a.lerp(c, u), a.lerp(c, u + 0.035), ring(0.2, 0.4, 0.22, 0.05), 14)
        for y in (-0.2, 0.55, 1.3):
            p.horn(
                "Accent",
                [OW + V_(v) for v in ((s * 1.0, y, -2.0), (s * 1.62, y + 0.15, -2.6), (s * 1.6, y + 0.25, -3.3), (s * 1.1, y + 0.3, -3.7))],
                [0.26, 0.24, 0.18, 0.03],
                6,
            )
        p.horn("Hardware", [OW + V_((s * 0.5, 0.2, -1.6)), OW + V_((s * 1.0, 0.4, -2.4))], [0.5, 0.34], 8)
    # wings: a dark arm with its armor, and nine long blades that hang free of it
    for s in (1, -1):
        W = OW + V_((s * 1.55, -0.3, 1.35))
        p.turned("Hardware", W + V_((0, -0.6, 0)), W + V_((0, 0.6, 0)), [(0, 0.45), (0.2, 0.62), (0.8, 0.62), (1, 0.45)], 16)
        p.horn("Hardware", [W, W + V_((s * 1.6, 0.2, 0.55)), W + V_((s * 2.9, 0.3, 0.3))], [0.5, 0.4, 0.2], 8)
        # x and z of the root, how far below level it points, and its length: a fan with the longest tips at the block's sides
        fan = [
            (2.5, 3.0, -2, 3.45),
            (2.3, 2.65, -15, 3.75),
            (2.1, 2.3, -28, 3.85),
            (1.9, 2.0, -41, 3.7),
            (1.7, 1.7, -54, 3.35),
            (1.45, 1.5, -68, 2.9),
        ]
        for i, (x, z, angle, L) in enumerate(fan):
            d = V_((s * math.cos(math.radians(angle)), -0.04, math.sin(math.radians(angle))))
            a = V_((s * x, W.y + 0.15 - 0.13 * (i % 2), z))
            L = min(L, (5.95 - x) / max(0.05, abs(d.x)))
            loose(featB, "Secondary", a, d, (0, 1, 0.1), L, 0.82)
        shell(
            p,
            "Primary",
            [W + V_((s * 0.1, 0.35, 0.6)), W + V_((s * 1.7, 0.55, 1.2)), W + V_((s * 3.2, 0.5, 0.65))],
            [(0.55, 0.3), (0.8, 0.45), (0.35, 0.2)],
            (0, 0.6, 1),
            0,
            1,
            Y,
            KEEL,
        )
    return b
