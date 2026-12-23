"""Street seeker, "Nosy Neighbor". Three security cameras on pan heads around one slim barrel, window blinds as cooling slats, a doorbell, cable trunking and a clip of darts built like little aerials. The mech is at -x, the muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#bcc5c2", Secondary="#10aaa6", Accent="#ee2f86", Hardware="#16181c", Detail="#b9c2c9", Gold="#f2bb2c", Red="#f0262a")
# The two cameras pan in the game.
MESHES = meshes({"Hardware.LampA": [("boxcam", None)], "Primary.LampB": [("bullet", None)]})
GLOW = "#48c8c4"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def lens(q, y, r, iris):
    """A coated lens: dark glass, two rings in it, an iris of light and a catch of the sky."""
    for d, outer, inner, ch in (
        (0.0, r, r * 0.8, "Hardware"),
        (0.03, r * 0.8, r * 0.68, "Secondary"),
        (0.05, r * 0.68, r * 0.52, "Hardware"),
        (0.07, r * 0.52, r * 0.3, iris),
    ):
        spun(q, ch, (0, y - 0.1, 0), (0, y + d, 0), [(0, outer), (1, inner)], 24)
    spun(q, "Detail", (0, y, 0), (0, y + 0.11, 0), [(0, r * 0.17), (1, r * 0.08)], 12)
    q.ball("Detail", (-r * 0.36, y + 0.06, r * 0.38), r * 0.1, 6)


def build():

    b = Remake("StreetSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    BX = -0.4
    AX = Matrix.Translation((BX, 0, 0))

    def side(x):
        return frame((x, 0, 0), Y, Z)

    def xs(q, ch, y, z, x0, x1, prof, n=24):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def screw(q, x, y, z, u=Y, v=Z, r=0.13):
        q.bolt(frame((x, y, z), u, v), 0, 0, 0, r)

    # ---- the rear box: an outdoor enclosure with a turquoise rim at both ends
    prof = box(-1.75, -1.7, 1.75, 1.7, 0.5)

    def yslab(q, ch, y0, depth, o, cx=-0.45, cham=0.2):
        q.slab(
            ch,
            frame((cx, y0, 0), X, Z) if Vector(X).cross(Vector(Z)).y > 0 else frame((cx, y0, 0), Z, X),
            o if Vector(X).cross(Vector(Z)).y > 0 else [(b_, a) for a, b_ in o][::-1],
            depth,
            cham,
            both=True,
        )

    def yframe(y):
        return Vector(X).cross(Vector(Z))

    p.slab("Primary", frame((-0.45, -9.3, 0), Z, X), box(-1.6, -1.4, 1.6, 1.4, 0.4), 6.9, 0.3, both=True)
    for y in (-9.65, -2.75):
        p.slab("Secondary", frame((-0.45, y, 0), Z, X), box(-1.85, -1.68, 1.85, 1.68, 0.55), 0.6, 0.18, both=True)
    p.slab("Hardware", frame((-0.45, -10.0, 0), Z, X), box(-1.2, -1.05, 1.2, 1.05, 0.35), 0.4, 0.1)
    for k in range(5):
        p.slab(
            "Detail",
            frame((-0.45, -10.08, -0.7 + k * 0.35), Z, X)
            if False
            else frame((-1.25, -10.08, -0.72 + k * 0.34), X, Z)
            if False
            else face((-0.45, -9.98, -0.7 + k * 0.35), X, Z, (0, -1, 0)),
            box(-0.8, -0.08, 0.8, 0.08),
            0.14,
            0.03,
        )
    for x in (-1.7, 0.8):
        for z in (-1.15, 1.15):
            screw(p, x, -9.66, z, X, Z, 0.16)
    # the roof of the box: a ridged lid with a rating plate, the underside: ribs and a gland
    for k in range(7):
        p.slab("Secondary" if k % 2 == 0 else "Detail", frame((-1.45, -8.6 + k * 0.62, 1.55), X, Y), box(0, 0, 1.6, 0.3, 0.1), 0.28, 0.08)
    label(p, frame((0.75, -7.3, 1.58), Y, -X_(1)) if False else frame((0.6, -7.0, 1.6), X, Y), 0.75, 2.6, "Gold", 5, 3)
    for k in range(9):
        p.slab("Hardware", frame((-1.7, -8.6 + k * 0.65, -1.78), X, Y), box(0, 0, 2.5, 0.25, 0.08), 0.22, 0.05)
    lug(p, (-3.6, -5.6, 0), (-2.0, -5.6, 0), 1.55)
    # ---- the window on the outer face: a pink frame, a lit pane behind it and blinds that open and close
    WX = 1.0
    WY0, WY1, WZ = -8.9, -4.6, 1.22
    for y0, y1, z0, z1 in (
        (WY0 - 0.35, WY1 + 0.35, WZ, WZ + 0.3),
        (WY0 - 0.35, WY1 + 0.35, -WZ - 0.3, -WZ),
        (WY0 - 0.35, WY0, -WZ, WZ),
        (WY1, WY1 + 0.35, -WZ, WZ),
    ):
        p.slab("Accent", side(WX - 0.1), box(y0, z0, y1, z1, 0.08), 0.95, 0.08)
    p.slab("Glow", side(WX - 0.05), box(WY0, -WZ, WY1, WZ), 0.1, 0.01)
    # the eye in the window: white, iris, pupil and a catch light, seen between the slats
    mid = (WY0 + WY1) / 2
    almond = [(mid + 1.75 * math.cos(TAU * i / 32), 0.95 * math.sin(TAU * i / 32) * abs(math.sin(TAU * i / 32)) ** 0.3) for i in range(32)]
    p.slab("Secondary", side(WX + 0.02), almond, 0.08, 0.02)
    for x, r, ch, dy, dz in ((0.09, 0.66, "Accent", 0.2, 0), (0.13, 0.3, "Hardware", 0.2, 0), (0.16, 0.12, "Detail", 0.42, 0.22)):
        p.slab(ch, side(WX + x), [(mid + dy + r * math.cos(TAU * i / 20), dz + r * math.sin(TAU * i / 20)) for i in range(20)], 0.06, 0.01)
    for k in range(6):
        z = -WZ + 0.22 + k * 0.4
        q = b.node(f"slat{k}", (1.6, (WY0 + WY1) / 2, z), (0, 1.02, 0), 0.01)
        L = (WY1 - WY0) / 2 - 0.06
        q.slab("Primary" if k % 2 else "Secondary", frame((0, 0, 0), Y, Z), box(-L, -0.17, L, 0.17, 0.05), 0.07, 0.02, both=True)
    for y in (WY0 + 0.75, WY1 - 0.75):
        pipe(p, "Detail", [(1.84, y, WZ), (1.84, y, -WZ)], 0.03, 4, 1)
    p.slab("Secondary", side(1.5), box(WY0 - 0.15, WZ - 0.02, WY1 + 0.15, WZ + 0.42, 0.12), 0.48, 0.1)
    pipe(p, "Ivory" if False else "Primary", [(1.95, WY1 - 0.35, WZ + 0.2), (2.05, WY1 - 0.3, -0.3), (2.0, WY1 - 0.4, -1.7)], 0.045, 5, 4)
    spun(p, "Accent", (2.0, WY1 - 0.4, -1.65), (2.0, WY1 - 0.4, -2.15), [(0, 0.08), (0.4, 0.22), (1, 0.14)], 10)
    p.slab("Primary", side(WX - 0.1), box(WY0 - 0.5, -WZ - 0.62, WY1 + 0.5, -WZ - 0.3, 0.08), 1.2, 0.08)
    # ---- the doorbell beside the window
    p.slab("Detail", side(1.05), box(-4.05, -0.95, -2.95, 0.95, 0.4), 0.5, 0.1)
    xs(p, "Hardware", -3.5, 0.05, 1.45, 1.8, [(0, 0.46), (1, 0.42)])
    xs(p, "Primary", -3.5, 0.05, 1.7, 2.02, [(0, 0.27), (0.7, 0.27), (1, 0.18)])
    g = b.node("bell", (1.82, -3.5, 0.05), None, 0)
    xs(g, "Primary", 0, 0, -0.02, 0.09, ring(0.3, 0.45, 0.11, 0.02))
    for z in (-0.68, 0.72):
        screw(p, 1.55, -3.5, z)
    for k in range(3):
        p.slab("Hardware", side(1.5), box(-3.85, -0.5 - k * 0.12, -3.15, -0.45 - k * 0.12), 0.07, 0.01)
    # ---- the barrel: chrome, with a slotted turquoise jacket, pink rings and a flared muzzle
    hoop(p, "Hardware", -2.5, -1.7, 0.5, 1.3, 0.15, 8, AX)
    tube(p, "Detail", [(-1.8, 0.25), (-1.8, 0.55), (8.6, 0.5), (8.6, 0.25)], 24, AX)
    tube(p, "Secondary", [(-1.7, 0.5), (-1.7, 0.8), (4.9, 0.72), (4.9, 0.5)], 8, AX)
    for i in range(8):
        a = TAU * (i + 0.5) / 8 + TAU / 16 * 0
        e = V3((math.cos(a), 0, math.sin(a)))
        t = (-math.sin(a), 0, math.cos(a))
        for y in (-0.5, 1.0, 2.5, 4.0):
            p.slab("Hardware", face(V3((BX, y + 0.5, 0)) + e * 0.7, Y, t, e), box(-0.45, -0.1, 0.45, 0.1, 0.08), 0.08, 0.02)
    for y in (-1.75, 1.7, 4.85):
        hoop(p, "Accent", y, y + 0.28, 0.5, 0.92, 0.08, 24, AX)
    for y in (5.6, 5.95, 6.3):
        hoop(p, "Primary", y, y + 0.16, 0.4, 0.66, 0.05, 20, AX)
    tube(p, "Hardware", [(8.5, 0.3), (8.5, 0.6), (8.9, 0.56), (8.9, 0.3)], 16, AX)
    tube(p, "Detail", [(8.9, 0.1), (8.9, 0.3), (9.7, 0.24), (10.0, 0.06), (9.9, 0.03)], 12, AX)
    for s_ in (1, -1):
        pipe(p, "Accent", [(BX + s_ * 0.5, 8.0, 0), (BX + s_ * 0.62, 9.0, 0), (BX + s_ * 0.3, 9.9, 0)], 0.09, 6, 4)
    for y in (6.9, 7.7):
        hoop(p, "Secondary", y, y + 0.25, 0.4, 0.68, 0.06, 16, AX)

    # ---- cable trunking: square white ducts with lids and elbows, and the cables that leave them
    def duct(pts, w=0.42):
        for a, c in zip(pts, pts[1:]):
            a, c = V3(a), V3(c)
            f = along(a, c, (1, 0, 0))
            L = (c - a).length
            p.slab("Primary", f, box(-w / 2, -w / 2, w / 2, w / 2, 0.08), L, 0.05)
            for k in range(1, int(L / 1.1) + 1):
                p.slab(
                    "Detail",
                    f @ Matrix.Translation((0, 0, k * L / (int(L / 1.1) + 1))),
                    box(-w * 0.6, -w * 0.6, w * 0.6, w * 0.6, 0.1),
                    0.12,
                    0.02,
                )
        for c in pts[1:-1]:
            p.slab(
                "Secondary", frame(V3(c) - V3((0, 0, w * 0.65)), X, Y), box(-w * 0.65, -w * 0.65, w * 0.65, w * 0.65, 0.12), w * 1.3, 0.06
            )

    duct([(-1.5, -2.6, 1.3), (-1.5, 3.2, 1.3), (-1.5, 3.2, -0.2), (-1.0, 4.4, -0.4)])
    duct([(0.5, -2.6, -1.35), (0.5, 4.4, -1.35)], 0.38)
    # ---- camera 1, the big box camera on the outer side: its yoke first
    PV1 = V3((1.75, 1.5, -0.1))
    pipe(p, "Hardware", [(0.3, 0.6, -0.6), (1.1, 0.8, -2.0), (1.6, 1.5, -2.15)], 0.34, 10, 5)
    hoop(p, "Secondary", 0.1, 1.1, 0.7, 1.12, 0.12, 24, AX)
    spun(p, "Secondary", PV1 + V3((0, 0, -2.3)), PV1 + V3((0, 0, -1.75)), [(0, 0.55), (0.3, 0.85), (1, 0.85)], 20)
    c = b.node("boxcam", tuple(PV1), (-0.06, 0, -0.72), 0.03)
    spun(c, "Hardware", (0, 0, -1.75), (0, 0, -1.3), [(0, 0.75), (1, 0.6)], 16)
    c.slab("Detail", frame((-0.5, -0.7, -1.4), X, Y), box(0, 0, 1.0, 1.4, 0.2), 0.35, 0.08)
    c.slab("Primary", frame((0, -0.35, 0), Z, X), box(-1.1, -1.0, 1.1, 1.0, 0.3), 3.1, 0.18, both=True) if False else c.slab(
        "Hardware", frame((0, -1.2, 0), Z, X), box(-1.15, -1.1, 1.15, 1.1, 0.3), 2.1, 0.2, both=True
    )
    c.slab("Secondary", frame((0, -1.45, 0), Z, X), box(-1.0, -0.9, 1.0, 0.9, 0.3), 0.4, 0.1, both=True)
    for k in range(6):
        c.slab("Hardware", face((0, -1.5, -0.6 + k * 0.24), X, Z, (0, -1, 0)), box(-0.6, -0.05, 0.6, 0.05), 0.1, 0.02)
    c.slab("Accent", frame((0, 0.55, 0), Z, X), box(-1.24, -1.18, 1.24, 1.18, 0.34), 0.36, 0.08, both=True)
    for s in (1, -1):
        for y in (-0.75, -0.3, 0.15):
            c.slab("Detail", face((s * 1.08, y, -0.15), Y, Z, (s, 0, 0)), box(-0.1, -0.55, 0.1, 0.55, 0.08), 0.09, 0.01)
    c.slab("Primary", frame((0, -1.45, 1.28), X, Y), box(-1.0, 0, 1.0, 3.0, 0.3), 0.2, 0.07)
    for x in (-0.75, 0.75):
        c.slab("Detail", frame((x - 0.12, -0.9, 1.0), X, Y), box(0, 0, 0.24, 0.9, 0.04), 0.35, 0.03)
    stripes(c, frame((0, -0.1, 1.48), X, Y), 1.3, 0.5, 4, "Accent", "Primary")
    label(c, face((1.1, -0.55, 0.55), Y, Z, X_(1)), 1.3, 0.55, "Gold", 2, 11)
    tube(c, "Detail", [(0.85, 0.52), (0.85, 0.85), (1.2, 0.85), (1.2, 0.52)], 32)
    tube(c, "Hardware", [(1.15, 0.55), (1.15, 0.80), (1.75, 0.80), (1.75, 0.55)], 32)
    for k in range(9):
        tube(c, "Hardware", [(1.2 + k * 0.06, 0.78), (1.2 + k * 0.06, 0.86), (1.23 + k * 0.06, 0.86), (1.23 + k * 0.06, 0.78)], 32)
    tube(c, "Accent", [(1.7, 0.59), (1.7, 0.89), (1.95, 0.89), (1.95, 0.59)], 32)
    tube(c, "Detail", [(1.9, 0.68), (1.9, 0.90), (2.3, 0.99), (2.36, 0.89), (2.1, 0.70)], 32)
    spun(c, "Hardware", (0, 0.9, 0), (0, 1.75, 0), [(0, 0.55), (1, 0.55)], 28)
    spun(c, "Red", (-0.75, 0.92, 1.05), (-0.75, 1.07, 1.05), [(0, 0.17), (1, 0.12)], 10)
    spun(c, "Detail", (-0.75, 0.72, 1.05), (-0.75, 0.97, 1.05), [(0, 0.26), (1, 0.24)], 10)
    c.slab("Hardware", frame((0, 0.98, 0), Z, X), box(-1.02, -0.98, 1.02, 0.98, 0.2), 0.14, 0.04, both=True)
    for x in (-0.8, 0.8):
        for z in (-0.76, 0.76):
            c.bolt(frame((x, 1.12, z), X, Z), 0, 0, 0, 0.13)
    lens(c, 2.02, 0.68, "Secondary")
    b.spots["lens1"] = [0, 2.02, 0]
    # ---- camera 2, the bullet on top with its sun hood
    PV2 = V3((-0.2, -2.3, 2.75))
    spun(p, "Secondary", (-0.2, -2.3, 1.5), (-0.2, -2.3, 1.95), [(0, 0.95), (0.6, 0.9), (1, 0.6)], 20)
    boltring(p, (-0.2, -2.3, 1.82), X, Y, 0.72, 6, 0.1)
    u = b.node("bullet", tuple(PV2), (-0.12, 0, -0.72), 0.03)
    spun(u, "Hardware", (0, 0, -0.85), (0, 0, -0.45), [(0, 0.42), (1, 0.42)], 12)
    u.ball("Detail", (0, 0, -0.55), 0.42, 14)
    tube(u, "Primary", [(-1.5, 0.1), (-1.5, 0.55), (-1.25, 0.8), (1.5, 0.8), (1.5, 0.55), (1.2, 0.1)], 28)
    tube(u, "Secondary", [(-1.15, 0.76), (-1.15, 0.9), (-0.75, 0.9), (-0.75, 0.76)], 28)
    tube(u, "Accent", [(1.0, 0.78), (1.0, 0.92), (1.45, 0.92), (1.45, 0.78)], 28)
    for k in range(6):
        tube(u, "Detail", [(-1.55 - 0.0, 0.2), (-1.55, 0.55), (-1.45, 0.55), (-1.45, 0.2)], 16) if k == 0 else None
    spun(u, "Hardware", (0, 1.3, 0), (0, 1.62, 0), [(0, 0.68), (1, 0.68)], 24)
    tube(u, "Detail", [(1.45, 0.5), (1.45, 0.72), (1.72, 0.68), (1.72, 0.48)], 24)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        spun(
            u,
            "Detail",
            (math.cos(a) * 0.55, 1.6, math.sin(a) * 0.55),
            (math.cos(a) * 0.55, 1.72, math.sin(a) * 0.55),
            [(0, 0.09), (1, 0.06)],
            8,
        )
    arc(u, "Secondary", along((0, -0.7, 0), (0, 0, 0)), 0.92, 1.06, 0.25, math.pi - 0.25, 0, 3.1, 0.05, 16) if False else None
    rows = []
    for y, r0 in ((-0.9, 0.96), (0.5, 1.02), (2.0, 1.08), (2.55, 1.0)):
        a0, a1 = (0.15, math.pi - 0.15) if y < 2.2 else (0.6, math.pi - 0.6)
        rows.append(
            [(math.cos(a0 + (a1 - a0) * i / 14) * (r0 + 0.12), y, math.sin(a0 + (a1 - a0) * i / 14) * (r0 + 0.12)) for i in range(15)]
            + [(math.cos(a0 + (a1 - a0) * i / 14) * r0, y, math.sin(a0 + (a1 - a0) * i / 14) * r0) for i in range(14, -1, -1)]
        )
    u.loft("Secondary", F, rows)
    stripes(u, frame((-0.3, -0.6, 1.12), Y, -X_(1)) if False else frame((0, 0.3, 1.15), X, Y), 0.7, 1.7, 3, "Accent", "Primary")
    for y in (-0.5, 1.6):
        screw(u, 0, y, 1.17 if y < 1 else 1.2, X, Y, 0.12)
    pipe(u, "Hardware", [(0, -1.5, 0), (0, -1.9, -0.1), (0, -1.75, -0.7), (0, -0.8, -0.75)], 0.16, 8, 4)
    spun(u, "Red", (0.8, -0.2, -0.15), (0.95, -0.2, -0.15), [(0, 0.16), (1, 0.11)], 10)
    lens(u, 1.66, 0.5, "Red")
    b.spots["lens2"] = [0, 1.66, 0]
    # ---- camera 3, the dome underneath: a base can, a chrome ring and the eye ball that turns inside the glass
    DX, DY = -0.1, 5.1
    hoop(p, "Secondary", DY - 0.7, DY + 0.7, 0.6, 1.1, 0.12, 24, AX)
    spun(p, "Primary", (DX, DY, -0.85), (DX, DY, -1.7), [(0, 1.15), (0.3, 1.55), (1, 1.6)], 32)
    spun(p, "Accent", (DX, DY, -1.68), (DX, DY, -1.98), ring(1.22, 1.68, 0.3, 0.07), 32)
    boltring(p, (DX, DY, -1.99), Y, X, 1.46, 6, 0.11)
    e = b.node("ball", (DX, DY, -2.15), (-0.42, 0, -0.5), 0.03)
    e.ball("Primary", (0, 0, 0), 0.86, 24)
    spun(e, "Hardware", (0, 0.55, -0.12), (0, 0.98, -0.22), [(0, 0.55), (1, 0.46)], 20)
    spun(e, "Detail", (0, 0.9, -0.205), (0, 1.02, -0.232), ring(0.3, 0.5, 0.12, 0.02), 20)
    spun(e, "Red", (0.58, 0.5, 0.2), (0.68, 0.58, 0.2), [(0, 0.1), (1, 0.07)], 8)
    b.spots["dome"] = [DX, DY, -1.98]
    b.spots["ball"] = [DX, DY, -2.15]

    # ---- the clip of aerial darts under the gun: each with a pointed nose, three crossed elements and a loop for a tail
    def aerial(q, c, roll=0.0):
        c = V3(c)
        at = lambda y: c + yv(y)
        spun(q, "Detail", at(-2.1), at(1.7), [(0, 0.09), (1, 0.09)], 8)
        spun(q, "Accent", at(1.65), at(2.35), [(0, 0.2), (0.35, 0.2), (1, 0.01)], 8)
        spun(q, "Gold", at(1.3), at(1.62), [(0, 0.15), (1, 0.15)], 8)
        for y, L in ((0.85, 0.3), (0.15, 0.38), (-0.55, 0.47)):
            for i in range(2):
                a = roll + math.pi / 4 + i * math.pi / 2
                d = V3((math.cos(a), 0, math.sin(a)))
                pipe(q, "Detail", [at(y) - d * L, at(y) + d * L], 0.045, 5, 1)
                for s in (1, -1):
                    q.ball("Primary", tuple(at(y) + d * s * L), 0.08, 6)
        q.loop("Secondary", [at(-2.4) + V3((0, math.cos(TAU * i / 12) * 0.32, math.sin(TAU * i / 12) * 0.22)) for i in range(12)], 0.065, 6)

    DARTS = [(1.25, -2.25), (1.25, -3.2), (0.15, -2.75), (0.15, -3.7)]
    for x, z in DARTS:
        aerial(p, (x, -3.6, z))
    for y in (-5.7, -2.0):
        for x, z in DARTS:
            tube(p, "Hardware", [(y - 0.16, 0.1), (y - 0.16, 0.24), (y + 0.16, 0.24), (y + 0.16, 0.1)], 10, Matrix.Translation((x, 0, z)))
        p.bent(
            "Secondary",
            [V3((-0.6, y, -1.6)), V3((0.15, y, -2.1)), V3((0.15, y, -3.9)), V3((1.25, y, -3.45)), V3((1.25, y, -2.0)), V3((0.7, y, -1.6))],
            [0.3] * 6,
            0.1,
            Y,
            0.02,
        )
    for s in (1, -1):
        pipe(p, "Gold", [(0.7 + s * 0.2, -1.4, -2.2), (BX + s * 0.35, -0.6, -1.4), (BX + s * 0.2, -0.4, -0.7)], 0.1, 6, 4)
    # ---- cables from the box to the three cameras
    pipe(p, "Accent", [(-0.9, -2.5, 1.5), (-0.6, -0.8, 2.2), (0.6, -0.3, 1.9), (1.9, -0.6, 0.9), (2.4, -0.15, 0.1)], 0.13, 8, 6)
    pipe(p, "Hardware", [(-1.0, -2.6, 1.55), (-1.35, -2.9, 2.3), (-0.9, -3.6, 2.35), (-0.25, -3.2, 1.8)], 0.15, 8, 5)
    pipe(p, "Gold", [(-1.5, 3.2, -0.2), (-1.7, 4.0, -0.9), (-1.35, 4.2, -1.25)], 0.12, 7, 5)
    b.shine = dict(
        Primary=(0.1, 0.42), Secondary=(0.35, 0.3), Accent=(0.3, 0.3), Hardware=(0.45, 0.38), Detail=(0.85, 0.36), Gold=(0.8, 0.34)
    )
    chips(p, 10, 3, "Secondary", 0.5)
    return b
