"""Street drone, "Pigeon". A courier quadcopter with a strapped delivery bag and a gun in it. y forward, z up"""

from kit.specials import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#10b3ad",
    Secondary="#262b33",
    Accent="#ff7410",
    Hardware="#141519",
    Detail="#bfc5cb",
    Ivory="#eef2f3",
    Red="#d8262a",
    Copper="#d0773c",
    Gold="#f0b52a",
)
MESHES = meshes({"Secondary.HaloA": [("cam", None), ("lens", None)]})
GLOW = "#ffc4da"


def signs(co, _no):
    """The glyphs on the two parcel signs are pale, and every other light is deep pink."""
    on_sign = abs(co.x) > 0.37 and abs(co.x) < 0.6 and abs(co.y) < 2 and (co.z > 1.6 or -5.1 < co.z < -3.85)
    return (1.0, 1.0, 1.0) if on_sign else (0.34, 0.17, 0.3)


SHADES = {"Glow": signs}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("StreetDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V3 = lambda *a: Vector(a)

    def line(q, ch, pts, r, sm=4, sides=6):
        return pipe(q, ch, pts, r, sides, sm)

    def knot(q, ch, c, r, n=8):
        c = Vector(c)
        spun(
            q, ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.25), (0.2, r * 0.8), (0.5, r), (0.8, r * 0.8), (1, r * 0.25)], n
        )

    def ztube(q, ch, c, prof, n=48, a0=0.0, a1=None):
        """A lathed ring about a vertical axis through c, from (height, radius) points."""
        q.loft(
            ch,
            F,
            [
                [(c[0] + math.cos(TAU * i / n) * r, c[1] + math.sin(TAU * i / n) * r, c[2] + z) for i in range(n)]
                for z, r in prof + prof[:1]
            ],
            False,
        )

    def zarc(q, ch, c, r0, r1, z0, z1, a0, a1, n=8):
        arc(q, ch, Matrix.Translation(c), r0, r1, a0, a1, z0, z1, 0.06, n)

    def screw(at, nrm, u, r=0.12, q=None):
        (q or p).bolt(face(at, u, Vector(nrm).cross(Vector(u)), nrm), 0, 0, 0, r)

    RO, RI, DZ = 2.12, 1.72, 0.75
    DUCTS = [(3.8, 3.6), (-3.8, 3.6), (-3.8, -3.6), (3.8, -3.6)]
    # ---- four ducted rotors
    for k, (x, y) in enumerate(DUCTS):
        c = V3(x, y, DZ)
        out = math.atan2(y, x)
        ztube(
            p,
            "Primary",
            c,
            [(-0.55, RI + 0.12), (-0.62, RO - 0.2), (-0.4, RO), (0.38, RO), (0.6, RO - 0.14), (0.66, RI + 0.12), (0.5, RI)],
            56,
        )
        ztube(
            p,
            "Hardware",
            c,
            [(0.52, RI - 0.02), (0.3, RI - 0.06), (-0.5, RI - 0.02), (-0.55, RI + 0.14), (0.0, RI + 0.12), (0.5, RI + 0.14)],
            48,
        )
        ztube(p, "Hardware", c, [(0.56, RI + 0.06), (0.76, RI + 0.14), (0.72, RI + 0.3), (0.58, RI + 0.32)], 48)
        ztube(p, "Ivory", c, [(-0.14, RO - 0.02), (-0.14, RO + 0.06), (0.1, RO + 0.06), (0.1, RO - 0.02)], 48)
        for j in range(3):
            a = out - 0.9 + j * 0.9
            zarc(p, "Accent", c, RO - 0.05, RO + 0.1, -0.46, -0.2, a - 0.3, a + 0.3)
        for j in range(8):
            a = TAU * j / 8 + out + 0.39
            e = V3(math.cos(a), math.sin(a), 0)
            zarc(p, "Secondary", c, RO - 0.08, RO + 0.09, 0.18, 0.46, a - 0.13, a + 0.13, 3)
            screw(c + e * (RO + 0.1) + V3(0, 0, 0.32), e, Z, 0.09)
        # nav lamp on the outside
        e = V3(math.cos(out), math.sin(out), 0)
        spun(p, "Hardware", c + e * (RO - 0.05) + V3(0, 0, -0.02), c + e * (RO + 0.22), [(0, 0.34), (0.6, 0.34), (1, 0.28)], 12)
        spun(b.node(f"nav{k}", tuple(c + e * (RO + 0.2)), None, 0), "Glow", (0, 0, 0), e * 0.22, [(0, 0.24), (0.6, 0.18), (1, 0.04)], 10)
        ztube(
            b.node(f"led{k}", tuple(c), None, 0),
            "Glow",
            (0, 0, 0),
            [(-0.62, RI + 0.16), (-0.74, RI + 0.2), (-0.74, RI + 0.36), (-0.62, RI + 0.4)],
            56,
        )
        # motor on three stator blades, its wires, and a guard ring over the blades
        spun(p, "Hardware", c + V3(0, 0, -0.6), c + V3(0, 0, -0.12), [(0, 0.3), (0.3, 0.55), (1, 0.55)], 20)
        spun(p, "Copper", c + V3(0, 0, -0.14), c + V3(0, 0, 0.04), [(0, 0.46), (1, 0.46)], 20)
        for j in range(10):
            a = TAU * j / 10
            line(
                p,
                "Hardware",
                [c + V3(math.cos(a) * 0.5, math.sin(a) * 0.5, -0.14), c + V3(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.04)],
                0.06,
                1,
                4,
            )
        for j in range(3):
            a = out + math.pi + TAU * j / 3
            e = V3(math.cos(a), math.sin(a), 0)
            p.bent(
                "Detail",
                [c + e * 0.4 + V3(0, 0, -0.45), c + e * (RI + 0.08) + V3(0, 0, -0.42)],
                [0.34, 0.24],
                0.1,
                V3(-e.y, e.x, 0.5),
                0.02,
            )
        r_ = b.node(f"rot{k}", tuple(c + V3(0, 0, 0.2)), None, 0.01)
        s = 1 if k % 2 == 0 else -1
        spun(r_, "Detail", (0, 0, -0.18), (0, 0, 0.24), [(0, 0.4), (0.6, 0.4), (1, 0.26)], 16)
        spun(r_, "Accent", (0, 0, 0.2), (0, 0, 0.46), [(0, 0.2), (0.5, 0.17), (1, 0.03)], 10)
        for j in range(3):
            a = TAU * j / 3 + k
            e = V3(math.cos(a), math.sin(a), 0)
            t = V3(-e.y, e.x, 0) * s
            rs = [0.3, 0.65, 1.05, 1.4, 1.6]
            ws = [0.28, 0.55, 0.5, 0.36, 0.14]
            r_.bent(
                "Ivory",
                [e * r + t * (0.12 * math.sin(r * 1.8)) for r in rs],
                ws,
                0.06,
                [t * 0.93 + V3(0, 0, 0.36 - 0.12 * i * 0.5) for i in range(5)],
                0.015,
            )
            r_.bent(
                "Accent",
                [e * r + t * (0.12 * math.sin(r * 1.8)) for r in (1.28, 1.45, 1.6)],
                [0.43, 0.34, 0.18],
                0.09,
                t * 0.93 + V3(0, 0, 0.18),
                0.015,
            )
        b.spots.setdefault("ducts", []).append(list(c))
    # ---- the folding arms: two carbon tubes to each duct, a hinge with an orange lock lever
    for k, (x, y) in enumerate(DUCTS):
        sx, sy = math.copysign(1, x), math.copysign(1, y)
        root = V3(sx * 1.35, sy * 1.55, 0.55)
        e = V3(x, y, 0) - V3(root.x, root.y, 0)
        L = e.length
        e.normalize()
        t = V3(-e.y, e.x, 0)
        end = root + e * (L - RO + 0.25)
        hinge = root + e * 0.75
        for s in (-1, 1):
            line(p, "Hardware", [root + t * s * 0.3, end + t * s * 0.34], 0.2, 1, 10)
        for d, w in ((0.05, 0.72), (0.95, 0.62)):
            m = root + e * (d + 0.2)
            p.slab("Primary", frame(m + V3(0, 0, -0.34), t, e), box(-w, -0.22, w, 0.22, 0.12), 0.68, 0.08)
        spun(
            p,
            "Detail",
            hinge + V3(0, 0, -0.55),
            hinge + V3(0, 0, 0.55),
            [(0, 0.2), (0.08, 0.34), (0.2, 0.34), (0.24, 0.22), (0.76, 0.22), (0.8, 0.34), (0.92, 0.34), (1, 0.2)],
            12,
        )
        p.bent(
            "Accent",
            [hinge + V3(0, 0, 0.46), hinge + e * 0.5 + V3(0, 0, 0.58), hinge + e * 1.0 + V3(0, 0, 0.42)],
            [0.34, 0.34, 0.42],
            0.12,
            t,
            0.03,
        )
        p.slab("Secondary", frame(end + V3(0, 0, -0.45), t, e), box(-0.62, -0.22, 0.62, 0.3, 0.14), 0.85, 0.1)
        for s in (-1, 1):
            screw(end + t * s * 0.42 + V3(0, 0, 0.4), Z, X, 0.1)
        line(
            p,
            "Red" if k % 2 == 0 else "Gold",
            [root + V3(0, 0, 0.25), root + e * 0.9 + t * 0.15 + V3(0, 0, 0.62), root + e * 1.6 + V3(0, 0, 0.24), end + V3(0, 0, 0.2)],
            0.07,
            5,
        )
        line(p, "Hardware", [root + V3(0, 0, -0.2), root + e * 1.0 - t * 0.2 + V3(0, 0, -0.55), end + V3(0, 0, -0.25)], 0.09, 5)
    # ---- the deck: a carbon plate, frame rails, two batteries under straps, GPS puck and whip aerials
    p.slab("Secondary", frame((0, 0, 0.32), X, Y), box(-1.85, -2.85, 1.85, 2.55, 0.7), 0.3, 0.08)
    p.slab("Primary", frame((0, 0, 0.62), X, Y), box(-1.55, -2.55, 1.55, 2.2, 0.6), 0.24, 0.1)
    for x in (-1.68, 1.68):
        line(p, "Detail", [(x, -2.3, 0.75), (x, 2.0, 0.75)], 0.11, 1)
        for y in (-2.0, -0.7, 0.6, 1.7):
            spun(p, "Hardware", (x, y, 0.55), (x, y, 0.9), [(0, 0.19), (1, 0.17)], 8)
    for x in (-0.82, 0.82):
        p.slab("Accent" if x > 0 else "Ivory", frame((x, -2.0, 0.86), X, Y), box(-0.58, -0.75, 0.58, 0.75, 0.14), 0.55, 0.1)
        p.slab("Hardware", frame((x, -2.0, 0.84), X, Y), box(-0.66, -0.18, 0.66, 0.18, 0.06), 0.65, 0.04)
        p.slab("Gold", frame((x, -2.35, 1.4), X, Y), box(-0.35, -0.14, 0.35, 0.14, 0.03), 0.05, 0.01)
        line(p, "Red", [(x * 0.6, -1.3, 1.2), (x * 0.9, -0.95, 1.45), (x * 0.5, -0.6, 0.95)], 0.08)
        line(p, "Hardware", [(x * 1.2, -1.3, 1.1), (x * 1.5, -0.9, 1.35), (x * 1.1, -0.55, 0.9)], 0.08)
    spun(p, "Detail", (0, 1.9, 0.85), (0, 1.9, 1.5), [(0, 0.14), (1, 0.12)], 8)
    spun(p, "Ivory", (0, 1.9, 1.45), (0, 1.9, 1.85), [(0, 0.42), (0.3, 0.58), (0.7, 0.5), (1, 0.18)], 20)
    ztube(p, "Accent", (0, 1.9, 1.56), [(-0.05, 0.55), (-0.05, 0.62), (0.05, 0.62), (0.05, 0.55)], 20)
    for s in (-1, 1):
        line(p, "Hardware", [(s * 1.2, -2.7, 0.7), (s * 1.6, -3.4, 2.1), (s * 1.75, -3.7, 3.1)], 0.07, 3)
        knot(p, "Accent", (s * 1.75, -3.7, 3.15), 0.2)
        spun(p, "Detail", (s * 1.2, -2.7, 0.55), (s * 1.3, -2.87, 0.95), [(0, 0.2), (0.5, 0.2), (1, 0.12)], 8)
        p.vent(face((s * 1.0, 0.95, 0.86), X, Y, Z), 0.9, 0.9, 5)

    # ---- the sign light on top: a lit box on two posts, with a speeding parcel on both faces
    def sign(name, cz, cy, hw, hh, th, under=False):
        q = b.node(name, (0, cy, cz), None, 0)
        g = b.node(name + "g", (0, cy, cz), None, 0)
        body = [(-hw, -hh), (hw, -hh), (hw, hh * 0.55), (hw * 0.68, hh), (-hw * 0.68, hh), (-hw, hh * 0.55)]
        if under:
            body = [(x, -z) for x, z in body][::-1]
        q.slab("Glow", frame((-th / 2, 0, 0), Y, Z), body, th, 0.12)
        rim = [Vector((0, x, z)) for x, z in body]
        for s in (-1, 1):
            line(p, "Hardware", [V3(s * th / 2, cy, cz) + v for v in rim + rim[:1]], 0.14, 1, 8)
            line(p, "Ivory", [V3(s * (th / 2 + 0.04), cy, cz) + v * 0.86 for v in rim + rim[:1]], 0.045, 1, 5)
            for v in rim:
                knot(p, "Accent", V3(s * (th / 2 + 0.1), cy, cz) + v, 0.14, 6)
            x0 = s * (th / 2 + 0.03)
            G = lambda y, z, w, h_: g.slab("Glow", frame((x0 - 0.04, y, z), Y, Z), box(-w / 2, -h_ / 2, w / 2, h_ / 2, 0.02), 0.08, 0.015)
            u = hh * 0.95
            my = 0.42 * s * hw / 1.5 * 1.0
            for dz, hz in ((u * 0.42, u * 0.12), (-u * 0.42, u * 0.12)):
                G(my, dz, u * 0.95, hz)
            for dy in (-u * 0.42, u * 0.42):
                G(my + dy, 0, u * 0.12, u * 0.9)
            G(my, u * 0.12, u * 0.8, u * 0.1)
            G(my, u * 0.72, u * 0.5, u * 0.1)
            G(my - u * 0.2, u * 0.6, u * 0.1, u * 0.3)
            G(my + u * 0.2, u * 0.6, u * 0.1, u * 0.3)
            G(my, -u * 0.12, u * 0.22, u * 0.22)
            for i, (dz, ln) in enumerate(((u * 0.34, 0.9), (0, 1.25), (-u * 0.34, 0.75))):
                G(my - s * (u * 0.5 + 0.25 + ln * hw / 3.6), dz, ln * hw / 1.8, u * 0.12)
        for y in (-hw * 0.55, hw * 0.55):
            line(
                p,
                "Detail",
                [(0, cy + y, cz - hh if not under else cz + hh), (0, cy + y, cz - hh - 0.55 if not under else cz + hh + 0.5)],
                0.14,
                1,
                8,
            )

    sign("top", 2.55, -0.15, 1.65, 0.82, 0.7)

    # ---- the bag: an insulated box, open at the front, strapped under the deck
    def rrect(w, z0, z1, c, y):
        return [(x, y, z) for x, z in box(-w, z0, w, z1, c)]

    BZ0, BZ1, BW = -3.25, 0.22, 1.95
    p.loft(
        "Secondary",
        F,
        [
            rrect(BW - 0.25, BZ0 + 0.25, BZ1 - 0.25, 0.45, -2.85),
            rrect(BW, BZ0, BZ1, 0.45, -2.55),
            rrect(BW, BZ0, BZ1, 0.45, 2.35),
            rrect(BW - 0.1, BZ0 + 0.1, BZ1 - 0.1, 0.45, 2.55),
            rrect(BW - 0.32, BZ0 + 0.32, BZ1 - 0.32, 0.3, 2.55),
            rrect(BW - 0.36, BZ0 + 0.36, BZ1 - 0.36, 0.3, -0.6),
        ],
    )
    p.loop("Detail", [V3(x, 2.57, z) for x, y, z in rrect(BW - 0.25, BZ0 + 0.25, BZ1 - 0.25, 0.36, 0)], 0.11, 8)
    p.slab("Hardware", frame((0, -0.55, 0), Z, X), box(BZ0 + 0.4, -BW + 0.4, BZ1 - 0.4, BW - 0.4, 0.25), 0.12, 0.03)
    for x, s in ((-BW, -1), (BW, 1)):
        f = face((x, -0.1, -1.5), Y, Z, (s, 0, 0))
        p.slab("Primary", f, box(-2.15, -1.3, 2.15, 1.3, 0.35), 0.14, 0.05)
        p.band("Ivory", f, box(-2.15, -1.3, 2.15, 1.3, 0.35), 0.1, 0.26, 0.12, 0.08)
        for y in (-1.45, 1.45):
            p.slab("Accent", face((x + s * 0.14, -0.1 + y, -1.5), Y, Z, (s, 0, 0)), box(-0.3, -1.78, 0.3, 1.78, 0.05), 0.14, 0.03)
        for y in (-1.45, 1.45):
            p.slab("Hardware", face((x + s * 0.26, -0.1 + y, -0.75), Y, Z, (s, 0, 0)), box(-0.42, -0.28, 0.42, 0.28, 0.1), 0.2, 0.05)
            p.slab("Detail", face((x + s * 0.44, -0.1 + y, -0.75), Y, Z, (s, 0, 0)), box(-0.2, -0.12, 0.2, 0.12, 0.04), 0.07, 0.02)
            for z in (-0.15, -2.85):
                p.slab("Ivory", face((x + s * 0.27, -0.1 + y, z), Y, Z, (s, 0, 0)), box(-0.3, -0.09, 0.3, 0.09), 0.05, 0.01)
        g = face((x + s * 0.14, -0.1, -1.5), Y, Z, (s, 0, 0))
        for i in range(3):
            p.slab(
                "Ivory",
                g @ Matrix.Translation((-0.45 + i * 0.45, 0, 0)),
                [(-0.3, -0.55), (-0.05, -0.55), (0.3, 0), (-0.05, 0.55), (-0.3, 0.55), (0.05, 0)]
                if (g.to_3x3() @ Vector((1, 0, 0))).y > 0
                else [(0.3, -0.55), (-0.05, 0), (0.3, 0.55), (0.05, 0.55), (-0.3, 0), (0.05, -0.55)],
                0.1,
                0.02,
            )
    # back pocket, label and a small patch on the back
    p.slab("Primary", frame((0, -2.83, -1.65), X, Z), box(-1.35, -1.0, 1.35, 0.9, 0.25), 0.2, 0.06) if False else None
    f = face((0, -2.84, -1.55), X, Z, (0, -1, 0))
    p.slab("Primary", f, box(-1.45, -1.15, 1.45, 1.15, 0.3), 0.18, 0.06)
    label(p, f @ Matrix.Translation((0, 0.1, 0.16)), 1.8, 1.1, "Ivory", 4, 5)
    stripes(p, f @ Matrix.Translation((0, -0.85, 0.2)), 2.5, 0.34, 6, "Accent")
    # zip: teeth along the top and down the sides of the mouth, with two pulls
    for s in (-1, 1):
        for i in range(30):
            y = -2.3 + i * 0.158
            p.slab(
                "Detail",
                frame((s * 1.55, y, BZ1 - 0.03), X, Y),
                box(-0.13 if i % 2 else -0.07, -0.04, 0.07 if i % 2 else 0.13, 0.04),
                0.11,
                0.015,
            )
        p.slab("Hardware", frame((s * 1.55, 0, BZ1 - 0.05), X, Y), box(-0.2, -2.4, 0.2, 2.45), 0.06, 0.01)
        p.bent(
            "Accent",
            [(s * 1.55, 2.1, BZ1 + 0.12), (s * 1.75, 2.35, BZ1 + 0.2), (s * 2.12, 2.45, -0.1), (s * 2.2, 2.45, -0.55)],
            [0.16, 0.2, 0.3, 0.34],
            0.08,
            V3(0, 1, 0),
            0.02,
        )

    # the flap, unzipped and flipped up, silver foil inside
    def flap(q, ch, inset, off):
        hinge = V3(0, 2.6, BZ1 - 0.1)
        d = V3(0, 0.66, 0.75).normalized()
        n = V3(0, -d.z, d.y)
        q.slab(
            ch,
            frame(hinge + n * off, (1, 0, 0), d),
            [
                (-1.82 + inset, inset),
                (1.82 - inset, inset),
                (1.82 - inset, 1.55 - inset),
                (1.4 - inset, 1.95 - inset),
                (-1.4 + inset, 1.95 - inset),
                (-1.82 + inset, 1.55 - inset),
            ],
            0.16,
            0.05,
        )

    flap(p, "Secondary", 0, -0.02)
    flap(p, "Secondary", 0.2, -0.1)
    flap(p, "Primary", 0.24, 0.14)
    flap(p, "Accent", 0.7, 0.26)
    fd = V3(0, 0.66, 0.75).normalized()
    fn = V3(0, -fd.z, fd.y)

    def onflap(x, v):
        return V3(0, 2.6, BZ1 - 0.1) + fd * v + V3(x, 0, 0) - fn * 0.14

    for k in range(-3, 4):
        for s_ in (1, -1):
            x0, x1 = max(-1.55, k * 0.55 - 0.7), min(1.55, k * 0.55 + 0.7)
            if x1 - x0 > 0.3:
                line(
                    p,
                    "Detail",
                    [onflap(x0 * s_, 0.28 + (x0 - (k * 0.55 - 0.7))), onflap(x1 * s_, 0.28 + (x1 - (k * 0.55 - 0.7)))],
                    0.035,
                    1,
                    4,
                )
    line(
        p,
        "Accent",
        [onflap(-1.6, 0.22), onflap(-1.6, 1.5), onflap(-1.25, 1.75), onflap(1.25, 1.75), onflap(1.6, 1.5), onflap(1.6, 0.22)],
        0.09,
        1,
        6,
    )
    for x in (-1.2, 1.2):
        line(p, "Hardware", [(x, 2.6, BZ1 - 0.1), (x * 1.01, 2.66, BZ1 - 0.02)], 0.2, 1, 10)
    # the gun in the bag: a receiver, a slotted shroud, the barrel out of the mouth, and a belt
    GZ = -1.65
    p.slab("Hardware", frame((0, -0.5, GZ), X, Z), box(-0.75, -0.75, 0.75, 0.7, 0.2), 2.6, 0.12)
    p.slab("Detail", frame((0, 2.0, GZ), X, Z), box(-0.85, -0.85, 0.85, 0.8, 0.25), 0.32, 0.08)
    boltring(p, (0, 2.34, GZ), X, Z, 0.72, 6, 0.1)
    spun(p, "Hardware", (0, 2.3, GZ), (0, 5.55, GZ), [(0, 0.3), (1, 0.27)], 16)
    spun(p, "Secondary", (0, 2.3, GZ), (0, 4.35, GZ), [(0, 0.56), (0.05, 0.62), (0.12, 0.5), (0.88, 0.5), (0.93, 0.6), (1, 0.52)], 20)
    for j in range(5):
        for an in range(6):
            a = TAU * an / 6 + 0.3
            p.slab(
                "Hardware",
                face(
                    (math.cos(a) * 0.48, 2.75 + j * 0.3, GZ + math.sin(a) * 0.48),
                    (-math.sin(a), 0, math.cos(a)),
                    Y,
                    (math.cos(a), 0, math.sin(a)),
                ),
                box(-0.09, -0.09, 0.09, 0.09, 0.05),
                0.05,
                0.01,
            )
    for y in (4.5, 4.7):
        tube(p, "Detail", [(y, 0.28), (y, 0.4), (y + 0.09, 0.4), (y + 0.09, 0.28)], 16, Matrix.Translation((0, 0, GZ)))
    spun(p, "Detail", (0, 5.15, GZ), (0, 5.75, GZ), [(0, 0.3), (0.12, 0.48), (0.85, 0.48), (1, 0.36)], 14)
    tube(p, "Accent", [(5.3, 0.46), (5.3, 0.53), (5.5, 0.53), (5.5, 0.46)], 14, Matrix.Translation((0, 0, GZ)))
    spun(p, "Hardware", (0, 5.7, GZ), (0, 5.82, GZ), [(0, 0.22), (1, 0.2)], 12)
    for i in range(8):
        a = i / 7
        at = V3(0.78 + 0.42 * math.sin(a * 2.6), 1.75 - a * 0.1, GZ + 0.3 - a * 1.45)
        spun(p, "Gold", at + V3(0, -0.45, 0), at + V3(0, 0.35, 0), [(0, 0.14), (0.1, 0.17), (0.18, 0.13), (0.25, 0.17), (1, 0.15)], 8)
        spun(p, "Copper", at + V3(0, 0.33, 0), at + V3(0, 0.68, 0), [(0, 0.12), (1, 0.01)], 8)
    # two parcels stowed behind it
    for x, z, c in ((-1.05, -2.45, "Accent"), (-1.0, -0.85, "Ivory")):
        p.slab(c, frame((x, 0.7, z), X, Z), box(-0.42, -0.42, 0.42, 0.42, 0.08), 1.2, 0.08)
        p.slab("Hardware", frame((x, 1.9, z), X, Z), box(-0.08, -0.44, 0.08, 0.44), 0.05, 0.01)
    # straps that hold the bag to the deck
    for y in (-1.55, 1.35):
        for s in (-1, 1):
            line(p, "Accent", [(s * 2.14, y, -0.2), (s * 2.1, y, 0.35), (s * 1.7, y, 0.9), (s * 1.1, y, 0.95)], 0.16, 2)
            spun(p, "Detail", (s * 1.12, y, 0.82), (s * 1.12, y, 1.12), [(0, 0.24), (1, 0.2)], 8)
    # ---- under the bag: rails, the second sign, the gimbal camera
    for x in (-1.45, 1.45):
        line(p, "Detail", [(x, -2.5, -3.42), (x, 2.3, -3.42)], 0.14, 1, 8)
        for y in (-2.3, -0.6, 1.1, 2.1):
            p.slab("Hardware", frame((x, y, -3.56), X, Y), box(-0.26, -0.16, 0.26, 0.16, 0.06), 0.36, 0.05)
        ln = b.node(f"neon{'R' if x > 0 else 'L'}", (x * 1.22, 0, -3.3), None, 0)
        pipe(ln, "Glow", [(0, -2.45, 0), (0, 2.3, 0)], 0.11, 6, 1)
        for y in (-2.45, 2.3):
            knot(p, "Hardware", (x * 1.22, y, -3.3), 0.2)
    sign("low", -4.45, -1.25, 1.35, 0.6, 0.66, under=True)
    g = b.node("lowb", (0, -1.25, -5.1), None, 0)
    for x, y, w, h in (
        (0, 0.42, 0.5, 0.1),
        (0, -0.42, 0.5, 0.1),
        (-0.24, 0, 0.1, 0.9),
        (0.24, 0, 0.1, 0.9),
        (0, 0, 0.1, 0.9),
        (0, -0.72, 0.1, 0.4),
        (-0.2, -0.85, 0.1, 0.5),
        (0.2, -0.66, 0.1, 0.28),
    ):
        g.slab("Glow", frame((x, y, -0.02), X, Y), box(-w / 2, -h / 2, w / 2, h / 2), 0.09, 0.015)
    p.slab("Hardware", frame((0, -1.25, -5.14), X, Y), box(-0.45, -1.2, 0.45, 0.75, 0.2), 0.1, 0.03)
    CY = 1.75
    spun(p, "Hardware", (0, CY, -3.3), (0, CY, -3.75), [(0, 0.75), (0.4, 0.75), (0.5, 0.5), (1, 0.46)], 20)
    boltring(p, (0, CY, -3.4), X, Y, 0.9, 4, 0.1)
    cm = b.node("cam", (0, CY, -3.8), None, 0.02)
    spun(cm, "Detail", (0, 0, 0), (0, 0, -0.22), [(0, 0.55), (1, 0.5)], 20)
    for s in (-1, 1):
        cm.bent(
            "Primary",
            [(s * 0.2, 0, -0.18), (s * 0.85, 0, -0.28), (s * 0.95, 0, -0.75), (s * 0.92, 0, -1.2)],
            [0.5, 0.48, 0.46, 0.5],
            0.18,
            V3(0, 1, 0),
            0.04,
        )
        spun(cm, "Accent", (s * 0.7, 0, -1.2), (s * 1.14, 0, -1.2), [(0, 0.32), (0.7, 0.32), (1, 0.22)], 14)
    cm.slab("Secondary", frame((0, -0.62, -1.2), X, Z), box(-0.68, -0.55, 0.68, 0.55, 0.28), 1.2, 0.14)
    spun(cm, "Hardware", (0, 0.55, -1.2), (0, 1.25, -1.2), [(0, 0.5), (0.2, 0.5), (0.25, 0.44), (0.7, 0.44), (0.75, 0.54), (1, 0.52)], 24)
    tube(cm, "Accent", [(1.2, 0.4), (1.2, 0.5), (1.3, 0.5), (1.3, 0.4)], 20, Matrix.Translation((0, 0, -1.2)))
    spun(cm, "Detail", (0.42, 0.5, -0.78), (0.42, 0.8, -0.78), [(0, 0.2), (1, 0.17)], 10)
    for k in range(3):
        cm.slab("Detail", frame((0, -0.45 + k * 0.22, -0.66), X, Y), box(-0.45, -0.05, 0.45, 0.05), 0.07, 0.015)
    lens = b.node("lens", (0, CY, -3.8), None, 0)
    spun(lens, "Ivory", (0, 1.2, -1.2), (0, 1.34, -1.2), [(0, 0.38), (0.6, 0.3), (1, 0.1)], 20)
    line(p, "Hardware", [(0.5, CY - 0.4, -3.5), (1.2, CY - 1.0, -3.9), (0.75, CY - 0.5, -4.55), (0.4, CY - 0.55, -4.9)], 0.08, 5)
    b.spots["cam"] = [0, CY, -3.8]
    b.spots["muzzle"] = [0, 5.85, GZ]
    b.shine = dict(
        Primary=(0.4, 0.3),
        Secondary=(0.25, 0.55),
        Accent=(0.3, 0.34),
        Hardware=(0.5, 0.42),
        Detail=(0.9, 0.28),
        Ivory=(0.55, 0.25),
        Red=(0.3, 0.35),
        Copper=(0.95, 0.3),
        Gold=(0.9, 0.3),
    )
    chips(p, 16, 3, "Primary", 0.5)
    return b
