"""Riot reverse-joint leg, "Barricade Jumper": a bird's leg built from a riot officer's leg armor over gas struts. The thigh is an open frame with two big gas
struts and their red valves bare in front and a short side flap. The shin wears a tall riot shield with a rubber edge,
scratches and a large lit window behind a grille, and the boot has steel toe caps. A light walks across the window.

The pieces are a riot kit's thigh protector and hard knee and shin guards (https://danasafetysupply.com/products/15523/view) over
gas springs with a cylinder, a rod and eyes at the ends
(https://www.globalspec.com/learnmore/mechanical_components/shock_vibration_control_products/gas_springs). The joints are those of
src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#e8641a",
    Secondary="#343c48",
    Accent="#ece9df",
    Hardware="#17181b",
    Detail="#bfc5cb",
    Red="#c8281e",
    Gold="#d9a43a",
    Ivory="#efe9d8",
)
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary", "Red"))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware"))],
    "Detail.Thigh": [("thigh", ("Detail", "Accent", "Gold", "Ivory"))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Detail.Shin": [("shin", ("Detail", "Accent", "Gold", "Red"))],
    "Glow.Shin": [("visor", None)],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware"))],
    "Detail.Foot": [("foot", ("Detail",))],
}
GLOW = "#4fb8d8"
PLAIN = 9000


def lens(point, _facing):
    """The window glows brightest in its middle and in five cells, so that it is never one flat color."""
    near = max(0.0, 1.0 - abs(point.x) / 5.0)
    cell = 0.5 + 0.5 * math.cos(point.x * TAU / 1.5)
    share = 0.35 + 0.35 * near + 0.3 * cell * near
    return (share * 0.75, share * 0.95, min(1.0, share * 1.1))


SHADES = {"Glow": lens}

V3 = Vector
# The joints: y is forward, so a knee that bends backward is at -y.
HIP, KNEE, ANKLE = V3((0, 0, 21.0)), V3((0, -8, 3)), V3((0, 4, -17))


def ccw(points):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(points)[::-1]


def way(a, b):
    """Down the bone from a to b, and the way out to the front of it."""
    d = (b - a).normalized()
    front = V3((0, -d.z, d.y))
    return d, front if front.y > 0 else -front


def drum(p, at, half, r):
    """A joint across the leg: black drum, a dark cap with a chrome nut and bolts on each side."""
    prof = [(0, r * 0.75), (0.08, r), (0.22, r), (0.26, r * 0.82), (0.74, r * 0.82), (0.78, r), (0.92, r), (1, r * 0.75)]
    spun(p, "Hardware", at - V3((half, 0, 0)), at + V3((half, 0, 0)), prof, 28)
    for s in (-1, 1):
        x = V3((s, 0, 0))
        spun(p, "Secondary", at + x * (half - 0.1), at + x * (half + 0.4), [(0, r * 0.68), (0.6, r * 0.68), (1, r * 0.55)], 24)
        spun(p, "Detail", at + x * (half + 0.35), at + x * (half + 0.85), [(0, r * 0.3), (0.8, r * 0.3), (1, r * 0.2)], 6)
        boltring(p, at + x * (half + 0.42), Y, Z, r * 0.5, 6, 0.2)


def strut(p, a, b, r):
    """A gas strut: a black cylinder from a, a chrome rod out of it to b, with eyes at both ends."""
    a, b = V3(a), V3(b)
    d = (b - a).normalized()
    mid = a.lerp(b, 0.58)
    spun(p, "Hardware", a, mid, [(0, r * 0.7), (0.05, r), (0.95, r), (1, r * 0.85)], 18)
    for t in (0.1, 0.92):
        c = a.lerp(mid, t)
        spun(p, "Detail", c - d * 0.3, c + d * 0.3, [(0, r * 1.05), (0.5, r * 1.22), (1, r * 1.05)], 18)
    spun(p, "Detail", mid - d * 0.2, b, [(0, r * 0.55), (1, r * 0.55)], 14)
    for e in (a, b):
        spun(p, "Secondary", e - V3((r * 1.1, 0, 0)), e + V3((r * 1.1, 0, 0)), [(0, r * 0.7), (0.2, r), (0.8, r), (1, r * 0.7)], 16)
        spun(p, "Detail", e - V3((r * 1.35, 0, 0)), e + V3((r * 1.35, 0, 0)), [(0, r * 0.3), (1, r * 0.3)], 6)


def plate(p, ch, f, points, z, thick, bevel=0.25):
    """A flat piece on a face, from z outwards."""
    p.slab(ch, f @ Matrix.Translation((0, 0, z)), points, thick, bevel)


def thigh(p):
    """An open frame: two big gas struts stand bare in front with their valves, and only a short flap guards each side."""
    spun(p, "Hardware", (0, 0, 25), (0, 0, 23.7), [(0, 4.6), (0.3, 5.1), (1, 4.8)], 32)
    spun(p, "Detail", (0, 0, 23.8), (0, 0, 22.6), [(0, 4.0), (0.5, 4.0), (1, 3.0)], 32)
    boltring(p, (0, 0, 23.65), X, (0, -1, 0), 4.45, 8, 0.32)
    drum(p, HIP, 3.9, 2.4)
    d, front = way(HIP, KNEE)
    # The bone, narrow, behind the struts.
    bone = [HIP.lerp(KNEE, t) - front * 0.8 for t in (0.05, 0.5, 0.92)]
    shell(p, "Secondary", bone, [(1.7, 1.5), (1.4, 1.3), (1.8, 1.5)], front, 0, 1, X)
    # The two gas struts, bare in front: fat black cylinders, chrome rods, orange collars.
    for s in (-1, 1):
        a = HIP.lerp(KNEE, 0.08) + front * 3.0 + V3((s * 2.3, 0, 0))
        b = HIP.lerp(KNEE, 0.93) + front * 2.7 + V3((s * 2.3, 0, 0))
        strut(p, a, b, 1.55)
        for t in (0.2, 0.5):
            c = a.lerp(b, t)
            spun(p, "Primary", c - d * 0.55, c + d * 0.55, [(0, 1.55), (0.25, 1.95), (0.75, 1.95), (1, 1.55)], 18)
        # A valve on each cylinder: a brass neck and a red hand wheel.
        v = a.lerp(b, 0.34) + V3((s * 1.3, 0, 0))
        tip = v + V3((s * 1.5, 0, 0)) + front * 0.6
        pipe(p, "Gold", [v, tip], 0.42, 8, 1)
        ring_ = [tip + V3((0, 0, 0)) + (d * math.cos(TAU * i / 12) + front * math.sin(TAU * i / 12)) * 1.0 for i in range(13)]
        pipe(p, "Red", ring_, 0.25, 6, 1)
        for i in (0, 3):
            pipe(p, "Red", [ring_[i], ring_[i + 6]], 0.18, 6, 1)
    # The manifold across the tops of the struts, with a gauge, and hoses around the frame to the knee.
    top = face(HIP.lerp(KNEE, 0.1) + front * 4.4, X, -d, front)
    plate(p, "Detail", top, box(-3.8, -0.9, 3.8, 0.9, 0.4), 0, 0.9)
    gauge(p, top @ Matrix.Translation((0, 0, 1.0)), 1.1)
    for x in (-3.0, 3.0):
        p.bolt(top, x, 0, 1.0, 0.4, "Hardware")
    for s in (-1, 1):
        braid(
            p,
            [
                HIP.lerp(KNEE, 0.1) + front * 3.6 + V3((s * 3.6, 0, 0)),
                HIP.lerp(KNEE, 0.5) - front * 3.4 + V3((s * 3.0, 0, 0)),
                KNEE + V3((s * 2.6, -0.6, 1.6)),
            ],
            0.42,
            "Hardware",
            "Hardware",
        )
        # The side flap: a shield-shaped plate that hangs from the hip, with a white stripe and a black edge.
        f = face(HIP.lerp(KNEE, 0.28) + V3((s * 4.9, 0, 0)), front * s, -d, V3((s, 0, 0)))
        outline = [(-3.0, 4.0), (3.0, 4.0), (3.4, 0.0), (1.4, -4.4), (0.0, -5.4), (-1.4, -4.4), (-3.4, 0.0)]
        plate(p, "Primary", f, outline, -0.2, 0.75)
        pipe(p, "Hardware", [f @ V3((x, y, 0.45)) for x, y in outline + outline[:1]], 0.3, 6, 1)
        plate(p, "Accent", f, [(-3.1, 0.2), (3.1, 1.6), (3.0, 2.8), (-3.2, 1.4)], 0.5, 0.2, 0.05)
        for x, y in ((-2.2, 3.1), (2.2, 3.1), (0, -3.8)):
            p.bolt(f, x, y, 0.65, 0.42, "Detail")
    # A cross brace at the back.
    for t in (0.3, 0.7):
        c = HIP.lerp(KNEE, t) - front * 2.2
        pipe(p, "Detail", [c + V3((-3.4, 0, 0)), c + V3((3.4, 0, 0))], 0.45, 8, 1)


def shin(p, visor):
    """A riot shield worn on the shin: tall, rubber edged, with a large lit window behind a grille."""
    drum(p, KNEE, 4.3, 1.9)
    d, front = way(KNEE, ANKLE)
    cup = [KNEE + V3((0, 0.0, 3.6)), KNEE + V3((0, -0.9, 1.2)), KNEE + V3((0, -0.3, -2.8))]
    shell(p, "Secondary", cup, [(2.0, 0.5), (3.4, 0.9), (2.3, 0.5)], (0, -1, 0), 0, 1, X)
    pipe(p, "Detail", [q + V3((0, -k, 0)) for q, k in zip(cup, (0.4, 0.95, 0.4))], 0.35, 8, 5)
    bone = [KNEE.lerp(ANKLE, t) for t in (0.04, 0.5, 0.93)]
    shell(p, "Secondary", bone, [(2.0, 1.6), (1.7, 1.4), (1.5, 1.2)], front, 0, 1, X)
    # The shield: a flat middle and two wings bent back.
    f = face(KNEE.lerp(ANKLE, 0.47) + front * 3.0, X, -d, front)
    mid = [(-3.4, -9.2), (0, -10.6), (3.4, -9.2), (3.4, 10.0), (-3.4, 10.0)]
    plate(p, "Primary", f, mid, -0.4, 0.9, 0.2)
    for s in (-1, 1):
        wing = f @ Matrix.Translation((s * 3.3, 0, 0.1)) @ Matrix.Rotation(s * 0.42, 4, "Y")
        pts = [(0, -9.2), (s * 2.0, -7.4), (s * 2.55, 7.6), (s * 1.6, 9.6), (0, 10.0)]
        plate(p, "Primary", wing, ccw(pts), -0.4, 0.8, 0.2)
        edge = [wing @ V3((x, y, 0.3)) for x, y in [(s * 0.1, 10.1), (s * 1.6, 9.7), (s * 2.6, 7.6), (s * 2.05, -7.4), (s * 0.1, -9.3)]]
        pipe(p, "Hardware", edge, 0.5, 8, 1)
        for y in (-6.4, -1.4, 6.6):
            p.bolt(wing, s * 1.55, y, 0.45, 0.45, "Detail")
        # Scratches down to the bare steel.
        for x, y, long, tilt in ((0.9, -3.8, 2.6, 0.7), (1.3, -4.8, 1.8, 0.7), (0.8, 4.0, 1.5, -0.5)):
            mark = wing @ Matrix.Translation((s * x, y, 0.4)) @ Matrix.Rotation(s * tilt, 4, "Z")
            p.slab("Detail", mark, box(-0.09, -long / 2, 0.09, long / 2), 0.1, 0.02)
    pipe(p, "Hardware", [f @ V3((x, y, 0.3)) for x, y in ((-3.4, 10.1), (3.4, 10.1))], 0.5, 8, 1)
    pipe(p, "Hardware", [f @ V3((x, y, 0.3)) for x, y in ((-3.4, -9.3), (0, -10.7), (3.4, -9.3))], 0.5, 8, 1)
    # The window: a chrome frame, the lit pane in two halves of its own, and a grille of black bars.
    win = f @ Matrix.Translation((0, 4.6, 0.5))
    frame_ = [(-4.3, -2.9), (4.3, -2.9), (4.7, -2.0), (4.7, 2.6), (3.9, 3.4), (-3.9, 3.4), (-4.7, 2.6), (-4.7, -2.0)]
    plate(p, "Hardware", win, frame_, -0.1, 0.45, 0.15)
    visor.slab("Glow", win @ Matrix.Translation((0, 0, 0.3)), [(-3.9, -2.3), (3.9, -2.3), (3.9, 2.8), (-3.9, 2.8)], 0.35, 0.1)
    pipe(p, "Detail", [win @ V3((x, y, 0.65)) for x, y in frame_ + frame_[:1]], 0.3, 6, 1)
    for x in (-2.25, -0.75, 0.75, 2.25):
        pipe(p, "Hardware", [win @ V3((x, y, 0.95)) for y in (-2.6, 3.1)], 0.17, 6, 1)
    pipe(p, "Hardware", [win @ V3((x, 0.25, 1.05)) for x in (-4.3, 4.3)], 0.2, 6, 1)
    for x, y in ((-4.0, -2.5), (4.0, -2.5), (-4.0, 3.0), (4.0, 3.0)):
        p.bolt(win, x, y, 0.55, 0.38, "Detail")
    # Below it: a slanted reflective band, then a vented grille.
    plate(p, "Accent", f, [(-3.3, -0.9), (3.3, 0.1), (3.3, 1.2), (-3.3, 0.2)], 0.5, 0.18, 0.04)
    plate(p, "Secondary", f, box(-2.5, -6.6, 2.5, -2.2, 0.6), 0.45, 0.4, 0.15)
    for y in (-5.7, -4.4, -3.1):
        plate(p, "Hardware", f, box(-1.9, y - 0.35, 1.9, y + 0.35, 0.3), 0.85, 0.2, 0.05)
    for x in (-2.0, 2.0):
        p.bolt(f, x, -7.8, 0.55, 0.45, "Detail")
    # Gas struts behind the shin: the tendons of the bird's leg, to a fork on the ankle.
    for s in (-1, 1):
        strut(p, KNEE + V3((s * 3.0, -0.6, -2.4)), ANKLE + V3((s * 3.0, -2.3, 1.4)), 0.95)
    for t in (0.4, 0.72):
        c = KNEE.lerp(ANKLE, t)
        pipe(
            p,
            "Secondary",
            [c + V3((3.6, 0, 0)), c - front * 2.0 + V3((2.6, 0, 0)), c - front * 2.0 - V3((2.6, 0, 0)), c - V3((3.6, 0, 0))],
            0.5,
            8,
            2,
        )
    braid(
        p,
        [KNEE + V3((1.0, -0.4, -2.4)), KNEE.lerp(ANKLE, 0.45) - front * 3.6 + V3((0.8, 0, 0)), ANKLE + V3((1.0, -2.4, 2.6))],
        0.35,
        "Hardware",
        "Hardware",
    )
    drum(p, ANKLE, 3.0, 1.95)


def foot(p):
    # Forks that hold the ankle drum from outside, down to the boot.
    for s in (-1, 1):
        side = frame((s * 3.5, 0, 0), V3(Y) * s, Z)
        p.slab(
            "Secondary",
            side,
            [(s * y, z) for y, z in ((1.2, -21.2), (7.0, -21.2), (5.7, -16.2), (4.6, -15.4), (3.0, -15.6))][::s],
            0.9,
            0.25,
        )
        spun(p, "Detail", (s * 4.3, 4, -17), (s * 4.95, 4, -17), [(0, 1.0), (1, 0.7)], 8)
    # The instep plate over the boot, orange, with a white band.
    p.loft(
        "Primary",
        FLAT,
        [
            [(x, y, z) for x, y in ((-w, b), (w, b), (w, f), (-w, f))]
            for z, w, b, f in ((-22.2, 4.6, -1.6, 7.6), (-20.8, 3.9, -0.6, 7.0), (-19.6, 2.6, 0.4, 5.6))
        ],
    )
    for y in (1.6, 3.4, 5.2):
        pipe(p, "Detail", [(-4.4, y + 1.0, -21.7), (-2.6, y, -19.5), (2.6, y, -19.5), (4.4, y + 1.0, -21.7)], 0.3, 6, 1)
    # The sole: a thick black plate with two toes spread in front and a spur behind, wide as a riot boot.
    for s in (-1, 1):
        toe = [(0.5, 1.0), (4.8, 0.6), (5.8, 8.2), (4.4, 9.8), (2.4, 9.8), (0.9, 6.0)]
        p.slab("Hardware", frame((0, 0, -25), X, Y), [(s * x, y) for x, y in toe][::s], 2.2, 0.55)
        cap = [(1.9, 6.0), (5.2, 5.8), (5.5, 8.1), (4.3, 9.4), (2.6, 9.4)]
        p.slab("Primary", frame((0, 0, -23.0), X, Y), [(s * x, y) for x, y in cap][::s], 1.1, 0.45)
        for x, y in ((2.6, 6.6), (4.6, 6.6), (3.6, 8.6)):
            p.bolt(frame((0, 0, -21.9), X, Y), s * x, y, 0, 0.45, "Detail")
        for y in (2.4, 4.2):
            pipe(p, "Detail", [(s * 3.6, y, -22.8), (s * 5.5, y, -23.2), (s * 5.6, y, -24.6)], 0.35, 8, 2)
    p.slab("Hardware", frame((0, 0, -25), X, Y), [(-4.6, -2.8), (-1.8, -6.0), (1.8, -6.0), (4.6, -2.8), (4.8, 2.4), (-4.8, 2.4)], 2.2, 0.55)
    p.slab(
        "Secondary", frame((0, 0, -22.9), X, Y), [(-3.8, -2.6), (-1.5, -5.2), (1.5, -5.2), (3.8, -2.6), (4.0, 1.6), (-4.0, 1.6)], 0.8, 0.3
    )
    spun(p, "Secondary", (0, -0.6, -22.4), (0, -0.6, -20.6), [(0, 2.4), (0.6, 2.0), (1, 1.2)], 20)
    strut(p, (0, -4.4, -22.0), (0, 2.0, -17.6), 0.8)
    for x in (-2.4, 0, 2.4):
        spun(p, "Detail", (x, -3.0, -22.2), (x, -3.0, -21.5), [(0, 0.5), (1, 0.25)], 10)


def build():
    b = Remake("RiotReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.2, 0.32), Secondary=(0.55, 0.45), Accent=(0.15, 0.3), Hardware=(0.25, 0.65), Detail=(0.9, 0.22))
    thigh(b.node("thigh"))
    nodes = b.node("shin"), b.node("visor")
    shin(*nodes)
    foot(b.node("foot"))
    return b
