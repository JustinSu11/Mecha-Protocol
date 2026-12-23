"""Pogo Stick: a reverse-joint leg that is one huge pogo stick bent like a bird's leg. A painted frame for the thigh, a great coil
spring around a chrome rod for the shin, foot pegs, and a fat rubber tip that carries the mech. A bike lamp shows the way.

Made from scratch together with its effect. The pieces are those of a pogo stick: a tube frame with handlebar grips, a cast foot
rest with pegs, a guide block with a cotter pin in a rod with holes, a coil spring in cups and a rubber foot (US patent 2793036,
https://patents.google.com/patent/US2793036A/en, and https://www.smithsonianmag.com/science-nature/how-the-pogo-stick-leapt-from-classic-toy-to-extreme-sport-18123864/).
The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

import math

from kit.remake import TAU, Matrix, Remake, Vector, bead, box, coil, frame, noise, pipe, shell

GRADE = "Junk"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Red pogo paint, a yellow spring, black rubber and iron, and dull chrome.
PAINTS = {"Primary": "#b8321f", "Secondary": "#e9a21b", "Hardware": "#1d1c1f", "Detail": "#9a9da1", "Glow": "#f6c878"}
GLOW = "#f6c878"


MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Hardware.Shin": [("shin", ("Hardware",))],
    "Detail.Shin": [("shin", ("Detail",))],
    # The spring is all of Secondary on the shin, so that the scene can let it breathe.
    "Secondary.Shin": [("spring", None), ("shin", ("Secondary",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary",))],
    "Hardware.Foot": [("foot", ("Hardware",))],
    "Detail.Foot": [("foot", ("Detail",))],
}

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# The joints: y is forward, so a knee that bends backward is at -y.
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
THIGH, SHIN = KNEE - HIP, ANKLE - KNEE


def worn(point, _facing):
    """Paint that is darker and dirtier in patches, as on a toy that stood in the rain."""
    much = 0.65 * noise.noise(point * 0.45) + 0.35 * noise.noise(point * 1.6)
    return 0.56 if much > 0.27 else 0.8 if much > 0.1 else 1.0


SHADES = {"Primary": worn}


def turned(p, color, a, b, profile, sides=24):
    p.turned(color, a, b, profile, sides)


def collar(p, color, at, way, radius, long):
    """A short band with rounded edges around the line `way`."""
    way = way.normalized()
    a, b = at - way * long / 2, at + way * long / 2
    turned(p, color, a, b, [(0, radius * 0.86), (0.14, radius), (0.86, radius), (1, radius * 0.86)])


def joint(p, at, radius, half, caps):
    """A drum across the leg, with a painted cap, a nut and a ring of bolts on each side."""
    a, b = at - X * half, at + X * half
    turned(
        p,
        "Hardware",
        a,
        b,
        [
            (0, radius * 0.72),
            (0.07, radius),
            (0.24, radius),
            (0.27, radius * 0.8),
            (0.73, radius * 0.8),
            (0.76, radius),
            (0.93, radius),
            (1, radius * 0.72),
        ],
        28,
    )
    for end, s in ((a, -1), (b, 1)):
        turned(p, caps, end - X * s * 0.1, end + X * s * 0.35, [(0, radius * 0.66), (0.6, radius * 0.66), (1, radius * 0.52)])
        turned(p, "Detail", end + X * s * 0.3, end + X * s * 0.75, [(0, radius * 0.3), (0.8, radius * 0.3), (1, radius * 0.2)], 6)
        for i in range(6):
            t = TAU * i / 6 + 0.4
            c = end + X * s * 0.2 + (Y * math.cos(t) + Z * math.sin(t)) * radius * 0.82
            turned(p, "Detail", c, c + X * s * 0.35, [(0, radius * 0.1), (1, radius * 0.08)], 6)


def grip(p, root, way, long, radius):
    """A rubber handlebar grip with ribs and a flange at both ends."""
    way = way.normalized()
    ribs = [(0, radius * 1.45), (0.07, radius * 1.45), (0.1, radius)]
    for i in range(5):
        t = 0.14 + i * 0.15
        ribs += [(t, radius), (t + 0.04, radius * 1.18), (t + 0.09, radius * 1.18), (t + 0.12, radius)]
    ribs += [(0.9, radius), (0.93, radius * 1.3), (1, radius * 1.05)]
    turned(p, "Hardware", root, root + way * long, ribs, 16)


def lamp(p):
    """A bike's headlamp on a bracket in front of the thigh: a chrome bullet, a bezel and a ribbed lens."""
    at = Vector((0, 4.6, 14.2))
    pipe(p, "Hardware", [(0, -0.6, 14.6), (0, 2.2, 13.3), (0, 4.4, 12.6)], 0.5, 10)
    turned(
        p,
        "Detail",
        at - Y * 2.6,
        at + Y * 1.5,
        [(0, 0.2), (0.12, 1.0), (0.35, 1.7), (0.65, 2.05), (0.86, 2.15), (0.88, 2.45), (1, 2.4)],
        28,
    )
    turned(p, "Hardware", at + Y * 1.45, at + Y * 1.9, [(0, 2.45), (0.5, 2.55), (1, 2.3), (0.98, 1.9), (0.2, 1.85)], 28)
    turned(p, "Glow", at + Y * 1.5, at + Y * 2.45, [(0, 1.88), (0.45, 1.7), (0.8, 1.0), (1, 0.15)], 28)
    for i in (-1, 0, 1):
        p.loft(
            "Hardware",
            Matrix.Translation((i * 0.8, at.y + 1.9, at.z)),
            [
                [(-0.09, 0, -1.6), (0.09, 0, -1.6), (0.09, 0.6, -0.9), (-0.09, 0.6, -0.9)],
                [(-0.09, 0, 1.6), (0.09, 0, 1.6), (0.09, 0.6, 0.9), (-0.09, 0.6, 0.9)],
            ],
        )
    turned(p, "Primary", at - Y * 0.5 + Z * 1.9, at - Y * 0.5 + Z * 2.7, [(0, 0.55), (0.6, 0.45), (1, 0.15)], 14)


def thigh(p):
    way = THIGH.normalized()
    front = Vector((0, -way.z, way.y)) * (1 if -way.z > 0 else -1)
    # The plate that holds it to the mech.
    turned(p, "Hardware", (0, 0, 25), (0, 0, 23.6), [(0, 4.9), (0.15, 5.2), (0.8, 5.2), (1, 4.6)], 32)
    turned(p, "Primary", (0, 0, 23.65), (0, 0, 22.2), [(0, 4.2), (0.3, 4.2), (1, 3.0)], 32)
    for i in range(8):
        t = TAU * i / 8
        p.bolt(frame((0, 0, 23.6), X, Y) @ Matrix.Rotation(math.pi, 4, "X"), 4.55 * math.cos(t), 4.55 * math.sin(t), 0, 0.34, "Detail")
    joint(p, HIP, 3.0, 4.9, "Secondary")
    # The frame: two fat painted tubes from the hip to the knee, with welds, hose clamps and cross bars.
    for s in (1, -1):
        a, b = HIP + X * s * 4.0, KNEE + X * s * 4.0
        pipe(p, "Primary", [a, a.lerp(b, 0.5), b], 1.45, 16, 1)
        for t in (0.16, 0.8):
            collar(p, "Detail", a.lerp(b, t), b - a, 1.7, 0.75)
            turned(p, "Hardware", a.lerp(b, t) + X * s * 1.5, a.lerp(b, t) + X * s * 1.95, [(0, 0.42), (0.8, 0.42), (1, 0.3)], 6)
        collar(p, "Hardware", a.lerp(b, 0.88), b - a, 1.75, 1.3)
    for t in (0.24, 0.7):
        c = HIP.lerp(KNEE, t)
        pipe(p, "Hardware", [c - X * 3.5, c + X * 3.5], 0.65, 12, 1)
        for s in (1, -1):
            bead(
                p,
                [c + X * s * 2.65 + Vector((0, math.cos(k), math.sin(k))) * 0.75 for k in [TAU * i / 8 for i in range(9)]],
                0.17,
                "Detail",
                1,
            )
    # The strong middle: a deep painted beam between the tubes, open at both joints.
    start, end = HIP.lerp(KNEE, 0.12), HIP.lerp(KNEE, 0.84)
    shell(
        p,
        "Primary",
        [start + front * 0.3, start.lerp(end, 0.45) + front * 1.0, end + front * 0.2],
        [(2.6, 1.6), (3.2, 3.5), (3.0, 3.0), (2.1, 1.3)],
        front,
        0,
        1,
        X,
    )
    shell(
        p,
        "Primary",
        [start - front * 0.3, start.lerp(end, 0.5) - front * 1.2, end - front * 0.3],
        [(2.2, 1.0), (3.0, 2.3), (2.0, 1.0)],
        -front,
        0,
        1,
        X,
    )
    # A patch from another junk, riveted on each flank, and a number plate.
    for s in (1, -1):
        c = HIP.lerp(KNEE, 0.47)
        place = frame(c + X * s * 3.0, way, front) if way.cross(front).x * s > 0 else frame(c + X * s * 3.0, -way, front)
        p.slab("Secondary", place, [(-3.4, -1.5), (2.2, -1.8), (3.2, -0.3), (2.6, 1.6), (-2.8, 1.4)], 0.55, 0.14)
        for x, y in ((-2.7, -0.9), (1.9, -1.2), (2.2, 1.0), (-2.3, 0.9), (-0.2, -1.25), (0.0, 1.0)):
            p.bolt(place, x, y, 0.55, 0.27, "Detail")
    # The pogo's handlebar across the top, with its grips.
    bar = HIP.lerp(KNEE, 0.2) + front * 3.6
    pipe(p, "Detail", [bar - X * 4.2, bar + X * 4.2], 0.62, 14, 1)
    collar(p, "Hardware", bar, X, 1.15, 1.8)
    pipe(p, "Hardware", [bar, bar - front * 1.6], 0.75, 10, 1)
    for s in (1, -1):
        grip(p, bar + X * s * 3.4, X * s, 2.55, 0.72)
    lamp(p)
    # An old air bottle strapped to the back of the thigh, with its valve and hose.
    a, b = HIP.lerp(KNEE, 0.2) - front * 3.2, HIP.lerp(KNEE, 0.68) - front * 3.2
    turned(p, "Secondary", a, b, [(0, 0.5), (0.06, 1.4), (0.14, 1.9), (0.86, 1.9), (0.94, 1.4), (1, 0.5)], 24)
    for t in (0.25, 0.72):
        collar(p, "Hardware", a.lerp(b, t), b - a, 2.1, 0.85)
    turned(p, "Detail", a, a - way * 1.0, [(0, 0.5), (0.5, 0.5), (0.55, 0.85), (1, 0.75)], 8)
    pipe(p, "Hardware", [a - way * 0.9, a - way * 1.6 + X * 1.6, HIP.lerp(KNEE, 0.05) + X * 2.6], 0.26, 8, 4)
    # A black cable from the lamp down to the knee.
    pipe(p, "Hardware", [(0.5, 2.3, 14), (2.2, 1.2, 12), (2.6, -2.6, 9), (2.3, -5.5, 6.5)], 0.22, 8, 5)


def shin(p, s_):
    way = SHIN.normalized()
    front = Vector((0, -way.z, way.y))
    front = front if front.y > 0 else -front
    joint(p, KNEE, 1.95, 5.3, "Primary")

    def on(t):
        return KNEE + SHIN * t

    # The neck under the knee and the guide block, held by a clamp with two bolts.
    turned(p, "Hardware", on(0), on(0.1), [(0, 1.5), (1, 1.7)])
    turned(p, "Primary", on(0.075), on(0.19), [(0, 1.8), (0.15, 3.4), (0.3, 3.7), (0.72, 3.7), (0.75, 4.4), (0.94, 4.4), (1, 3.4)], 32)
    collar(p, "Detail", on(0.118), way, 3.95, 0.55)
    for x in (-1, 1):
        for t in (-1, 1):
            c = on(0.16) + X * x * 3.0 + front * t * 2.2
            turned(p, "Detail", c, c - way * 1.25, [(0, 0.42), (0.8, 0.42), (1, 0.26)], 6)
    # The rod with its holes and the cotter pin that sets the spring.
    turned(p, "Detail", on(0.17), on(0.99), [(0, 1.35), (1, 1.35)], 20)
    for i in range(7):
        c = on(0.27 + 0.075 * i)
        turned(p, "Hardware", c - X * 1.42, c + X * 1.42, [(0, 0.34), (1, 0.34)], 10)
    pin = on(0.27)
    pipe(p, "Hardware", [pin - X * 2.0, pin + X * 2.0], 0.3, 8, 1)
    # The spring, thick, with flat end coils.
    a, b = on(0.205), on(0.78)
    coil(s_, "Secondary", a, b, 3.55, 5.5, 0.82, 12, 24)
    for c, k in ((a, 1), (b, -1)):
        turned(p, "Hardware", c - way * k * 0.9, c + way * k * 0.35, [(0, 3.9), (0.2, 4.45), (0.75, 4.45), (1, 4.1)], 32)
    # The cast foot rest under the spring, with its two pegs.
    turned(p, "Primary", on(0.805), on(0.93), [(0, 4.1), (0.25, 4.1), (0.45, 3.0), (0.75, 2.2), (1, 2.0)], 28)
    peg = on(0.845)
    for s in (1, -1):
        pipe(p, "Hardware", [peg + X * s * 2.0, peg + X * s * 4.6], 1.0, 12, 1)
        # A flat tread plate with teeth on top, as wide as a foot needs.
        c = peg + X * s * 4.55
        p.slab("Detail", frame(c - Z * 0.5, X, Y), box(-1.4, -2.5, 1.4, 2.5), 1.0, 0.3)
        p.slab("Hardware", frame(c + Z * 0.45, X, Y), box(-1.0, -2.1, 1.0, 2.1), 0.3, 0.08)
        for i in range(4):
            for k in (-0.7, 0.7):
                q = c + Y * (-1.65 + 1.1 * i) + X * k
                turned(p, "Detail", q + Z * 0.6, q + Z * 1.2, [(0, 0.34), (1, 0.14)], 6)
        turned(p, "Primary", c + Y * 0 + X * s * 1.35, c + X * s * 1.45, [(0, 0.8), (1, 0.6)], 14)


def foot(p):
    joint(p, ANKLE, 2.3, 4.6, "Secondary")
    tip = Vector((0, 1.0, -25))
    top = Vector((0, 2.0, -20.3))
    # The neck: the end of the rod, between two cheek plates.
    pipe(p, "Detail", [ANKLE, top], 1.5, 18, 1)
    for s in (1, -1):
        place = frame((s * 2.55, 0, 0), Y, Z) if s > 0 else frame((s * 2.55, 0, 0), -Y, Z)
        cheek = [(s * y, z) for y, z in ((2.4, -16.0), (5.6, -16.6), (6.4, -21.6), (-2.6, -21.6), (0.4, -18.0))]
        p.slab("Primary", place, cheek if s > 0 else cheek[::-1], 0.65, 0.16)
        for y, z in ((-0.6, -20.7), (4.8, -20.7), (4.3, -17.8)):
            p.bolt(place, s * y, z, 0.65, 0.36, "Detail")

    def oval(rx, ry, z, y=tip.y):
        return [(math.cos(TAU * i / 40) * rx, y + math.sin(TAU * i / 40) * ry, z) for i in range(40)]

    here = Matrix.Identity(4)
    # The painted shoe, a chrome band around it and the fat ribbed rubber foot.
    p.loft("Primary", here, [oval(rx, ry, z) for z, rx, ry in ((-22.4, 5.1, 6.5), (-21.6, 5.0, 6.4), (-20.6, 3.8, 5.0), (-19.9, 2.6, 3.3))])
    p.loft(
        "Detail",
        here,
        [oval(rx, ry, z) for z, rx, ry in ((-22.95, 5.25, 6.7), (-22.7, 5.55, 7.0), (-22.35, 5.55, 7.0), (-22.1, 5.2, 6.65))],
    )
    rubber = (
        (-25, 5.0, 6.6),
        (-24.75, 5.7, 7.5),
        (-24.2, 5.8, 7.6),
        (-24.0, 5.25, 6.9),
        (-23.75, 5.3, 6.95),
        (-23.5, 5.7, 7.45),
        (-23.1, 5.55, 7.3),
        (-22.8, 4.8, 6.3),
    )
    p.loft("Hardware", here, [oval(rx, ry, z) for z, rx, ry in rubber])
    for i in range(10):
        t = TAU * i / 10 + 0.31
        c = Vector((math.cos(t) * 5.05, tip.y + math.sin(t) * 6.45, -22.2))
        turned(p, "Detail", c, c + Z * 0.55, [(0, 0.4), (0.7, 0.36), (1, 0.18)], 10)
    # A toe plate in front and a spur behind, so that it reads as a foot.
    toe = [(-3.0, 5.6), (3.0, 5.6), (2.4, 9.5), (1.1, 9.95), (-1.1, 9.95), (-2.4, 9.5)]
    p.slab("Secondary", frame((0, 0, -23.3), X, Y), toe, 1.0, 0.3)
    for x in (-1.5, 0, 1.5):
        turned(p, "Detail", (x, 8.6, -22.35), (x, 8.6, -21.9), [(0, 0.4), (1, 0.25)], 8)
    pipe(p, "Hardware", [(0, -2.0, -22.0), (0, -6.6, -22.8), (0, -8.3, -24.4)], 1.0, 10, 4)
    turned(p, "Secondary", (0, -8.35, -23.9), (0, -8.35, -25), [(0, 1.15), (0.6, 1.5), (1, 1.3)], 16)


def build():
    b = Remake("JunkReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.35, 0.45), Secondary=(0.45, 0.4), Hardware=(0.3, 0.6), Detail=(0.85, 0.3))
    nodes = {name: b.node(name, soft=0.08) for name in ("thigh", "shin", "foot", "spring")}
    thigh(nodes["thigh"])
    shin(nodes["shin"], nodes["spring"])
    foot(nodes["foot"])
    return b
