"""Street wing. A race car's rear wing made big enough to fly: a load carrying main wing, two slotted elements stacked over its tail on
chrome swan necks, drilled end plates, and a hot-rod jet in the root whose chrome nozzle swivels down to hover. The mech is at -x."""

from kit.tier_street import *  # noqa: F403
from parts.JunkWing import Foil, beam, game, hinge, in_node, section

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
MESHES = meshes({})
MESHES.pop("Glow")
PLAIN = 11000

MAIN = Foil([(-23.0, 14.2, -4.8, 0.0, 4.2), (0.0, 8.0, -6.0, 0.2, 3.2), (27.4, -0.8, -8.0, 0.4, 1.8)])
MID = Foil([(-11.6, -7.4, -9.8, 1.9, 1.1), (27.6, -9.6, -11.6, 2.0, 0.9)])
TOP = Foil([(-11.6, -12.4, -14.8, 4.1, 0.85), (27.6, -13.4, -14.95, 4.2, 0.65)])
# the jet: where its axis runs, how fat it is, and where the nozzle swivels
PX, PZ, PR, SWIVEL = -17.0, -0.4, 3.5, -7.6


def build():
    b = Remake("StreetWing", (60, 30, 10), dict(STREET, Primary="#173c9a"), MESHES)
    look(
        b,
        Primary=(0.25, 0.55),
        Secondary=(0.0, 0.7),
        Accent=(0.9, 0.46),
        Hardware=(0.65, 0.42),
        Detail=(0.85, 0.45),
        Copper=(0.9, 0.42),
        Red=(0.5, 0.3),
        Foam=(0.7, 0.25),
        Ivory=(0.1, 0.35),
    )
    p = b.main
    whole = b.node("keep", soft=0)
    p.bevel = 0.05
    up = Vector((0, 0, 1))

    def bolts(q, w, x0, u0, x1, u1, n, r=0.18, side=1):
        for i in range(n):
            t = i / max(1, n - 1)
            x, u = x0 + (x1 - x0) * t, u0 + (u1 - u0) * t
            flush(q, w.pt(x, u, side, 0.0), (0, 0, side), r)

    # ---- the mount: a dark plate with a cobalt face, a chrome clevis on the spar pin
    face_ = frame((-30, 1.0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Hardware", face_, box(-9.0, -5.0, 9.0, 5.0, 2.2), 0.8, 0.2)
    p.slab("Primary", face_ @ Matrix.Translation((0, 0, 0.7)), box(-8.2, -4.4, 8.2, 4.4, 1.9), 0.6, 0.18)
    for y in (-6.8, -3.2, 3.2, 6.8):
        for z in (-3.2, 3.2):
            flush(p, face_ @ Vector((y, z, 1.3)), (1, 0, 0), 0.45)
    for z, s in ((2.5, 1), (-3.5, -1)):
        f = frame((0, 0, z), (1, 0, 0), (0, 1, 0))
        drilled(
            p,
            f,
            [(-29.0, -5.4), (-24.4, -4.0), (-21.6, -0.6), (-21.6, 2.6), (-24.4, 6.6), (-29.0, 8.0)],
            [(-27.0, -2.0), (-27.0, 4.6)],
            1.0,
            "Primary",
            1.0,
        )
        top = z + 1.0 if s > 0 else z
        spun(p, "Accent", (-23.6, 1.0, top), (-23.6, 1.0, top + s * 0.55), [(0, 1.5), (0.7, 1.5), (1, 1.15)], 28)
        spun(p, "Red", (-23.6, 1.0, top + s * 0.5), (-23.6, 1.0, top + s * 0.85), [(0, 0.75), (1, 0.55)], 6)
    spun(p, "Accent", (-23.6, 1.0, -2.6), (-23.6, 1.0, 2.6), [(0, 1.2), (0.05, 1.45), (0.95, 1.45), (1, 1.2)], 24)
    for y, u in ((7.6, 0.14), (-4.6, 0.7)):
        coilover(p, (-28.6, y, -3.9), MAIN.pt(-8.0, u, -1, 0.5), 0.8)

    # ======== the main wing: cobalt over a dark spar box
    w = MAIN
    section(p, "Primary", w, -23.0, 27.4, 0.0, 0.985, 30, 20)
    section(p, "Accent", w, -12.5, 27.45, 0.0, 0.085, 24, 7, -0.1)  # polished leading edge
    for side in (1, -1):
        section_ = w.pt
        pipe(p, "Detail", [section_(x, 0.99, side, 0.0) for x in (-12.0, 0.0, 27.4)], 0.16, 6, 1)
    # the twin racing stripe
    for u0, u1 in ((0.3, 0.42), (0.49, 0.61)):
        section(whole, "Secondary", w, -12.6, 27.45, u0, u1, 24, 5, -0.085)
    section(p, "Accent", w, -12.6, 27.4, 0.215, 0.245, 24, 3, -0.07)  # chrome pinstripe
    bolts(p, w, -11.5, 0.15, 25.8, 0.15, 24)
    bolts(p, w, -11.5, 0.69, 25.8, 0.69, 24)
    # panel joints
    for x in (-4.0, 6.0, 16.0):
        section(p, "Hardware", w, x, x + 0.16, 0.086, 0.985, 1, 14, -0.1)
    # vent louvres behind the stripes and drilled access covers
    for x0 in (-2.6, 7.6):
        for i in range(5):
            f = w.frame(x0 + i * 1.25, 0.8, 1, -0.02)
            p.slab("Hardware", f, box(-0.4, -1.15, 0.2, 1.15, 0.16), 0.12, 0.03)
            p.slab("Accent", f @ Matrix.Translation((0.32, 0, 0)), box(-0.18, -1.2, 0.14, 1.2, 0.1), 0.26, 0.07)
    for x in (17.8, 20.4, 23.0):
        f = w.frame(x, 0.79, 1, 0.0)
        spun(p, "Accent", f @ Vector((0, 0, -0.1)), f @ Vector((0, 0, 0.2)), [(0, 0.95), (1, 0.82), (1, 0.62), (0, 0.55)], 22)
        spun(p, "Hardware", f @ Vector((0, 0, -0.1)), f @ Vector((0, 0, 0.08)), [(0, 0.64), (1, 0.64)], 22)

    # ======== the two elements stacked over the tail
    def element(q, stripes_, wing, x0, x1):
        section(q, "Primary", wing, x0, x1, 0.0, 0.999, 20, 12)
        section(q, "Accent", wing, x0, x1 + 0.02, 0.0, 0.15, 16, 6, -0.09)
        if wing is TOP:  # only the upper element wears a stripe, so that the three stay apart to the eye
            section(stripes_, "Secondary", wing, x0 + 1.6, x1 - 1.0, 0.36, 0.62, 16, 4, -0.075)
        for i in range(16):
            flush(q, wing.pt(x0 + 1.0 + i * (x1 - x0 - 2) / 15, 0.87, 1, 0.0), (0, 0, 1), 0.16)

    element(p, whole, MID, -11.6, 27.6)
    x0, x1, uh = -11.6, 27.6, 0.3
    at, turn = hinge(TOP, x0, x1, uh)
    f = b.node("flap", at, turn)
    fk = b.node("keepflap", at, turn, soft=0)
    with f.placed(in_node(Vector(at), turn)):
        with fk.placed(in_node(Vector(at), turn)):
            element(f, fk, TOP, x0 + 0.3, x1 - 0.3)
            # the gurney lip along its back edge
            pipe(f, "Accent", [TOP.pt(x, 0.985, 1, 0.3) for x in (x0 + 0.4, 8.0, x1 - 0.4)], 0.2, 8, 1)

    # ---- chrome swan necks carry the elements from the main wing
    for x in (-7.0, 4.0, 15.0):
        a = MAIN.pt(x, 0.66, 1, -0.3)
        c = MID.pt(x, 0.45, -1, 0.0)
        neck = [a, a + Vector((0, -1.6, 2.6)), MID.pt(x, 0.25, 1, 1.1), MID.pt(x, 0.8, 1, 1.0), TOP.pt(x, 0.35, -1, 0.0)]
        p.bent("Accent", neck, [1.5, 1.2, 1.05, 0.95, 0.8], 0.5, (1, 0, 0), 0.14)
        beam(p, "Hardware", a + Vector((0, 0, -0.1)), c, 0.55, 0.45)
        spun(p, "Detail", a - Vector((0.9, 0, 0)), a + Vector((0.9, 0, 0)), [(0, 0.55), (0.15, 0.8), (0.85, 0.8), (1, 0.55)], 14)
        for s in (-1, 1):
            flush(p, a + Vector((s * 0.9, 0, 0)), (s, 0, 0), 0.3)

    # ---- the drilled end plates: at the tip the whole stack, and a smaller one inboard
    def plate(x, outline, holes, th, ch="Primary"):
        g = frame((x, 0, 0), (0, 1, 0), (0, 0, 1))
        drilled(p, g, outline, holes, 0.62, ch, th)
        for i, (u, v) in enumerate(outline):
            u2, v2 = outline[(i + 1) % len(outline)]
            pipe(p, "Accent", [(x + th / 2, u, v), (x + th / 2, u2, v2)], 0.27, 8, 1)

    big = [(1.4, -1.4), (-1.6, 2.2), (-7.0, 4.95), (-15.0, 4.95), (-15.0, -1.0), (-11.0, -4.4), (-1.0, -4.4)]
    plate(27.6, big, [(-3.4, -2.2), (-5.6, -2.2), (-8.2, -2.2), (-13.2, 0.4)], 0.7)
    # a flat lip along its top edge, as on a race car, striped and drilled
    drilled(
        p,
        frame((0, 0, 4.5), X, Y),
        [(27.7, -15.0), (29.9, -15.0), (29.9, -7.0), (27.7, -4.4)],
        [(28.9, -13.4), (28.9, -11.4), (28.9, -9.4), (28.9, -7.4)],
        0.48,
        "Primary",
        0.45,
    )
    # the twin stripe down the end plate, and its little red marker
    for y in (-10.6, -8.8):
        whole.slab(
            "Secondary",
            frame((28.32, 0, 0), (0, 1, 0), (0, 0, 1)),
            [(y - 2.2, -3.0), (y - 1.1, -3.0), (y + 3.3, 4.3), (y + 2.2, 4.3)],
            0.12,
            0.03,
        )
    spun(p, "Red", (28.3, 0.2, -0.6), (28.9, 0.2, -0.6), [(0, 0.8), (0.5, 0.7), (1, 0.3)], 20)
    inner = [(-4.0, 0.2), (-9.0, 4.7), (-15.0, 4.7), (-13.6, 0.6), (-9.0, -0.6)]
    plate(-12.3, inner, [(-10.6, 1.8)], 0.55)

    # ======== the hot-rod jet in the root
    c = Vector((PX, 0, PZ))
    yy = lambda y: c + Vector((0, y, 0))
    spun(p, "Primary", yy(9.6), yy(-6.0), [(0, PR - 0.5), (0.08, PR), (0.9, PR), (1, PR - 0.3)], 44)
    COWL = [(-5.4, PR), (8.6, PR)]
    for mid in (90, 270):
        twin(whole, COWL, mid, 0.05, PX, PZ, w=10)
    for y in (8.4, 1.6, -5.2):
        vband(p, yy(y), (0, -1, 0), PR, 1.0)
    # the intake: a polished velocity stack with a spinner
    spun(
        p,
        "Accent",
        yy(9.4),
        yy(14.2),
        [(0, PR - 0.6), (0.5, PR - 0.85), (0.8, PR - 0.55), (0.93, PR - 0.1), (1, PR - 0.35), (1, PR - 0.8), (0.6, PR - 1.3)],
        40,
    )
    spun(p, "Hardware", yy(9.6), yy(12.4), [(0, PR - 1.1), (1, PR - 1.25)], 32)
    for i in range(12):
        a = TAU * i / 12
        e = Vector((math.cos(a), 0, math.sin(a)))
        p.bent(
            "Detail",
            [yy(12.5) + e * 0.8, yy(12.6) + Vector((math.cos(a + 0.2), 0, math.sin(a + 0.2))) * 2.2],
            [0.45, 0.8],
            0.1,
            e.cross(Vector((0, 1, 0))) + Vector((0, 0.6, 0)),
        )
    spun(p, "Red", yy(12.0), yy(14.6), [(0, 0.95), (0.4, 0.85), (0.8, 0.45), (1, 0.05)], 24)
    louvres(p, frame((PX, 4.9, PZ + PR - 0.05), (0, -1, 0), (1, 0, 0)), 4.6, 2.8, 4)
    # its side pipes, with heat tint
    for x in (PX + 3.9,):
        for y in (5.6, 3.6, 0.0):
            pipe(p, "Accent", [(PX + 3.0, y, PZ + 0.6), (x + 0.5, y - 0.4, PZ + 0.9), (x + 0.4, y - 1.8, PZ - 0.6)], 0.42, 10, 5)
        spun(p, "Accent", (x + 0.4, 4.6, PZ - 0.7), (x + 0.4, -5.0, PZ - 0.7), [(0, 0.3), (0.05, 0.85), (1, 0.9)], 24)
        vband(p, (x + 0.4, -3.6, PZ - 0.7), (0, -1, 0), 0.9)
        pipetip(p, (x + 0.4, -5.0, PZ - 0.7), (0.05, -1, 0), 5.0, 0.85)
    for x in (-1.0, 1.0):
        anline(
            p,
            [(PX + x * 1.8, 7.0, PZ + 3.0), (PX + x * 3.4, 5.0, PZ + 3.6), (PX + x * 2.6, 0.0, PZ + 3.3), (PX + x * 1.6, -3.0, PZ + 3.2)],
            0.3,
        )

    # the chrome nozzle, which swivels from straight back to straight down
    n = b.node("nozzle", (PX, SWIVEL, PZ))
    spun(n, "Hardware", (0, 1.8, 0), (0, -0.6, 0), [(0, PR - 0.9), (1, PR - 0.9)], 32)
    spun(n, "Accent", (0, 0.2, 0), (0, -2.2, 0), [(0, PR - 0.6), (0.2, PR - 0.25), (0.8, PR - 0.35), (1, PR - 0.7)], 40)
    vband(n, (0, -1.0, 0), (0, -1, 0), PR - 0.3, 1.0)
    pipetip(n, (0, -2.0, 0), (0, -1, 0), 5.4, PR - 0.7)
    spun(n, "Detail", (0, -2.0, 0), (0, -6.0, 0), [(0, 1.3), (0.5, 0.9), (1, 0.1)], 24)
    for s in (-1, 1):  # the swivel trunnions
        spun(n, "Accent", (s * (PR - 0.8), -0.2, 0), (s * (PR + 0.35), -0.2, 0), [(0, 1.3), (0.7, 1.2), (1, 0.8)], 24)
        flush(n, (s * (PR + 0.35), -0.2, 0), (s, 0, 0), 0.5)
    for s in (-1, 1):
        coilover(p, (PX + s * 3.6, -0.6, PZ - 1.6), (PX + s * 3.7, SWIVEL - 0.1, PZ - 0.5), 0.55)
    return game(
        b,
        light={"Primary": 0.5, "Accent": 0.45, "Secondary": 0.45, "Ivory": 0.45, "Detail": 0.7},
        keep=("nozzle",),
        poses={"nozzle": 0.22, "flap": 0.1, "keepflap": 0.1},
    )
