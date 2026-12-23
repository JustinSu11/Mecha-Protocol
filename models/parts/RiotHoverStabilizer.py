"""Riot hover stabilizer, "Steady Hand". The three axis gimbal of a police camera drone that carries a giant spirit level instead of a
camera: a barrel shaped vial of green liquid between two motors in a thin open ring. The ring rocks and the bubble hunts for the middle.
The front looks to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#1f46a8",
    Secondary="#e9ecef",
    Accent="#e2a324",
    Hardware="#1a1b20",
    Detail="#c6ccd2",
    Red="#d8261c",
)
MESHES = {
    "Glow.HaloA": [("liquid", None), ("glint", None)],
    "Glow.LawA": [("bubble", None)],
    "Secondary.HaloA": [("level*", None)],
    "Primary": [("*", ("Primary", "Secondary", "Accent", "Red"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
}
GLOW = "#f4ffcc"
PLAIN = 9000
# The middle of the vial: the ring rocks around the y line through it.
MID = Vector((0, 0, 0.6))


def liquid(point, facing):
    """Fluorescein: a deep yellow green, brighter along the top where the light gathers. The bubble is the only pale thing."""
    if 2.03 < math.hypot(point.y, point.z - MID.z) < 2.3 and point.y < 0 and point.z - MID.z < 0:
        return (0.3, 0.5, 0.1)  # the streak of light on the glass
    if point.y < -1.2 and abs(point.x) < 1.3 and facing.length and point.z - MID.z > 0.2 and (point.y**2 + (point.z - MID.z) ** 2) > 5.0:
        return (1, 1, 1)
    up = max(0, min(1, 0.5 + facing.z * 0.6))
    return (0.03 + 0.06 * up, 0.13 + 0.12 * up, 0.0)


SHADES = {"Glow.HaloA": liquid, "Glow.LawA": lambda point, facing: (1, 1, 1)}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def V3(a, r, y=0.0):
    """A point at angle a in the upright plane, counted around the middle of a rocking node."""
    return Vector((math.cos(a) * r, y, math.sin(a) * r))


def motor(q, a, b, r, cap="Primary"):
    """A flat brushless gimbal motor from a to b: a white can with a black air gap, a colored cap and six screws."""
    a, b = Vector(a), Vector(b)
    d = b - a
    spun(q, "Secondary", a, a + d * 0.4, [(0, r * 0.8), (0.2, r), (1, r)], 24)
    spun(q, "Hardware", a + d * 0.36, a + d * 0.6, [(0, r * 0.86), (1, r * 0.86)], 24)
    spun(q, "Secondary", a + d * 0.56, b, [(0, r), (0.7, r), (1, r * 0.84)], 24)
    spun(q, cap, b - d * 0.04, b + d * 0.1, [(0, r * 0.66), (0.6, r * 0.62), (1, r * 0.45)], 20)
    n = d.normalized()
    u = n.orthogonal().normalized()
    f = frame(b + d * 0.09, u, n.cross(u))
    for i in range(6):
        t = TAU * i / 6
        q.bolt(f, math.cos(t) * r * 0.3, math.sin(t) * r * 0.3, 0, r * 0.09)


def build():
    b = Remake("RiotHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the foot: two plates with four rubber vibration dampers between them, a short thick collar
    p.slab("Hardware", frame((0, 0, -6), X, Y), poly(8, 4.3, TAU / 16), 0.45, 0.12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 2.45, sy * 2.45
            spun(p, "Hardware", (x, y, -5.6), (x, y, -4.95), [(0, 0.45), (0.25, 0.8), (0.5, 0.88), (0.75, 0.8), (1, 0.45)], 14)
            p.bolt(frame((x, y, -4.62), X, Y), 0, 0, 0, 0.3)
    spun(p, "Primary", (0, 0, -5.55), (0, 0, -4.98), [(0, 2.0), (1, 2.0)], 20)
    p.slab("Primary", frame((0, 0, -5.0), X, Y), poly(8, 3.9, TAU / 16), 0.42, 0.14)
    stripes(trim, face((0, -3.62, -4.8), X, Z, yv(-1)), 2.6, 0.32, 7, "Secondary", "Hardware")
    # the yaw motor and the arm that goes back and up to the roll motor
    spun(p, "Secondary", (0, 0.5, -4.62), (0, 0.5, -4.38), [(0, 2.2), (0.6, 2.2), (1, 1.9)], 28)
    p.bent("Primary", [(0, 0.8, -4.0), (0, 3.4, -4.0), (0, 4.45, -2.9), (0, 4.5, 0.2)], [2.3, 2.1, 1.9, 1.8], 0.8, X, 0.2)
    p.bent("Secondary", [(0, 3.55, -4.45), (0, 4.8, -3.1), (0, 4.95, -0.9)], [0.7, 0.65, 0.6], 0.25, X, 0.06)
    motor(p, (0, 4.95, MID.z), (0, 2.65, MID.z), 1.9, "Accent")
    # the cable that runs up the arm, and the little circuit box on it
    braid(p, [(1.0, 0.8, -4.2), (1.6, 3.0, -4.3), (1.6, 4.9, -2.4), (1.2, 4.6, -0.3)], 0.2, "Accent", "Hardware")
    p.slab("Accent", face((0, 5.0, -2.2), X, Z, yv(1)), box(-0.9, -0.6, 0.9, 0.6, 0.2), 0.45, 0.1)
    for x in (-0.5, 0, 0.5):
        p.slab("Hardware", face((x, 5.45, -2.2), X, Z, yv(1)), box(-0.09, -0.4, 0.09, 0.4), 0.1, 0.02)

    # everything that rocks: the thin open ring, its two arms to the roll motor, the pitch motors and the vial's fittings
    q = b.node("level", MID, soft=0.07)
    spun(q, "Detail", (0, 2.7, 0), (0, 2.15, 0), [(0, 1.25), (0.5, 1.25), (1, 0.9)], 20)
    for s in (-1, 1):
        q.bent(
            "Primary",
            [(0, 2.4, 0), (s * 2.8, 2.55, 0), (s * 4.55, 1.7, 0), (s * 4.9, 0.3, 0)],
            [1.3, 1.15, 1.0, 1.0],
            0.5,
            Z,
            0.12,
        )
    R = 4.55
    for k in range(48):
        a0, a1 = TAU * k / 48, TAU * (k + 1) / 48
        bar(q, "Secondary", V3(a0 - 0.008, R), V3(a1 + 0.008, R), 0.62, 0.7, 0.14)
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        e, t = across(a)
        q.slab("Hardware", face(V3(a, R, -0.36), t, e, yv(-1)), box(-0.3, -0.36, 0.3, 0.36, 0.1), 0.12, 0.03)
        q.bolt(face(V3(a, R, -0.46), t, e, yv(-1)), 0, 0, 0, 0.17)
    for s in (-1, 1):
        motor(q, V3(0 if s > 0 else math.pi, 4.15), V3(0 if s > 0 else math.pi, 5.82), 1.6, "Red" if s < 0 else "Primary")
        # the brass end collar of the vial, clamped with a split band
        spun(
            q,
            "Accent",
            Vector((s * 3.65, 0, 0)),
            Vector((s * 4.2, 0, 0)),
            [(0, 2.05), (0.15, 2.22), (0.8, 2.22), (1, 1.6)],
            32,
        )
        spun(q, "Hardware", Vector((s * 3.4, 0, 0)), Vector((s * 3.68, 0, 0)), ring(1.7, 2.12, 0.28, 0.07), 32)
        f = face(Vector((s * 3.9, -2.15, 0)), X, Z, yv(-1))
        q.slab("Hardware", f, box(-0.22, -0.5, 0.22, 0.5, 0.1), 0.35, 0.07)
        q.bolt(f, 0, 0.24, 0.35, 0.15)
        q.bolt(f, 0, -0.24, 0.35, 0.15)
        # the two black rings that the bubble has to sit between, and finer ones further out
        for x, w, rr in ((1.55, 0.3, 2.34), (2.75, 0.18, 2.18)):
            spun(q, "Hardware", Vector((s * x - w / 2, 0, 0)), Vector((s * x + w / 2, 0, 0)), ring(1.75, rr, w, 0.05), 40)
    # two thin guard rods over and under the glass
    for a in (math.radians(118), math.radians(250)):
        off = Vector((0, math.cos(a) * 2.5, math.sin(a) * 2.5))
        pipe(q, "Hardware", [Vector((x, 0, 0)) + off for x in (-3.8, 3.8)], 0.14, 8, 1)
        for x in (-3.8, 3.8):
            bar(q, "Hardware", Vector((x, 0, 0)) + off * 0.8, Vector((x, 0, 0)) + off * 1.05, 0.34)
    # the police light bar on top of the ring
    top = R + 0.3
    q.slab("Hardware", frame((0, 0, top - 0.05), X, Y), box(-2.1, -0.55, 2.1, 0.55, 0.25), 0.22, 0.06)
    for s, ch in ((-1, "Red"), (1, "Primary")):
        q.slab(ch, frame((s * 1.1, 0, top + 0.12), X, Y), box(-0.85, -0.45, 0.85, 0.45, 0.3), 0.42, 0.18)
    q.slab("Secondary", frame((0, 0, top + 0.12), X, Y), box(-0.22, -0.5, 0.22, 0.5, 0.1), 0.46, 0.08)

    # the vial: a barrel shaped glass full of liquid, which also reads when the part hangs upside down
    g = b.node("liquid", MID)
    spun(
        g,
        "Glow",
        -1 * Vector((3.75, 0, 0)),
        Vector((3.75, 0, 0)),
        [(0, 1.65), (0.15, 1.88), (0.32, 2.0), (0.5, 2.04), (0.68, 2.0), (0.85, 1.88), (1, 1.65)],
        40,
    )
    # a streak of light on the glass, low on the front, and two small bubbles that the big one left behind
    n = b.node("glint", MID)
    low = Vector((0, -math.cos(-0.55), math.sin(-0.55))) * 2.06
    for x0, x1 in ((-1.25, 0.5), (0.75, 1.15)):
        pipe(n, "Glow", [low + Vector((x, 0, 0)) for x in (x0, x1)], 0.11, 8, 1)
    # the bubble, up and to the front, where the camera of a fight sees it
    o = Vector((0, -math.cos(0.62), math.sin(0.62))) * 1.72
    w = b.node("bubble", MID)
    spun(
        w,
        "Glow",
        o - Vector((1.2, 0, 0)),
        o + Vector((1.2, 0, 0)),
        [(0, 0.15), (0.06, 0.45), (0.18, 0.64), (0.35, 0.72), (0.65, 0.72), (0.82, 0.64), (0.94, 0.45), (1, 0.15)],
        24,
    )
    b.shine = dict(
        Primary=(0.35, 0.35),
        Secondary=(0.15, 0.35),
        Accent=(0.75, 0.35),
        Detail=(0.85, 0.3),
        Red=(0.1, 0.35),
    )
    b.spots["mid"] = list(MID)
    return b
