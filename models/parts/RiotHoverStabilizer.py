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
    "Glow.HaloA": [("liquid", None)],
    "Glow.LawA": [("bubble", None)],
    "Detail.HaloA": [("level*", None)],
    "Primary": [("*", ("Primary", "Secondary", "Red"))],
    "Accent": [("*", ("Accent", "Detail"))],
    "Hardware": [("*", ("Hardware",))],
}
GLOW = "#f4ffcc"
PLAIN = 9000
# The middle of the vial: the ring rocks around the y line through it.
MID = Vector((0, 0, 0.6))
# The radius of the glass.
VIAL = 2.05


def liquid(point, facing):
    """Fluorescein behind thick glass, with the lamp behind it: almost black along the rim of the glass and in the far ends, deep
    green low down, and a bright yellow band where the light comes through. A dark gap over it gives the bubble its contrast."""
    up = (point.z - MID.z) / VIAL
    end = max(0, (abs(point.x) - 2.0) / 1.2)
    if up > 0.78:
        return (0.02, 0.07, 0.02)
    if up > 0.4:
        return (0.05, 0.16, 0.01)
    if up > -0.05:
        k = 1 - abs(up - 0.25) / 0.3
        light = (0.08 + 0.34 * k, 0.36 + 0.46 * k, 0.01 + 0.07 * k)
    elif up > -0.5:
        light = (0.07, 0.3, 0.0)
    else:
        light = (0.015, 0.09, 0.0)
    return tuple(c * (1 - 0.75 * min(1, end)) for c in light)


def air(point, facing):
    """A clear bubble: you look through its middle into the dark glass, and its skin shines at the rim."""
    edge = 1 - min(1, abs(facing.y))
    if facing.z > 0.55 and facing.y < -0.2:
        return (0.95, 1.0, 0.85)
    if edge > 0.25:
        return (0.8, 0.95, 0.6)
    return (0.05, 0.13, 0.04)


SHADES = {"Glow.HaloA": liquid, "Glow.LawA": air}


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
    # the yaw motor and the arm that goes back and up to the lamp
    spun(p, "Secondary", (0, 0.5, -4.62), (0, 0.5, -4.38), [(0, 2.2), (0.6, 2.2), (1, 1.9)], 28)
    p.bent("Primary", [(0, 0.8, -4.0), (0, 3.4, -4.0), (0, 4.45, -2.9), (0, 4.5, 0.2)], [2.3, 2.1, 1.9, 1.8], 0.8, X, 0.2)
    p.bent("Secondary", [(0, 3.55, -4.45), (0, 4.8, -3.1), (0, 4.95, -0.9)], [0.7, 0.65, 0.6], 0.25, X, 0.06)
    # the open yoke: two thick blue half rings that stop short of the top and the bottom, with white armor segments and teeth
    R = 4.75
    for s in (-1, 1):
        mid_a = 0 if s > 0 else math.pi
        angles = [mid_a + math.radians(-68 + 136 * i / 8) for i in range(9)]
        p.bent("Primary", [MID + V3(a, R) for a in angles], [0.55, 0.8, 0.95, 1.15, 1.25, 1.15, 0.95, 0.8, 0.55], 0.9, Y, 0.16)
        for d in (-48, -26, 26, 48):
            a = mid_a + math.radians(d)
            e, t = across(a)
            f = face(MID + V3(a, R + 0.42), t, Y, e)
            p.slab("Secondary", f, box(-0.55, -0.62, 0.55, 0.62, 0.18), 0.3, 0.09)
            p.bolt(f, 0, 0, 0.3, 0.2)
        for d in (-68, 68):  # the capped horns of the yoke
            a = mid_a + math.radians(d)
            spun(p, "Accent", MID + V3(a - 0.04, R), MID + V3(a + (0.1 if d * 1 > 0 else -0.1), R), [(0, 0.55), (0.6, 0.62), (1, 0.3)], 12)
        # a small finned motor where the tube meets the yoke, with its shaft collar
        x = s * 4.15
        spun(p, "Hardware", (s * 4.0, 0, MID.z), (s * 5.55, 0, MID.z), [(0, 1.05), (0.1, 1.2), (0.9, 1.2), (1, 1.0)], 20)
        for i in range(4):
            x0 = s * (4.3 + i * 0.3)
            spun(p, "Detail", (x0, 0, MID.z), (x0 + s * 0.12, 0, MID.z), ring(1.1, 1.55, 0.12, 0.03), 20)
        spun(p, "Red" if s < 0 else "Primary", (s * 5.5, 0, MID.z), (s * 5.95, 0, MID.z), [(0, 0.95), (0.5, 0.9), (1, 0.45)], 18)
        p.bolt(face((s * 5.97, 0, MID.z), Y, Z, Vector((s, 0, 0))), 0, 0, 0, 0.3)
        # hoses from the motors down to the foot
        braid(
            p, [(s * 5.1, 0.6, MID.z - 1.1), (s * 4.7, 1.0, -2.8), (s * 3.2, 0.8, -4.3), (s * 2.4, 0.6, -4.7)], 0.22, "Accent", "Hardware"
        )
    # the lamp behind the vial: a finned housing on the arm with a brass lens ring
    spun(p, "Hardware", (0, 4.6, MID.z), (0, 2.75, MID.z), [(0, 0.9), (0.4, 1.3), (0.75, 1.9), (1, 2.25)], 24)
    spun(p, "Accent", (0, 2.75, MID.z), (0, 2.45, MID.z), ring(1.7, 2.4, 0.3, 0.07), 28)
    for i in range(3):
        y = 4.0 - i * 0.38
        spun(p, "Detail", (0, y, MID.z), (0, y - 0.12, MID.z), ring(0.9, 2.0 + i * 0.12, 0.12, 0.03), 24)
    # the police light bar on an arched bracket over the vial
    top = MID.z + 4.35
    p.bent("Hardware", [(0, 3.6, MID.z + 1.2), (0, 3.2, top - 0.5), (0, 1.6, top), (0, -0.2, top)], [0.8, 0.7, 0.65, 0.6], 0.32, X, 0.07)
    p.slab("Hardware", frame((0, 0, top), X, Y), box(-2.4, -0.62, 2.4, 0.62, 0.3), 0.3, 0.08)
    for s, ch in ((-1, "Red"), (1, "Primary")):
        p.slab(ch, frame((s * 1.32, 0, top + 0.26), X, Y), box(-1.0, -0.52, 1.0, 0.52, 0.34), 0.55, 0.24)
    p.slab("Secondary", frame((0, 0, top + 0.26), X, Y), box(-0.26, -0.56, 0.26, 0.56, 0.1), 0.6, 0.1)

    # everything that rocks with the glass: brass caps, split clamps, the level marks, guard rods and hose stubs
    q = b.node("level", MID, soft=0.05)
    for s in (-1, 1):
        spun(
            q, "Accent", (s * 2.95, 0, 0), (s * 3.95, 0, 0), [(0, 2.2), (0.12, 2.42), (0.45, 2.42), (0.55, 2.05), (0.8, 2.0), (1, 1.3)], 32
        )
        boltring(q, (s * 3.53, 0, 0), Vector((0, s, 0)), Z, 1.65, 8, 0.2)
        # the split clamp: a steel band with two ears and long bolts
        spun(q, "Detail", (s * 2.55, 0, 0), (s * 3.05, 0, 0), ring(1.95, 2.55, 0.5, 0.1), 32)
        for z in (2.62, -2.62):
            f = face(Vector((s * 2.8, 0, z)), X, Y, Vector((0, 0, 1 if z > 0 else -1)))
            q.slab("Hardware", f, box(-0.3, -0.55, 0.3, 0.55, 0.12), 0.35, 0.08)
            for y in (-0.3, 0.3):
                q.bolt(f, 0, y, 0.35, 0.17)
    # the engraved scale: a brass rail low on the front with fine marks, and the two tall lines the bubble has to sit between
    a = math.radians(-38)
    out_ = Vector((0, -math.cos(a), math.sin(a)))
    up_ = Vector((0, math.sin(-a), math.cos(a)))
    f = face(out_ * (VIAL + 0.06), X, up_, out_)
    q.slab("Accent", f, box(-2.5, -0.42, 2.5, 0.42, 0.1), 0.14, 0.04)
    for i in range(17):
        x = -2.24 + i * 0.28
        tall = 0.34 if i % 4 == 0 else 0.18
        q.slab("Hardware", f @ Matrix.Translation((x, 0.4 - tall, 0.12)), box(-0.05, -tall, 0.05, tall), 0.06, 0.01)
    for x in (-1.45, 1.45):
        spun(q, "Hardware", (x - 0.09, 0, 0), (x + 0.09, 0, 0), ring(1.9, VIAL + 0.17, 0.18, 0.04), 40)
    for d in (62, 118, 262):
        a = math.radians(d)
        off = Vector((0, math.cos(a) * 2.32, math.sin(a) * 2.32))
        pipe(q, "Detail", [Vector((x, 0, 0)) + off for x in (-2.9, 2.9)], 0.13, 8, 1)

    # the thick glass tube full of liquid, narrow at the waist rings so that the light breaks on it
    g = b.node("liquid", MID)
    prof = [(i / 24, VIAL * (0.9 + 0.1 * math.sin(math.pi * i / 24) ** 0.5 if 0 < i < 24 else 0.9)) for i in range(25)]
    spun(g, "Glow", Vector((-3.0, 0, 0)), Vector((3.0, 0, 0)), prof, 48)
    # the air bubble, big and clear, on top toward the front, with two little ones that follow it
    o = Vector((0, -math.cos(0.72), math.sin(0.72))) * 1.9
    w = b.node("bubble", MID)
    for x, r in ((0.0, 0.78), (1.35, 0.27), (-1.3, 0.17)):
        c = o + Vector((x, 0, 0))
        half = r * (1.45 if x == 0 else 1.0)
        spun(
            w,
            "Glow",
            c - Vector((half, 0, 0)),
            c + Vector((half, 0, 0)),
            [(0, 0.04), (0.06, r * 0.5), (0.18, r * 0.82), (0.35, r), (0.65, r), (0.82, r * 0.82), (0.94, r * 0.5), (1, 0.04)],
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
