"""Drone of grade 2, Salvage: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.95, -3.15)
MESHES = {"Hardware.Fan": [("fan", None), ("keepfan", None)], **meshes()}
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("SalvageDrone", (12, 12, 12), PAINT, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.4):
        p.slab(
            ch,
            frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y),
            box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c),
            z1 - z0,
            min(0.18, c / 2),
        )

    def kept(b):
        """A node the plain game model keeps as it is ("keep..." names): for the numbers and the big new bolts."""
        return dict((n[0], n[1]) for n in b.nodes).get("keep") or b.node("keep", (0, 0, 0))

    def kept_plate(q, f, w, h, th=0.3, cut=0.35, r=0.33, ch="Ivory"):
        """A small adapter plate with four cheap bolt heads, for a kept node."""
        q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, cut), th, 0.08)
        n = (f.to_3x3() @ V(0, 0, 1)).normalized()
        for sx in (1, -1):
            for sy in (1, -1):
                o = f @ V(sx * (w / 2 - r * 1.45), sy * (h / 2 - r * 1.45), th - 0.04)
                spun(q, "Detail", o, o + n * 0.24, [(0, r), (0.6, r), (1, r * 0.6)], 6)

    def plain_number(q, f, text, h, ch="Hardware"):
        """The donor's number as whole bars (each over 0.6 studs, so the game model keeps them); one bar half gone."""
        w, t = h * 0.62, h * 0.17
        x = -(len(text) * (w + t) - t) / 2
        for n, c in enumerate(text):
            P = dict(
                a=(0, h / 2 - t, w, h / 2),
                g=(0, -t / 2, w, t / 2),
                d=(0, -h / 2, w, -h / 2 + t),
                f=(0, 0, t, h / 2),
                b=(w - t, 0, w, h / 2),
                e=(0, -h / 2, t, 0),
                c=(w - t, -h / 2, w, 0),
            )
            for i, k in enumerate(SEG[c]):
                x0, y0, x1, y1 = P[k]
                if n == 0 and i == 3:
                    x1 = x0 + 0.68
                q.slab(ch, f, box(x + x0, y0, x + x1, y1), 0.09 + 0.004 * i, 0.02)
            x += w + t * 1.5

    UP = V(0, 0, 1)

    def E(a):
        return V(math.cos(a), math.sin(a), 0)

    ZR = 3.9

    # ---- guard ring: four quarter hoops, each off another machine
    def quarter(ch, a0, a1):
        n = 16
        prof = [(5.0, -0.72), (5.55, -0.72), (5.72, -0.55), (5.72, 0.55), (5.55, 0.72), (5.0, 0.72), (4.82, 0.55), (4.82, -0.55)]
        p.loft(ch, F, [[tuple(E(a0 + (a1 - a0) * i / n) * r + V(0, 0, ZR + z)) for r, z in prof] for i in range(n + 1)], True)
        for k in (0.22, 0.5, 0.78):
            a = a0 + (a1 - a0) * k
            e = E(a)
            p.bolt(face_(e * 5.68 + V(0, 0, ZR), UP.cross(e), Z, e), 0, 0, 0, 0.2, "Detail")

    for i, ch in enumerate(("Secondary", "Primary", "Accent", "Primary")):
        quarter(ch, i * math.pi / 2 - math.radians(41), i * math.pi / 2 + math.radians(41))
    # joints: a bare adapter plate outside, a core inside, a doubled bracket down to the body
    for i, c in enumerate(("Primary", "Accent", "Secondary", "Primary")):
        a = math.pi / 4 + i * math.pi / 2
        e = E(a)
        t = UP.cross(e)
        p.bent("Hardware", [E(a - 0.09) * 5.25 + V(0, 0, ZR), e * 5.3 + V(0, 0, ZR), E(a + 0.09) * 5.25 + V(0, 0, ZR)], [0.9] * 3, 0.6, Z)
        kept_plate(kept(b), face_(e * 5.5 + V(0, 0, ZR), t, Z, e), 1.9, 1.75)
        root = V(1.75 if e.x > 0 else -1.75, 2.0 if e.y > 0 else -2.3, 0.6)
        twin_bracket(p, root, e * 4.95 + V(0, 0, ZR - 0.55), 0.5, t, 0.22, "Ivory", c)
    # ---- the rotor: a node of its own
    q = b.node("fan", (0, 0, ZR))
    for i in range(3):
        a = TAU * i / 3 + 0.5
        e = E(a)
        t = UP.cross(e)
        q.bent(
            "Hardware",
            [e * r + V(0, 0, 0) for r in (0.6, 1.6, 3.2, 4.45)],
            [0.8, 1.9, 2.3, 2.0],
            0.2,
            [t + UP * k for k in (0.3, 0.28, 0.2, 0.16)],
        )
        q.bent("Detail", [e * 4.2, e * 4.62], [2.05, 1.7], 0.28, t + UP * 0.16)
        q.bent("Hardware", [e * 0.5, e * 1.7], [0.7, 0.55], 0.42, t)
    spun(q, "Detail", (0, 0, -0.45), (0, 0, 0.75), [(0, 0.85), (0.25, 0.95), (0.55, 0.9), (0.6, 0.55), (0.85, 0.45), (1, 0.15)], 20)
    balance(b, "fan")
    # ---- motor mast: dark, ribbed, on a flange
    flange(p, (0, 0, 1.75), Z, 0.9, 1.9, 0.5, 8)
    spun(p, "Hardware", (0, 0, 1.9), (0, 0, 3.45), [(0, 1.15), (0.12, 1.3), (0.9, 1.2), (1, 0.7)], 24)
    for z in (2.25, 2.65, 3.05):
        spun(p, "Hardware", (0, 0, z - 0.11), (0, 0, z + 0.11), [(0, 1.25), (0.3, 1.5), (0.7, 1.5), (1, 1.25)], 24)
    spun(p, "Ivory", (0, 0, 3.3), (0, 0, 3.6), [(0, 0.5), (0.5, 0.45), (1, 0.4)], 12)
    # ---- body: a dark core clad in donors
    block("Hardware", -1.7, 1.7, -3.0, 2.7, -2.0, 1.2)
    # top: an orange hood in front, a white lid behind, an adapter between
    donor(
        p,
        "Primary",
        frame((0, 1.35, 1.2), X, Y),
        [(-2.0, -1.2), (2.0, -1.2), (2.0, 0.7), (1.2, 1.6), (-1.2, 1.6), (-2.0, 0.7)],
        0.42,
        2,
        2.6,
        0.55,
    )
    donor(p, "Secondary", frame((0, -1.85, 1.2), X, Y), box(-1.95, -1.35, 1.95, 1.35, 0.45), 0.42, holes=((-1.45, -0.85), (1.45, -0.85)))
    adapter(p, frame((0, -0.2, 1.4), X, Y), 3.2, 0.9, 0.3, 0.2, 0.18, (3, 2))
    # right: a white door skin with its number; left: an orange cover with ribs
    f = frame((1.7, -0.25, -0.4), Y, Z)
    donor(p, "Secondary", f, [(-2.9, -1.55), (2.1, -1.55), (3.0, -0.7), (3.0, 1.45), (-2.9, 1.45)], 0.5, holes=((-2.4, 1.0), (2.45, -0.45)))
    plain_number(kept(b), f @ Matrix.Translation((-0.45, -0.05, 0.48)), "29", 2.0)
    adapter(p, f @ Matrix.Translation((1.85, 0, 0.45)), 1.1, 2.4, 0.3, 0.25, 0.18, (2, 3))
    f = frame((-1.7, -0.25, -0.4), (0, -1, 0), Z)
    donor(p, "Primary", f, box(-2.9, -1.55, 2.9, 1.45, 0.55), 0.5, 3, 4.2, 0.72, ((-2.45, 1.0), (2.45, -1.1)))
    # back: a sea green fuel can, strapped on
    donor(p, "Accent", frame((0, -3.0, -0.4), X, Z), box(-1.9, -1.55, 1.9, 1.5, 0.55), 1.15, 2, 2.6, 0.6)
    spun(p, "Ivory", (-0.9, -3.55, 1.0), (-0.9, -3.55, 1.75), [(0, 0.42), (0.5, 0.36), (0.55, 0.5), (1, 0.46)], 12)
    braid(p, [(0.9, -3.6, 1.05), (1.2, -3.0, 1.95), (0.9, -1.6, 2.05), (0.5, -0.5, 1.9)], 0.2, "Ivory", "Hardware")
    # nose: a bare plate with a dark lens in a bright rim
    f = frame((0, 2.7, -0.35), (-1, 0, 0), Z)
    if Vector(f.col[2][:3]).y < 0:
        f = frame((0, 2.7, -0.35), X, Z)
    adapter(p, f, 3.4, 2.7, 0.45, 0.55, 0.2, (2, 2))
    spun(p, "Ivory", (0, 3.05, -0.25), (0, 3.7, -0.25), [(0, 1.0), (0.3, 1.05), (0.75, 0.95), (1, 0.85)], 24)
    spun(p, "Hardware", (0, 3.5, -0.25), (0, 3.92, -0.25), [(0, 0.72), (0.55, 0.7), (0.85, 0.48), (1, 0.15)], 24)
    tube(p, "Detail", [(3.68, 0.68), (3.68, 0.9), (3.76, 0.98), (3.9, 0.92), (3.9, 0.68)], 24, Matrix.Translation((0, 0, -0.25)))
    # belly: a sea green pan
    donor(p, "Accent", frame((0, -0.6, -2.0), X, (0, -1, 0)), box(-1.9, -2.3, 1.9, 2.3, 0.6), 0.42, holes=((-1.4, 1.8), (1.4, -1.8)))
    # straps round the body
    for y, s in ((-2.35, 1), (1.6, -1)):
        strap(
            p,
            [
                (-2.3, y, -1.7),
                (-2.3, y, 1.1),
                (-1.6, y, 1.75),
                (1.6, y, 1.75),
                (2.3, y, 1.1),
                (2.3, y, -1.7),
                (1.6, y, -2.5),
                (-1.6, y, -2.5),
            ],
            Y,
            0.55,
            0.18,
        )
        ratchet(p, (s * 1.0, y, 1.85), X, Z, 0.55)
    # ---- the gun under the nose
    flange(p, (0, 1.2, -2.6), Z, 0.4, 1.1, 0.4, 6)
    block("Primary", -0.85, 0.85, -0.2, 2.9, -3.75, -2.7, 0.3)
    adapter(p, frame((0.85, 1.35, -3.22), Y, Z), 2.4, 0.95, 0.22, 0.2, 0.15, (3, 2))
    spun(p, "Hardware", (0, 2.8, -3.22), (0, 5.55, -3.22), [(0, 0.65), (0.3, 0.65), (0.34, 0.44), (1, 0.42)], 14)
    flange(p, (0, 3.05, -3.22), Y, 0.35, 0.8, 0.36, 6)
    spun(
        p,
        "Ivory",
        (0, 4.9, -3.22),
        (0, 5.95, -3.22),
        [(0, 0.46), (0.15, 0.7), (0.45, 0.7), (0.5, 0.52), (0.62, 0.7), (0.92, 0.7), (1, 0.46)],
        14,
    )
    spun(p, "Hardware", (0, 5.93, -3.22), (0, 5.99, -3.22), [(0, 0.24), (1, 0.2)], 10)
    block("Accent", -2.0, -0.85, -0.1, 2.1, -3.9, -2.55, 0.25)
    block("Ivory", -2.05, -0.8, 0.7, 1.25, -3.96, -2.49, 0.1)
    braid(p, [(-1.4, 2.1, -3.0), (-1.3, 2.8, -2.6), (-0.7, 2.9, -2.75), (-0.4, 2.7, -3.0)], 0.18, "Ivory", "Hardware")
    # ---- two landing skids, from two machines
    for s, ch, other in ((1, "Primary", "Ivory"), (-1, "Accent", "Ivory")):
        x = s * 3.0
        pipe(p, other, [(x, -4.4, -5.0), (x, -3.6, -5.5), (x, 3.2, -5.5), (x, 4.3, -5.15), (x, 4.95, -4.4)], 0.36, 10, 3)
        spun(p, ch, (x, -2.9, -5.5), (x, 2.6, -5.5), [(0, 0.38), (0.04, 0.5), (0.96, 0.5), (1, 0.38)], 14)
        for y, root in ((-2.0, -1.9), (1.3, 0.2)):
            twin_bracket(p, (s * 1.45, root, -2.2), (x, y, -5.2), 0.45, Y, 0.2, "Ivory", ch)
            spun(p, "Hardware", (x, y - 0.5, -5.5), (x, y + 0.5, -5.5), [(0, 0.55), (0.2, 0.66), (0.8, 0.66), (1, 0.55)], 14)
            p.bolt(face_((x + s * 0.66, y, -5.5), Y, Z, (s, 0, 0)), 0, 0, 0, 0.2, "Detail")
    for ch, n, s in (("Primary", 24, 3), ("Secondary", 16, 5), ("Accent", 16, 8)):
        chips(p, n, s, ch, 0.6)
    look(b, **MAT)
    return b
