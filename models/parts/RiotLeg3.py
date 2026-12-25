"""Shield Wall: a riot vehicle's leg behind one tall three-panel riot shield, with round hip guards and a broad closed boot.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_riot import *  # noqa: F403
from parts.RiotLeg import CH, I4, V, X_, beam, stripe
from parts.RiotLeg2 import boltf, boltx, clamp, cyl, drum, hexb, hinges, hose, mesh, prism, ram, sleeve, strip

GRADE = "Riot"
PLAIN = 9000
# Everything is a clean low shape that the far model keeps as it is.
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.4))


def along(line, i):
    """The point and the forward normal at point i of a shield's (y, z) profile."""
    P = [Vector((0, y, z)) for y, z in line]
    d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
    n = Vector((0, -d.z, d.y))
    return P[i], n if n.y > 0 else -n


def wall(q, ch, line, widths, t=0.7, lift=0.0, wing=1.1, c=0.22):
    """A riot shield panel: a flat middle and two wings bent back, with cut edges."""
    rings = []
    for i, w in enumerate(widths):
        p, n = along(line, i)
        m = w * 0.56
        sec = [(-w, -wing - t), (-w, -wing - c), (-w + c, -wing), (-m, 0), (m, 0), (w - c, -wing), (w, -wing - c), (w, -wing - t), (m, -t), (-m, -t)]
        rings.append([p + Vector((x, 0, 0)) + n * (h + lift) for x, h in sec])
    q.loft(ch, I4, rings)


def face_at(line, t, x, lift):
    """A point on the face of a panel, t from its first point (0) to its last (1), and the way it looks."""
    f = t * (len(line) - 1)
    i = min(int(f), len(line) - 2)
    (p, n), (p2, n2) = along(line, i), along(line, i + 1)
    n = n.lerp(n2, f - i).normalized()
    return p.lerp(p2, f - i) + Vector((x, 0, 0)) + n * lift, n


def bar_on(q, ch, line, t, x0, x1, r, lift, sides=6):
    a, _ = face_at(line, t, x0, lift)
    b, _ = face_at(line, t, x1, lift)
    cyl(q, ch, a, b, r, sides)


def bolts_on(q, line, spots, lift=0.0, r=0.36):
    for t, x, back in spots:
        p, n = face_at(line, t, x, lift - back)
        hexb(q, p, n, r)


TOP = [(5.1, 8.6), (6.35, 4.8), (7.0, 1.3)]
MID = [(7.2, 0.3), (7.4, -2.8), (7.0, -6.0)]
LOW = [(6.8, -6.9), (5.9, -10.9), (4.2, -15.6)]


def shield_wall(q):
    for line, widths in ((TOP, [3.3, 4.7, 5.0]), (MID, [5.3, 5.6, 5.4]), (LOW, [5.2, 4.7, 3.5])):
        a, b = Vector(line[0]), Vector(line[-1])
        longer = [tuple(a + (a - Vector(line[1])).normalized() * 0.24), line[1], tuple(b + (b - Vector(line[1])).normalized() * 0.24)]
        wall(q, "Hardware", longer, [w + 0.3 for w in widths], 0.55, -0.5)
        wall(q, "Secondary", line, widths, 0.75)
    # top panel: a vision window behind steel bars
    for ch, lift, half, t0, t1 in (("Hardware", 0.18, 2.9, 0.2, 0.66), ("Primary", 0.34, 2.4, 0.26, 0.6)):
        strip(q, ch, [tuple(face_at(TOP, t, 0, lift)[0].yz) for t in (t0, t1)], half, 0, 0.3, 0.1)
    for t in (0.34, 0.5):
        bar_on(q, "Detail", TOP, t, -2.7, 2.7, 0.17, 0.62, 5)
    for x in (-1.5, 0.0, 1.5):
        cyl(q, "Detail", face_at(TOP, 0.2, x, 0.55)[0], face_at(TOP, 0.66, x, 0.55)[0], 0.17, 5)
    p, n = face_at(TOP, 0.86, 0, 0.12)
    stripe(q, p, (-1, 0, 0), Vector((-1, 0, 0)).cross(n) * -1 if n.cross(Vector((-1, 0, 0))).z < 0 else n.cross(Vector((-1, 0, 0))), 5.0, 0.9, 4)
    bolts_on(q, TOP, [(t, s * x, b) for s in (-1, 1) for t, x, b in ((0.12, 2.2, 0.0), (0.86, 4.2, 0.85))])
    # middle panel: the black band of a police van, raised, with a slot and latches
    band = [tuple(face_at(MID, t, 0, 0.22)[0].yz) for t in (0.24, 0.5, 0.76)]
    strip(q, "Primary", band, 3.05, 0, 0.35)
    for x in (-1.6, 0.0, 1.6):
        p, n = face_at(MID, 0.5, x, 0.27)
        beam(q, "Secondary", p - Vector((0, 0, 0.62)), p + Vector((0, 0, 0.62)), 0.34, 0.14)
    for t in (0.12, 0.88):
        bar_on(q, "Hardware", MID, t, -3.0, 3.0, 0.26, 0.26)
    for s in (-1, 1):
        p, n = face_at(MID, 0.5, s * 3.15, 0.25)
        cyl(q, "Accent", p - Vector((0, 0, 1.1)), p + Vector((0, 0, 1.1)), 0.42, 8)
        p, n = face_at(MID, 0.5, s * 4.3, -0.42)
        up = n.cross(Vector((-1, 0, 0)))
        up = up if up.z > 0 else -up
        stripe(q, p, up, (-s, 0, 0.0), 4.6, 0.9, 4)
    bolts_on(q, MID, [(t, s * 4.95, 0.85) for s in (-1, 1) for t in (0.1, 0.9)])
    # lower panel: a mesh guard over the weak foot of the shield, warning edge at the bottom
    p, n = face_at(LOW, 0.3, 0, -0.1)
    up = n.cross(Vector((-1, 0, 0)))
    up = up if up.z > 0 else -up
    # black behind the mesh, so the guard reads against it
    strip(q, "Primary", [tuple(face_at(LOW, t, 0, 0.16)[0].yz) for t in (0.09, 0.3, 0.51)], 2.45, 0, 0.3, 0.1)
    mesh(q, p, (-1, 0, 0), up, 4.6, 3.4, 0.9, 4, 3)
    # a yellow bar on each wing beside the guard, bolted at both ends
    for s in (-1, 1):
        a, b = (face_at(LOW, t, s * 3.6, -0.42)[0] for t in (0.17, 0.47))
        cyl(q, "Accent", a, b, 0.42, 8)
        for t in (0.11, 0.53):
            p, n = face_at(LOW, t, s * 3.6, -0.58)
            hexb(q, p, n, 0.36)
    p, n = face_at(LOW, 0.78, 0, 0.12)
    up = n.cross(Vector((-1, 0, 0)))
    up = up if up.z > 0 else -up
    stripe(q, p, (-1, 0, 0), up, 5.4, 1.1, 4)
    bolts_on(q, LOW, [(t, s * x, b) for s in (-1, 1) for t, x, b in ((0.1, 3.7, 0.4), (0.93, 2.5, 0.0))])
    # hinges between the panels
    for y, z in ((7.15, 0.85), (7.05, -6.45)):
        for x in (-2.7, 2.7):
            hinges(q, (x, y, z), 1.9, 0.52)
    # the back of the shield: ribs, a latch box and bolts
    for line, t, w in ((TOP, 0.55, 3.6), (MID, 0.18, 4.2), (MID, 0.82, 4.2), (LOW, 0.4, 3.8)):
        bar_on(q, "Detail", line, t, -w, w, 0.36, -1.55)
        for x in (-w, w):
            bar_on(q, "Hardware", line, t, x - 0.45, x + 0.45, 0.6, -1.55)
    # tube ram bars down both edges, on clamps
    for s in (-1, 1):
        P = [V(s * 4.0, 3.9, 6.6), V(s * 4.6, 5.0, 0.4), V(s * 4.6, 5.0, -5.6), V(s * 3.6, 2.6, -13.6)]
        for a, b in zip(P, P[1:]):
            cyl(q, "Hardware", a, b, 0.48, 6)
            u = (b - a).normalized()
            for t, ch in ((0.35, "Accent"), (0.65, "Accent")):
                m = a.lerp(b, t)
                cyl(q, ch, m - u * 0.55, m + u * 0.55, 0.6, 6)
        for p in P:
            cyl(q, "Detail", p - V(0, 0, 0.45), p + V(0, 0, 0.45), 0.72, 6)
            cyl(q, "Detail", p, (s * 3.0, p.y + 1.0, p.z), 0.4, 6)


def guard(q, s):
    """The hip guard: two white shield plates on a black frame, hinged along the middle, a vision slot in the upper one."""
    rim = [(-4.9, 20.2), (-3.4, 23.4), (1.2, 23.6), (3.8, 21.2), (3.6, 18.0), (0.9, 12.4), (-1.6, 14.4), (-4.4, 17.2)]
    prism(q, "Hardware", rim, s * 4.0, s * 4.7, 0.2)
    prism(q, "Secondary", [(-4.2, 20.2), (-3.0, 22.8), (1.0, 23.0), (3.2, 21.0), (3.2, 20.2)], s * 4.6, s * 5.2, 0.22)
    prism(q, "Secondary", [(-4.0, 19.0), (3.1, 19.0), (3.0, 18.0), (0.7, 13.4), (-1.3, 15.0), (-3.7, 17.3)], s * 4.6, s * 5.2, 0.22)
    prism(q, "Primary", [(-2.2, 21.0), (1.4, 21.0), (1.4, 22.0), (-2.2, 22.0)], s * 5.1, s * 5.4, 0.1)
    for y0, y1, ch in ((-3.4, -1.4, "Hardware"), (-1.3, 0.7, "Detail"), (0.8, 2.8, "Hardware")):
        cyl(q, ch, (s * 5.05, y0, 19.6), (s * 5.05, y1, 19.6), 0.5, 8)
    boltx(q, s * 5.2, [(-3.3, 20.9), (2.4, 20.9), (-3.0, 18.3), (2.2, 17.8)], 0.34)
    stripe(q, (s * 5.23, -0.3, 17.2), (0, s, 0), (0, 0, 1), 3.4, 1.0, 3)


def thigh(q):
    spun(q, "Hardware", (0, -0.8, 25), (0, -0.8, 23.3), [(0, 3.9), (0.15, 4.4), (0.8, 4.4), (1, 3.8)], 14)
    spun(q, "Primary", (0, -0.8, 23.4), (0, -0.8, 22.3), [(0, 3.4), (0.3, 3.8), (1, 3.0)], 12)
    for i in range(6):
        t = TAU * i / 6 + 0.55
        d = V(math.cos(t), math.sin(t), 0)
        hexb(q, V(0, -0.8, 24.15) + d * 4.3, d, 0.4)
    drum(q, HIP, 4.5, 2.5, 3)
    for s in (-1, 1):
        guard(q, s)
    # the thigh: a black frame, a white vision plate high and a white block low
    beam(q, "Hardware", (0, -0.9, 19.5), (0, 0.6, 12), 2.5, 1.9)
    beam(q, "Hardware", (0, 0.6, 12), (0, 2.5, 2.6), 1.9, 1.5)
    prism(q, "Primary", [(0.6, 22.0), (3.3, 21.4), (4.5, 18.0), (4.3, 13.6), (1.6, 13.4)], -3.4, 3.4, 0.35)
    strip(q, "Secondary", [(3.95, 20.8), (5.0, 18.0), (4.85, 14.2)], [2.2, 2.7, 2.5], 0, 0.7)
    for z in (18.6, 17.0):
        beam(q, "Hardware", (0, 4.95, z - 0.3), (0, 4.95, z + 0.3), 1.9, 0.22)
    stripe(q, (0, 5.0, 14.9), (-1, 0, 0), (0, 0.02, 1), 4.6, 0.9, 4)
    boltf(q, [(s * x, y, z) for s in (-1, 1) for x, y, z in ((1.75, 4.2, 20.2), (2.25, 5.0, 16.2))], 0.36)
    prism(q, "Hardware", [(0.4, 13.0), (3.9, 13.2), (4.1, 10.0), (3.2, 7.2), (0.6, 7.0)], -3.7, 3.7, 0.3)
    strip(q, "Secondary", [(4.55, 12.8), (4.7, 10.2), (3.95, 8.0)], [3.3, 3.4, 2.7], 0, 0.75)
    stripe(q, (0, 4.75, 10.3), (-1, 0, 0), (0, 0.02, 1), 5.6, 1.0, 4)
    boltf(q, [(s * 2.6, 4.6, 12.0) for s in (-1, 1)], 0.36)
    hinges(q, (0, 4.2, 13.4), 3.0, 0.5)
    for s in (-1, 1):
        prism(q, "Secondary", [(1.0, 12.2), (3.2, 12.4), (3.3, 9.6), (2.6, 8.0), (1.0, 8.0)], s * 3.6, s * 4.2, 0.15)
        boltx(q, s * 4.2, [(1.6, 11.4), (2.5, 9.0)], 0.34)
        cyl(q, "Accent", (s * 3.3, 2.0, 15.6), (s * 4.3, 2.0, 15.6), 0.8, 10)
        cyl(q, "Detail", (s * 2.6, 0.8, 12.6), (s * 2.3, 2.4, 4.4), 0.45, 8)
        cyl(q, "Hardware", (s * 2.48, 1.4, 9.5), (s * 2.38, 1.9, 6.8), 0.72, 8)
    # behind: two rams on a yoke, a guard plate and hoses
    cyl(q, "Primary", (-3.0, -4.4, 16.2), (3.0, -4.4, 16.2), 0.8, 10)
    beam(q, "Hardware", (0, -4.4, 16.2), (0, -0.8, 16.8), 0.9, 0.8)
    strip(q, "Secondary", [(-3.9, 21.2), (-4.9, 19.6), (-4.7, 17.6)], [1.7, 2.1, 1.7], 0, 0.7)
    boltf(q, [(x, -4.9, 19.4) for x in (-1.2, 1.2)], 0.36, n=(0, -1, 0))
    for s in (-1, 1):
        cyl(q, "Accent", (s * 2.6, -4.4, 16.2), (s * 3.2, -4.4, 16.2), 1.18, 10)
        a, b = (s * 1.9, -4.4, 15.8), (s * 1.9, -0.2, 4.4)
        ram(q, a, b, 0.72)
        sleeve(q, a, b, 0.38, 1.02, 0.8)
        clamp(q, a, b, 0.8, 0.75)
        hose(q, [(s * 2.6, -1.6, 18.0), (s * 3.2, -3.6, 12.6), (s * 2.9, -1.8, 7.6), (s * 2.1, 0.8, 4.4)])
        cyl(q, "Detail", (s * 3.1, -3.3, 11.8), (s * 2.9, -3.0, 10.6), 0.55, 8)
    cyl(q, "Hardware", (-2.5, -0.2, 4.4), (2.5, -0.2, 4.4), 0.7, 8)


def shin(q):
    drum(q, KNEE, 3.6, 2.2, 3)
    shield_wall(q)
    # the bone
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.5, 2.6, 0.0), (s * 1.4, -2.4, -17.6), 0.65, 0.95)
    for y, z in ((0.4, -8.6), (-1.6, -15.8)):
        cyl(q, "Detail", (-2.4, y, z), (2.4, y, z), 0.5, 8)
        cyl(q, "Accent", (-0.6, y, z), (0.6, y, z), 0.85, 8)
    # two brackets and a ram that hold the shield
    for y0, y1, z in ((2.0, 5.6, -3.0), (-0.2, 4.6, -11.2)):
        for s in (-1, 1):
            beam(q, "Hardware", (s * 2.0, y0, z), (s * 2.0, y1, z), 0.55, 0.65)
            cyl(q, "Detail", (s * 1.2, y1 - 0.4, z), (s * 2.8, y1 - 0.4, z), 0.75, 8)
        cyl(q, "Accent", (-1.0, y0 + 0.8, z), (1.0, y0 + 0.8, z), 0.75, 8)
    ram(q, (0, 0.8, -6.4), (0, 5.2, -5.4), 0.6)
    # the calf: a black shell with a white guard, mesh over the gearbox
    prism(q, "Primary", [(0.2, -1.8), (-1.6, -1.6), (-4.2, -5.6), (-4.0, -8.6), (-2.6, -12.8), (-1.0, -12.6), (0.0, -6.0)], -3.2, 3.2, 0.45)
    strip(q, "Secondary", [(-2.4, -2.5), (-4.6, -5.8), (-4.45, -8.6), (-3.2, -12.0)], [1.7, 2.6, 2.4, 1.5], 0, 0.7)
    stripe(q, (0, -4.63, -7.2), (1, 0, 0), (0, -0.06, 1), 4.4, 1.0, 4)
    for y, z in ((-3.9, -4.6), (-4.0, -10.0)):
        hinges(q, (0, y - 0.45, z), 2.2, 0.48)
    boltf(q, [(s * 1.8, -4.6, -6.0) for s in (-1, 1)], 0.36, n=(0, -1, 0))
    for s in (-1, 1):
        mesh(q, (s * 3.2, -1.9, -7.0), (0, s, 0), (0, 0.1, 1), 2.6, 4.2, 0.55, 3, 3)
        a, b = (s * 2.1, -3.0, -11.4), (s * 1.9, -4.0, -17.0)
        ram(q, a, b, 0.6)
        cyl(q, "Hardware", b, (s * 1.3, -2.2, -16.6), 0.5, 6)
        hose(q, [(s * 2.2, 1.6, -2.6), (s * 3.0, -0.4, -10.4), (s * 2.6, -0.6, -14.2), (s * 1.7, -2.4, -16.8)])
        cyl(q, "Detail", (s * 2.95, -0.35, -10.0), (s * 2.8, -0.5, -11.4), 0.55, 8)
    cyl(q, "Primary", (-2.8, -3.0, -11.4), (2.8, -3.0, -11.4), 0.7, 8)


def foot(q):
    drum(q, ANKLE, 2.8, 1.8, 3)
    beam(q, "Hardware", (0, -2.5, -19.2), (0, -0.6, -23.0), 2.0, 1.5, 3.0, 1.8)
    # one broad closed boot: a black sole with treads, white toe and heel caps, black sides
    prism(q, "Hardware", [(-6.6, -25), (6.6, -25), (7.8, -24.4), (7.0, -23.4), (-6.8, -23.4), (-7.6, -24.2)], -5.0, 5.0, 0.35)
    prism(q, "Primary", [(-4.0, -23.5), (4.4, -23.5), (2.2, -20.8), (-2.4, -20.4)], -4.2, 4.2, 0.4)
    strip(q, "Secondary", [(0.9, -19.7), (3.8, -20.9), (6.9, -23.0)], [2.6, 4.2, 3.6], 0, 0.9)
    strip(q, "Secondary", [(-2.0, -19.9), (-4.8, -21.0), (-6.9, -23.0)], [2.4, 3.6, 2.8], 0, 0.9)
    hinges(q, (0, 0.7, -19.7), 3.0, 0.45)
    stripe(q, (0, 5.0, -21.55), (-1, 0, 0), (0, -0.83, 0.56), 5.6, 1.1, 4)
    stripe(q, (0, -5.6, -21.55), (1, 0, 0), (0, 0.69, 0.72), 4.4, 1.0, 3)
    boltf(q, [(s * x, y, z) for s in (-1, 1) for x, y, z in ((2.3, 2.4, -20.35), (3.3, 6.2, -22.45))], 0.36, n=(0, 0.4, 1))
    boltf(q, [(s * 2.3, -3.8, -20.6) for s in (-1, 1)], 0.36, n=(0, -0.4, 1))
    for s in (-1, 1):
        prism(q, "Secondary", [(-2.4, -21.4), (1.8, -21.6), (3.4, -23.3), (-3.6, -23.3)], s * 4.1, s * 4.8, 0.2)
        boltx(q, s * 4.8, [(-2.2, -22.4), (1.8, -22.6)], 0.36)
        for y in (-4.4, 4.2):
            prism(q, "Hardware", [(y - 1.3, -25), (y + 1.3, -25), (y + 0.8, -23.0), (y - 0.8, -23.0)], s * 4.6, s * 5.7, 0.2)
            cyl(q, "Accent", (s * 5.6, y, -23.9), (s * 5.95, y, -23.9), 0.6, 10)
        ram(q, (s * 2.4, 1.8, -22.4), (s * 2.0, -1.4, -19.2), 0.4)
    # tube bumper round the toe
    P = [V(-4.6, 6.4, -23.0), V(-2.8, 7.55, -22.9), V(2.8, 7.55, -22.9), V(4.6, 6.4, -23.0)]
    for a, b in zip(P, P[1:]):
        cyl(q, "Detail", a, b, 0.4, 8)
    for p in P[1:3]:
        cyl(q, "Accent", p - V(0.55, 0, 0), p + V(0.55, 0, 0), 0.55, 8)
    for x in (-2.0, 2.0):
        cyl(q, "Hardware", (x, 6.0, -23.4), (x, 7.55, -22.9), 0.4, 6)


def build():
    b = Remake("RiotLeg3", (12, 16, 50), COL, MESHES)
    look(b, **LOOK)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + name, soft=0))
    return b
