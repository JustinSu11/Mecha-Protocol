"""Siege wheel: a black tire with thick iron cleats, a deep iron rim with keyed bands and slab spokes, and a holder of layered
slabs with shock absorbers and a heavy fender. Joined at the top. It rolls around x. y is forward, z is up."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
MESHES = {"Detail.Fork": [("main", None)], **{c: [("wheel", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}}
PLAIN = 9000

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def radial(a):
    """The way out from the axle at an angle, and the way around it there."""
    return Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))


def rim(q, ch, x0, x1, r0, r1, c=0.18, sides=44):
    k = c / abs(x1 - x0)
    prof = [(0, r1 - c), (k, r1), (1 - k, r1), (1, r1 - c), (1, r0 + c), (1 - k, r0), (k, r0), (0, r0 + c)]
    spun(q, ch, X * x0, X * x1, prof + prof[:1], sides)


def wheel(q):
    # the tire: black, thick, rounded shoulders
    tire = [(-3.2, 7.6), (-3.2, 9.3), (-2.4, 10.3), (2.4, 10.3), (3.2, 9.3), (3.2, 7.6)]
    spun(q, "Hardware", X * -3.2, X * 3.2, [((x + 3.2) / 6.4, r) for x, r in tire + tire[:1]], 48)
    # cleats: thick iron slabs across the tread, each with a second stepped layer and two huge rivets
    for i in range(16):
        e, t = radial(TAU * i / 16)
        fr = face(e * 10.1, X, t, e)
        q.slab("Secondary", fr, box(-3.5, -1.35, 3.5, 1.35, 0.5), 0.65, 0.2)
        q.slab("Primary", fr @ Matrix.Translation((0, 0, 0.6)), box(-2.6, -0.9, 2.6, 0.9, 0.35), 0.5, 0.16)
        for u in (-1.55, 1.55):
            hugerivet(q, e * 11.2 + X * u, e, 0.36, "Detail")
    for s in (-1, 1):
        # the rim: two thick keyed bands around a deep dish
        keyring(q, X * s * 2.85, X * s, 7.9, 1.1, 1.3, 8, "Primary", TAU / 16, 44)
        rim(q, "Secondary", s * 3.05, s * 3.65, 5.7, 6.7)
        rim(q, "Accent", s * 3.15, s * 3.5, 6.75, 7.05, 0.08)
        for i in range(16):
            e, t = radial(TAU * (i + 0.5) / 16)
            hugerivet(q, e * 6.2 + X * s * 3.65, X * s, 0.3, "Detail")
        spun(q, "Hardware", X * s * 0.6, X * s * 2.2, [(0, 6.6), (1, 6.6)], 40)
        # six slab spokes in two layers
        for i in range(6):
            e, t = radial(TAU * i / 6 + 0.25)
            fr = face(X * s * 2.1, e, t, X * s)
            flip = 1 if (fr.to_3x3() @ Y).dot(t) > 0 else -1
            o = [(u, v * flip) for u, v in [(1.9, -1.35), (6.0, -0.95), (6.0, 0.95), (1.9, 1.35)]]
            o = o if flip > 0 else o[::-1]
            stack(q, fr, o, ("Primary", "Secondary"), 0.6, 0.28, 0)
            for u in (3.7, 5.2):
                hugerivet(q, fr @ Vector((u, 0, 1.3)), X * s, 0.4)
        # the hub: a keyed cap with a bolt ring
        spun(q, "Primary", X * s * 2.0, X * s * 3.6, [(0, 2.7), (0.8, 2.6), (1, 2.3)], 28)
        keyring(q, X * s * 3.55, X * s, 2.0, 0.55, 0.8, 6, "Secondary", 0.2, 28)
        spun(q, "Primary", X * s * 3.4, X * s * 4.05, [(0, 1.15), (0.7, 1.1), (1, 0.85)], 20)
        hugerivet(q, X * s * 4.05, X * s, 0.6, "Detail")
        for i in range(8):
            e, t = radial(TAU * i / 8)
            hugerivet(q, e * 2.4 + X * s * 3.6, X * s, 0.24, "Detail")


def holder(p):
    # mount plate: two stepped layers, huge rivets
    p.slab("Primary", frame(Vector((0, 0, 11.45)), X, Y), box(-4.9, -5.2, 4.9, 5.2, 1.2), 0.55, 0.16)
    p.slab("Secondary", frame(Vector((0, 0, 10.9)), X, Y), box(-4.5, -4.6, 4.5, 4.6, 1.1), 0.6, 0.16)
    for x in (-3.9, 3.9):
        for y in (-3.6, 0, 3.6):
            hugerivet(p, (x, y, 11.6), Z, 0.4)
    for s in (-1, 1):
        # the fork arm: layered slabs from the plate to the axle
        side = face(Vector((s * 3.65, 0, 0)), Y, Z, X * s)
        flip = 1 if (side.to_3x3() @ X).y > 0 else -1
        o = [(-1.7, -1.9), (1.7, -1.9), (2.3, 0.6), (1.9, 7.4), (3.6, 11.4), (-3.6, 11.4), (-1.9, 7.4), (-2.3, 0.6)]
        o = [(u * flip, v) for u, v in o]
        stack(p, side, o if flip > 0 else o[::-1], ("Primary", "Secondary"), 0.45, 0.3, 0)
        for v in (4.2, 6.4, 8.6, 10.3):
            hugerivet(p, (s * 4.65, 0, v), X * s, 0.34)
        for v in (3.0, 7.4):
            p.slab("Accent", side @ Matrix.Translation((0, 0, 0.95)), box(-1.5, v - 0.22, 1.5, v + 0.22), 0.16, 0.04)
        # axle cap
        keyring(p, (s * 4.3, 0, 0), X * s, 1.45, 0.55, 0.6, 6, "Primary", 0.3, 24)
        hugerivet(p, (s * 4.5, 0, 0), X * s, 0.5)
        # shock absorbers before and behind the arm, down to a lug
        for k in (-1, 1):
            absorber(p, (s * 4.2, k * 4.4, 10.5), (s * 4.2, k * 2.5, 1.9), 0.55)
    # the fender over the top quarter: two stepped layers with keyed blocks
    place = frame(Vector((0, 0, 0)), Y, Z)
    a0, a1 = math.radians(45), math.radians(135)
    arc(p, "Secondary", place, 11.4, 11.75, a0, a1, -3.8, 3.8, 0.14, 14)
    for d0, d1 in ((46, 64), (116, 134)):
        arc(p, "Primary", place, 11.65, 12.0, math.radians(d0), math.radians(d1), -3.0, 3.0, 0.12, 5)
        e, t = radial(math.radians((d0 + d1) / 2))
        for x in (-2.0, 2.0):
            hugerivet(p, e * 11.95 + X * x, e, 0.36)
    for deg in (48, 132):
        e, t = radial(math.radians(deg))
        arc(p, "Accent", place, 11.35, 11.85, math.radians(deg - 1.5), math.radians(deg + 1.5), -3.95, 3.95, 0.08, 2)
    for k in (-1, 1):
        buttress(p, (0, k * 5.0, 11.2), (0, k * 7.4, 9.0), (0, -k * 0.2, -1), 0.9, 2.2)


def build():
    b = Remake("SiegeWheel", (10, 24, 24), PAINT, MESHES)
    look(b, **LOOK)
    b.round = (1, 2)
    p = b.main
    p.bevel = 0
    holder(p)
    q = b.node("wheel", soft=0)
    wheel(q)
    return b
