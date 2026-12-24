"""Shock Tower: a four-legged mech's leg that is one huge truck shock, an orange coil between two white cups cut from tanks.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved; the finish
follows rat rods (https://en.wikipedia.org/wiki/Rat_rod) and improvised fighting vehicles
(https://en.wikipedia.org/wiki/Improvised_fighting_vehicle). y is forward, z is up, x is sideways.
Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.tier_salvage import *  # noqa: F403
from parts.SalvageQuadLeg import ANKLE, KNEE, MESHES, THIGH, TIP, YY, Axis, beam, clamp, digits, disc, hexb, hose, mount, out_, pane, ram, rect, steel, tube, vents

GRADE = "Salvage"
PLAIN = 9000

SHOCK = Axis(V(-2.97, 0, 17.67), V(12.74, 0, -9.77))


def lathe(q, ch, ax, prof, sides=14):
    """A turned piece along the run, as (t, radius)."""
    t0, t1 = prof[0][0], prof[-1][0]
    spun(q, ch, ax(t0), ax(t1), [((t - t0) / (t1 - t0), r) for t, r in prof], sides)


def around(ax, t, r, a):
    """A point of a round run at the angle a, and the way out there: 0 is the outer face, a quarter turn is the +y flank."""
    way = ax.n * math.cos(a) + YY * math.sin(a)
    return ax(t) + way * r, way


def bolt_ring(q, ax, t, r, n=10, turn=0.2, size=0.34):
    for i in range(n):
        at, way = around(ax, t, r - 0.1, TAU * i / n + turn)
        hexb(q, at, way, size)


def on_round(ax, t, r, a):
    """A frame that lies on a round run, x along it."""
    at, way = around(ax, t, r, a)
    up = way.cross(ax.u)
    return frame(at, ax.u, up)


def reading(f, a):
    """The same frame, turned so that a number on the +y flank stands upright."""
    return f @ Matrix.Rotation(math.pi, 4, "Z") if a > 0 else f


def strap_round(q, ax, t, r, a=0.5):
    """SIGNATURE. A ratchet strap round a cup, with its buckle."""
    pts = [around(ax, t, r + 0.12, TAU * i / 14)[0] for i in range(14)]
    q.bent("Gold", pts + pts[:2], [0.95] * 16, 0.24, ax.u, 0.04)
    at, way = around(ax, t, r + 0.45, a)
    side = way.cross(ax.u)
    for s in (-1, 1):
        beam(q, "Ivory", at + side * s * 0.6 - ax.u * 0.85, at + side * s * 0.6 + ax.u * 0.85, 0.22, 0.22, way)
    tube(q, "Hardware", at - side * 0.95 + way * 0.15, at + side * 0.95 + way * 0.15, 0.38)
    q.bent("Primary", [at + way * 0.45, at + way * 0.85 + side * 1.1, at + way * 0.8 + side * 2.2], [0.8, 0.7, 0.6], 0.2, ax.u, 0.04)


def thigh(q):
    """A teal air tank from a truck, strapped on two saddles, with rams under the bone."""
    T = THIGH
    mount(q, "Accent")
    beam(q, "Hardware", T(3.0, -0.4), T(19.0, -0.4), 1.3, 1.1)
    axis = Axis(T(0.0, 1.8), T(19.5, 1.8))
    lathe(q, "Accent", axis, [(4.6, 2.0), (5.4, 3.5), (14.6, 3.5), (15.8, 2.2)])
    lathe(q, "Secondary", axis, [(9.0, 3.72), (11.6, 3.72)])
    lathe(q, "Ivory", axis, [(4.05, 2.55), (4.8, 2.8)], 12)
    lathe(q, "Primary", axis, [(3.4, 0.9), (4.2, 1.15)], 8)
    hexb(q, axis(3.45), -axis.u, 0.55, "Ivory")
    for i in range(6):
        hexb(q, around(axis, 4.1, 1.95, TAU * i / 6 + 0.2)[0], -axis.u, 0.32)
    hose(q, [axis(3.6, 0.0, 0.6), T(2.6, 1.9, 2.4), T(2.8, 0.6, 3.5), T(3.6, 0.0, 3.4)], 0.34)
    for t in (6.4, 13.6):
        lathe(q, "Hardware", axis, [(t - 0.6, 3.8), (t + 0.6, 3.8)])
        bolt_ring(q, axis, t, 3.85, 8, 0.4)
        beam(q, "Ivory", T(t, -1.8), T(t, -0.2), 2.4, 0.7)
    lathe(q, "Ivory", axis, [(15.6, 1.2), (16.6, 1.0)], 8)
    lathe(q, "Primary", axis, [(16.5, 0.7), (17.3, 0.7)], 8)
    for s in (-1, 1):
        f = on_round(axis, 10.3, 3.74, s * 1.45)
        digits(q, reading(f, s), "81", 1.9, "Accent")
        steel(q, on_round(axis, 10.3, 3.68, s * 0.35), 2.2, 1.9, 0.0, 2, 2)
    vents(q, on_round(axis, 10.3, 3.62, 0.0) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 1.6, 2, 0.8, 0.45)
    for s in (-1, 1):
        ram(q, T(3.6, -3.0, s * 1.5), T(16.2, -3.3, s * 1.5), 0.85, "Primary")
    for t in (3.6, 16.2):
        beam(q, "Ivory", T(t, -0.6), T(t, -3.3), 1.0, 0.7)
    for t in (8.0, 12.0):
        steel(q, T.under(t, -1.6), 3.4, 2.4, 0.0, 2, 1, 0.34, "Ivory" if t < 10 else "Primary")
    hose(q, [T(3.4, 0.0, 3.4), T(7.5, -1.9, 3.5), T(12.5, -1.9, 3.6), T(17.6, -0.4, 3.0)], 0.38)


def shin(q):
    A = SHOCK
    disc(q, KNEE, 4.5, 3.2, "Primary", "Secondary", 5)
    for y, ch, half in ((0.0, "Ivory", 0.65), (-2.9, "Accent", 0.4), (2.9, "Accent", 0.4)):
        spun(q, ch, KNEE + YY * (y - half), KNEE + YY * (y + half), [(0, 3.4), (1, 3.4)], 12)
    for a in (2.5, 3.7):
        way = V(math.cos(a), 0, math.sin(a))
        hexb(q, KNEE + way * 3.35, way, 0.36)
    # the bracket that carries the shock on the knee
    for s in (-1, 1):
        ends = (A(3.4, -0.4), A(7.4, -0.8))
        for e in ends:
            beam(q, "Accent", KNEE + YY * s * 4.95, e + YY * s * 4.95, 0.3, 0.75)
            tube(q, "Ivory", e + YY * s * 3.6, e + YY * s * 5.3, 0.6)
            hexb(q, e + YY * s * 5.25, YY * s, 0.42)
        beam(q, "Accent", ends[0] + YY * s * 4.95, ends[1] + YY * s * 4.95, 0.3, 0.6)
    # the damper inside: a dark tube, a bright rod
    lathe(q, "Hardware", A, [(8.0, 1.85), (19.0, 1.85)], 10)
    lathe(q, "Detail", A, [(18.6, 1.15), (25.0, 1.15)], 8)
    for t, ch, r in ((12.4, "Ivory", 2.15), (15.6, "Accent", 2.15), (18.9, "Ivory", 2.3), (22.0, "Accent", 1.55)):
        lathe(q, ch, A, [(t - 0.35, r), (t + 0.35, r)], 8)
    # the coil
    turns, n = 4.6, 52
    path = [around(A, 10.6 + 12.2 * i / n, 3.6, turns * TAU * i / n)[0] for i in range(n + 1)]
    pipe(q, "Primary", path, 0.9, 8, 1)
    # the upper cup: a white tank end with its flange, a filler cap and a strap
    lathe(q, "Secondary", A, [(0.2, 2.3), (1.4, 3.8), (8.2, 4.4)])
    lathe(q, "Ivory", A, [(8.0, 4.75), (9.1, 4.75)])
    lathe(q, "Hardware", A, [(9.0, 4.0), (10.2, 3.6)])
    bolt_ring(q, A, 8.55, 4.75, 10)
    lathe(q, "Ivory", A, [(-0.5, 1.7), (-0.1, 2.4), (0.35, 2.85)])
    bolt_ring(q, A, -0.15, 2.4, 6, 0.3)
    lathe(q, "Accent", A, [(-1.2, 1.0), (-0.3, 1.0)], 8)
    hexb(q, A(-1.2), -A.u, 0.6, "Ivory")
    strap_round(q, A, 4.6, 4.12, 0.55)
    for s in (-1, 1):
        steel(q, on_round(A, 3.2, 3.95, s * 1.55), 2.6, 1.9, 0.0, 2, 2)
        steel(q, on_round(A, 6.6, 4.2, s * 1.55), 2.0, 2.2, 0.0, 2, 2, 0.34, "Accent")
    vents(q, on_round(A, 2.9, 3.95, 0.0), 1.8, 3, 0.75, 0.0)
    f = on_round(A, 6.4, 4.2, 0.0)
    pane(q, "Accent", f, rect(2.4, 2.8, 0.5), 0.34, 0.1)
    for x in (-0.6, 0.6):
        for y in (-0.8, 0.8):
            hexb(q, f @ V(x, y, 0.34), out_(f), 0.3)
    bolt_ring(q, A, 1.5, 3.92, 8, 0.4)
    bolt_ring(q, A, 9.6, 3.9, 8, 0.1)
    # the back of the upper cup: the donor's number on one quarter, louvres on the other, a steel seam between
    f = on_round(A, 2.7, 3.92, 2.3)
    pane(q, "Accent", f, rect(3.2, 3.0, 0.6), 0.34, 0.1)
    digits(q, reading(f, 1) @ Matrix.Translation((0, 0, 0.34)), "63", 1.8)
    f = on_round(A, 2.7, 3.92, -2.3)
    steel(q, f, 3.0, 3.0, 0.0, 2, 2)
    vents(q, f, 1.8, 2, 0.85, 0.34)
    seam = [around(A, t, r + 0.08, math.pi)[0] for t, r in ((1.6, 3.85), (4.6, 4.12), (8.0, 4.4))]
    q.bent("Ivory", seam, [0.8] * 3, 0.24, YY, 0.04)
    for t, r in ((2.0, 3.9), (3.4, 4.02)):
        at, way = around(A, t, r + 0.2, math.pi)
        hexb(q, at, way, 0.36)
    # the lower cup: the biggest white piece, with the donor's number
    lathe(q, "Hardware", A, [(22.2, 3.7), (23.4, 4.2)])
    lathe(q, "Ivory", A, [(23.2, 4.85), (24.3, 4.85)])
    bolt_ring(q, A, 23.75, 4.85, 10)
    lathe(q, "Secondary", A, [(24.2, 4.55), (28.6, 4.35), (31.4, 3.0)])
    lathe(q, "Hardware", A, [(31.3, 2.5), (33.4, 2.2)], 10)
    lathe(q, "Ivory", A, [(31.9, 2.85), (32.6, 2.85)], 10)
    for s in (-1, 1):
        f = on_round(A, 26.8, 4.5, s * 1.57)
        pane(q, "Accent", f, rect(4.6, 3.8, 0.8), 0.3, 0.1)
        digits(q, reading(f, s) @ Matrix.Translation((0, 0, 0.32)), "63", 2.4)
        hexb(q, around(A, 30.0, 3.85, s * 1.2)[0], around(A, 30.0, 3.85, s * 1.2)[1], 0.42)
    for a in (0.0, math.pi):
        f = on_round(A, 26.6, 4.5, a)
        steel(q, f, 3.8, 2.8, 0.0, 3, 2)
        vents(q, f, 2.0, 2, 0.85, 0.32)
    strap_round(q, A, 29.3, 4.15, 2.3)
    bolt_ring(q, A, 25.0, 4.55, 7, 0.3)
    # the bone on the inside of the bend, the reservoir beside it and a ram
    bone = Axis(KNEE, ANKLE)
    beam(q, "Hardware", KNEE, ANKLE, 1.35, 1.1)
    for t, ch in ((5.6, "Accent"), (10.4, "Ivory"), (15.2, "Primary"), (20.0, "Ivory")):
        beam(q, ch, bone(t - 0.45), bone(t + 0.45), 1.75, 1.45)
        for s in (-1, 1):
            hexb(q, bone(t, 0, s * 1.75), YY * s, 0.36)
    for s in (-1, 1):
        tank = Axis(A(13.0, -6.0, s * 3.0), A(23.0, -5.6, s * 3.0))
        lathe(q, "Accent" if s > 0 else "Primary", tank, [(0.0, 0.8), (0.8, 1.45), (7.6, 1.45), (8.4, 0.9)], 10)
        for t in (2.2, 6.0):
            lathe(q, "Hardware", tank, [(t - 0.35, 1.68), (t + 0.35, 1.68)], 8)
        lathe(q, "Ivory", tank, [(8.3, 0.7), (9.4, 0.7)], 6)
        hose(q, [tank(9.2), A(23.6, -5.2, s * 3.6), A(25.0, -4.2, s * 3.4)], 0.34)
        hose(q, [tank(0.2), A(10.6, -5.4, s * 3.6), A(7.6, -4.4, s * 3.0)], 0.34)
    for t in (15.2, 19.0):
        beam(q, "Ivory", A(t, -4.6, -3.2), A(t, -4.6, 3.2), 0.45, 0.45, A.n)
        beam(q, "Ivory", A(t, -2.0), A(t + 0.4, -6.0), 0.6, 0.5)
    ram(q, bone(5.0, -2.2), bone(19.5, -2.0), 0.95, "Primary")
    for t, h in ((5.0, -2.2), (19.5, -2.0)):
        beam(q, "Ivory", bone(t), bone(t, h), 0.9, 0.6)


def foot(q):
    """The needle: a long thin point in teal and white sleeves."""
    disc(q, ANKLE, 2.8, 2.4, "Primary", "Ivory", 5)
    ax = Axis(ANKLE, TIP)
    L = (TIP - ANKLE).length
    lathe(q, "Hardware", ax, [(0.8, 1.9), (3.4, 1.7), (L, 0.1)], 10)
    lathe(q, "Ivory", ax, [(2.2, 2.45), (3.0, 2.45)], 10)
    bolt_ring(q, ax, 2.6, 2.45, 8)
    lathe(q, "Secondary", ax, [(3.1, 2.15), (5.0, 1.55)], 10)
    lathe(q, "Primary", ax, [(4.9, 1.75), (5.6, 1.7)], 10)
    for s in (-1, 1):
        f = ax.side(3.0, 0.3, 1.9, s)
        u = 1 if s < 0 else -1
        pts = [(u * x, y) for x, y in ((-2.0, -1.2), (0.4, -1.5), (3.4, -0.2), (0.4, 1.4), (-2.0, 1.3))]
        pane(q, "Accent", f, pts if u > 0 else pts[::-1], 0.55, 0.18)
        for x in (-1.2, 0.4):
            hexb(q, f @ V(u * x, 0, 0.55), YY * s, 0.36)
    pane(q, "Primary", frame(ax(3.0, 2.0), ax.u, YY), [(-2.3, -1.0), (0.8, -0.9), (3.2, 0), (0.8, 0.9), (-2.3, 1.0)], 0.6, 0.18)
    hexb(q, ax(2.2, 2.6), ax.n, 0.4)


def build():
    b = Remake("SalvageQuadLeg2", (40, 18, 43), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node("keep" + name, soft=0)
        make(q)
        if name == "shin":
            chips(q, 5, 5, "Secondary", 0.8, "Hardware")  # scratches down to the metal
    return b
