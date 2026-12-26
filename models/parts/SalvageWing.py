"""Salvage wing. An airliner's wing tip bolted to a crop duster's root wing with one big adapter flange, a jet engine's fan sunk into
the root as its lift fan, the duster's spray boom still under it. The mech is at -x."""

from kit.tier_salvage import *  # noqa: F403
from parts.JunkWing import Foil, beam, dome, game, hinge, in_node, panel, section

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
MESHES = meshes({"Detail.Fan": [("fan", None)]})
MESHES.pop("Glow")
PLAIN = 9000

# the crop duster: thick and square
ROOT = Foil([(-24.0, 11.4, -11.0, 0.0, 4.6), (-3.0, 11.0, -11.0, 0.2, 4.2)])
# the airliner: swept and thin
TIP = Foil([(-3.0, 9.0, -10.4, 0.2, 3.6), (13.0, 1.4, -11.6, 0.5, 2.6), (26.0, -5.4, -12.8, 0.8, 1.6), (28.2, -7.4, -13.2, 0.9, 1.2)])
FX, FY, R = -13.6, 0.2, 6.3


def zring(q, ch, z0, z1, r0, r1, c=0.2, sides=44, at=(FX, FY)):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [
            [(at[0] + math.cos(TAU * i / sides) * r, at[1] + math.sin(TAU * i / sides) * r, z) for i in range(sides)]
            for z, r in prof + prof[:1]
        ],
        False,
    )


def hexnut(q, at, way, r, ch="Detail"):
    at, way = Vector(at), Vector(way).normalized()
    spun(q, "Hardware", at - way * 0.05, at + way * r * 0.35, [(0, r * 1.35), (1, r * 1.3)], 10)
    spun(q, ch, at + way * r * 0.3, at + way * r * 1.1, [(0, r), (0.8, r), (1, r * 0.72)], 6)


def build():
    b = Remake("SalvageWing", (60, 30, 10), PAINT, MESHES)
    look(b, **dict(MAT, Primary=(0.1, 0.62), Secondary=(0.05, 0.66), Accent=(0.12, 0.6), Ivory=(0.75, 0.52), Detail=(0.9, 0.38)))
    p = b.main
    marks = b.node("keep", soft=0)
    p.bevel = 0.05

    # the tier's signature, so every other one is bigger and the plain model has it too
    fixed = b.node("keeprivets", soft=0)

    def rivets(w, x0, u0, x1, u1, n, side=1, q=fixed, off=0.0, r=0.19):
        n = n // 2 + 1
        for i in range(n):
            t = i / max(1, n - 1)
            f = w.frame(x0 + (x1 - x0) * t, u0 + (u1 - u0) * t, side, off)
            dome(q, f @ Vector((0, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), r + 0.16)

    # ---- the mount: a bare adapter plate on the cube, a sea green fork off a loader that holds the root spar on a fat pin
    face_ = frame((-30, 0, 0), (0, 1, 0), (0, 0, 1))
    adapter(p, face_, 17.0, 9.8, 1.0, 1.6, 0.46, (5, 3))
    p.slab("Hardware", face_ @ Matrix.Translation((0, 0, 0.9)), box(-6.6, -4.0, 6.6, 4.0, 1.4), 0.6, 0.12)
    for z, s in ((3.1, 1), (-4.3, -1)):
        f = frame((0, 0, z), (1, 0, 0), (0, 1, 0))
        p.slab("Accent", f, [(-29.0, -6.8), (-25.6, -6.0), (-21.0, -2.6), (-20.2, 0), (-21.0, 2.6), (-25.6, 6.0), (-29.0, 6.8)], 1.2, 0.3)
        top = z + 1.2 if s > 0 else z
        for x, y in ((-27.8, -5.4), (-27.8, 5.4), (-27.8, 0), (-25.6, -3.9), (-25.6, 3.9)):
            hexnut(p, (x, y, top), (0, 0, s), 0.55)
        spun(p, "Ivory", (-22.6, 0, top), (-22.6, 0, top + s * 0.3), [(0, 1.6), (0.7, 1.6), (1, 1.3)], 24)
        hexnut(p, (-22.6, 0, top + s * 0.15), (0, 0, s), 0.5)
    spun(p, "Hardware", (-22.6, 0, -3.2), (-22.6, 0, 3.2), [(0, 1.5), (0.05, 1.8), (0.95, 1.8), (1, 1.5)], 24)
    for y in (-5.0, 5.0):
        p.piston(Vector((-28.6, y, -4.2)), ROOT.pt(-19.5, ROOT.u(-19.5, y * 1.3), -1, -0.2), 0.7, 0.4)
    braid(p, [Vector((-28.6, 7.4, 1.4)), Vector((-27.0, 10.2, 1.8)), Vector((-23.4, 9.4, 0.6))], 0.42, "Accent", "Hardware")
    braid(p, [Vector((-28.6, -7.4, 1.4)), Vector((-27.0, -9.6, 1.2)), Vector((-23.4, -8.6, 0.4))], 0.42, "Accent", "Hardware")

    # ======== the crop duster's root, in machine orange
    w = ROOT
    section(p, "Primary", w, -24.0, -3.4, 0.0, 0.17, 10, 10)
    section(p, "Primary", w, -24.0, -3.4, 0.83, 0.985, 10, 6)
    section(p, "Ivory", w, -23.0, -3.6, 0.0, 0.035, 10, 4, -0.1)  # a steel strip against the stones
    for side in (1, -1):
        panel(p, "Primary", w, -24.0, -3.4, 0.17, 0.83, side, 0.4, 0.0, 30, 22, hole=(FX, FY, R + 0.6))
    # spars and ribs that show down the fan duct and at the ends
    for u in (0.14, 0.86):
        beam(p, "Hardware", w.mid(-23.8, u), w.mid(-3.6, u), 0.8, 2.4)
    for x in (-23.4, -21.0, -5.8, -4.0):
        section(p, "Hardware", w, x - 0.35, x + 0.35, 0.16, 0.84, 1, 16, 0.42)
    # the duster's sea of rivets, and a white band from its old livery
    for x in (-23.2, -21.3, -5.6, -4.2):
        rivets(w, x, 0.06, x, 0.93, 11)
    for u in (0.13, 0.88):
        rivets(w, -20.0, u, -7.2, u, 10)
    panel(p, "Secondary", w, -23.9, -3.5, 0.055, 0.115, 1, 0.14, 0.09, 14, 3)
    number(marks, w.frame(-20.4, 0.14, 1, 0.14), "43", 2.4, "Secondary", 8, 0.05)
    # fuel caps
    for x, u in ((-6.2, 0.26), (-6.2, 0.74)):
        f = w.frame(x, u, 1, 0.0)
        spun(p, "Ivory", f @ Vector((0, 0, -0.1)), f @ Vector((0, 0, 0.35)), [(0, 1.0), (0.7, 1.0), (1, 0.8)], 20)
        spun(p, "Hardware", f @ Vector((0, 0, 0.3)), f @ Vector((0, 0, 0.6)), [(0, 0.55), (1, 0.45)], 8)

    # ---- the jet engine's nacelle round the fan: sea green, with its polished intake lip
    zring(p, "Accent", -3.6, 2.9, R + 0.15, R + 1.55, 0.3)
    zring(p, "Ivory", 2.7, 3.7, R + 0.05, R + 1.25, 0.42)
    zring(p, "Hardware", -4.4, -3.5, R, R + 1.1, 0.2)
    zring(p, "Secondary", 2.0, 2.45, R + 1.45, R + 1.72, 0.08)
    for i in range(20):
        a = TAU * i / 20 + 0.1
        hexnut(p, (FX + math.cos(a) * (R + 1.05), FY + math.sin(a) * (R + 1.05), 3.05), (math.cos(a) * 0.5, math.sin(a) * 0.5, 1), 0.2)
    for i in range(5):  # stator vanes under the fan, and the gearbox that drives it
        a = TAU * i / 5 + 0.3
        e = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((FX, FY, -2.6))
        p.bent("Hardware", [c + e * 1.0, c + e * (R + 0.3)], [1.2, 0.9], 0.3, (-e.y, e.x, 0.6))
    spun(p, "Ivory", (FX, FY, -4.3), (FX, FY, -0.8), [(0, 1.2), (0.2, 1.9), (0.8, 1.9), (1, 1.3)], 24)

    # ---- the lift fan: a jet's fan, with the spiral on its spinner
    fan = b.node("fan", (FX, FY, 0.7), soft=0)
    spun(fan, "Hardware", (0, 0, -1.5), (0, 0, 0.9), [(0, 1.8), (0.2, 2.2), (1, 2.1)], 32)
    spun(fan, "Secondary", (0, 0, 0.9), (0, 0, 3.6), [(0, 2.1), (0.3, 1.75), (0.6, 1.15), (0.85, 0.55), (1, 0.06)], 32)
    spiral = [
        Vector((math.cos(t * 7.5) * (0.12 + 1.95 * (1 - t)), math.sin(t * 7.5) * (0.12 + 1.95 * (1 - t)), 1.05 + 2.55 * t**0.75))
        for t in (i / 30 for i in range(30))
    ]
    pipe(fan, "Hardware", spiral, 0.17, 6, 2)
    for i in range(18):
        a = TAU * i / 18
        e = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-e.y, e.x, 0))
        pts = [e * 1.9 + Vector((0, 0, 0.1)), e * 3.8 + t * 0.2 + Vector((0, 0, 0.1)), e * (R - 0.1) + t * 0.85 + Vector((0, 0, 0.1))]
        fan.bent("Ivory", pts, [1.0, 1.5, 1.8], 0.16, [t + Vector((0, 0, k)) for k in (1.1, 0.75, 0.45)], 0.05)

    # ======== the joint: one big adapter flange between the two wings
    section(p, "Ivory", w, -3.7, -2.9, 0.0, 0.999, 1, 24, -0.55)
    section(p, "Hardware", w, -2.95, -2.65, 0.0, 0.999, 1, 24, -0.35)
    section(p, "Ivory", TIP, -2.7, -1.6, 0.0, 0.999, 1, 24, -0.6)
    for side in (1, -1):
        for i in range(9):
            u = 0.06 + i * 0.105
            hexnut(p, w.pt(-3.3, u, side, 0.5), (0, 0, side), 0.34)
            hexnut(p, TIP.pt(-2.15, u, side, 0.55), (0, 0, side), 0.34)
    for u in (0.2, 0.55):  # doubled brackets across the joint
        twin_bracket(p, w.pt(-6.4, u, 1, 0.55), TIP.pt(1.4, u, 1, 0.55), 1.0, (0, 1, 0), 0.3)

    # ======== the airliner's tip, in truck white
    w = TIP
    section(p, "Secondary", w, -1.7, 4.8, 0.0, 0.985, 5, 20)
    section(p, "Secondary", w, 4.8, 23.6, 0.0, 0.715, 16, 18)
    section(p, "Secondary", w, 23.6, 28.2, 0.0, 0.985, 6, 18)
    section(p, "Ivory", w, -1.6, 28.25, 0.0, 0.07, 22, 6, -0.1)  # the bare leading edge of an airliner
    section(p, "Hardware", w, 4.8, 23.6, 0.69, 0.73, 14, 3, -0.02)
    # its livery: a sea green and an orange cheatline
    panel(p, "Accent", w, -1.5, 28.0, 0.42, 0.52, 1, 0.12, 0.07, 26, 3)
    panel(p, "Primary", w, -1.5, 28.0, 0.545, 0.575, 1, 0.12, 0.07, 26, 2)
    number(marks, w.frame(10.2, 0.26, 1, 0.06), "27", 3.2, "Hardware", 3, 0.06)
    for x in (1.6, 6.0, 15.0, 19.5, 23.8):
        section(p, "Hardware", w, x, x + 0.14, 0.09, 0.69, 1, 10, -0.035)
    for u in (0.11, 0.65):
        rivets(w, 0.0, u, 26.0, u, 22, r=0.15)
    # a repair plate off the orange machine, bolted over a hole
    panel(p, "Primary", w, 16.0, 19.0, 0.12, 0.38, 1, 0.2, 0.14, 4, 4)
    for x in (16.5, 18.5):
        for u in (0.15, 0.25, 0.35):
            hexnut(p, w.pt(x, u, 1, 0.14), (0, 0, 1), 0.22)

    # the winglet, painted by its own airline
    def winglet(ch, z0, z1, grow=0.0):
        rings = []
        for i in range(5):
            t = (z0 + (z1 - z0) * i / 4 - 0.9) / 4.0
            x = 27.6 + 2.0 * t - 0.1
            z = z0 + (z1 - z0) * i / 4
            front, back = -4.4 - 7.0 * t, -13.4 - 1.4 * t
            th = 0.42 - 0.22 * t + grow
            rings.append(
                [
                    (x - 0.1, front, z),
                    (x + th, front - 1.0, z),
                    (x + th * 0.8, (front + back) / 2, z),
                    (x + 0.06, back, z),
                    (x - th * 0.8, (front + back) / 2, z),
                    (x - th, front - 1.0, z),
                ]
            )
        p.loft(ch, FLAT, rings)

    winglet("Accent", 0.6, 4.9)
    winglet("Secondary", 2.6, 3.5, 0.07)
    winglet("Primary", 3.9, 4.95, 0.05)
    p.slab("Ivory", frame((0, 0, 0.0), X, Y), [(26.6, -13.0), (29.2, -13.6), (29.2, -7.6), (26.6, -7.0)], 1.9, 0.3)
    for y in (-12.0, -10.2, -8.4):
        hexnut(p, (27.6, y, 1.9), (0, 0, 1), 0.3)

    # ---- ratchet straps round each wing, pulled tight by their buckles
    for wing, x, u1 in ((ROOT, -22.2, 0.93), (TIP, 8.2, 0.69), (TIP, 21.6, 0.69)):
        ring_ = [wing.pt(x, u, 1, 0.22) for u in (0.0, 0.06, 0.18, 0.4, 0.62, u1)]
        ring_ += [wing.pt(x, u, -1, 0.22) for u in (u1, 0.5, 0.2, 0.05)]
        strap(p, ring_, (1, 0, 0), 0.9)
        ratchet(p, wing.pt(x, 0.34, 1, 0.45), Y, Z, 0.9)

    # ---- the duster's brace strut and its spray boom with nozzles
    w = ROOT
    pipe(p, "Secondary", [Vector((-28.6, 2.0, -4.2)), w.pt(-6.0, 0.45, -1, 0.5)], 0.6, 10, 1)
    spun(p, "Hardware", w.pt(-6.0, 0.45, -1, 1.3), w.pt(-6.0, 0.45, -1, -0.1), [(0, 0.8), (1, 1.1)], 12)
    boom = [Vector((x, -13.6, -2.8)) for x in (-23.0, -14.0, -5.0, 3.0)]
    pipe(p, "Ivory", boom, 0.4, 10, 1)
    for x in (-21.5, -18.6, -15.7, -12.8, -9.9, -7.0, -4.1, -1.2, 1.7):
        spun(p, "Primary", (x, -13.6, -2.8), (x, -14.4, -3.5), [(0, 0.3), (0.6, 0.3), (0.7, 0.55), (1, 0.45)], 10)
        spun(p, "Hardware", (x - 0.35, -13.6, -2.8), (x + 0.35, -13.6, -2.8), [(0, 0.55), (1, 0.55)], 10)
    for x in (-20.0, -11.0, -4.6):
        p.bent("Hardware", [w.pt(x, 0.9, -1, -0.1), Vector((x, -13.6, -2.8))], [0.7, 0.5], 0.28, (1, 0, 0))
    braid(p, [Vector((-23.0, -13.6, -2.8)), Vector((-26.0, -11.4, -3.6)), Vector((-28.8, -8.0, -3.0))], 0.42, "Accent", "Hardware")

    # ---- the aileron: sea green, off a third machine, on three hinges
    w = TIP
    x0, x1, uh = 5.0, 23.4, 0.735
    at, turn = hinge(w, x0, x1, uh)
    f = b.node("flap", at, turn)
    with f.placed(in_node(Vector(at), turn)):
        section(f, "Accent", w, x0, x1, uh, 1.06, 14, 10)
        section(f, "Primary", w, x1 - 2.4, x1 + 0.02, uh + 0.04, 1.065, 2, 8, -0.07)
        for x in (7.0, 11.0, 15.0, 19.0):
            section(f, "Ivory", w, x, x + 0.3, uh + 0.03, 1.0, 1, 8, -0.07)
        rivets(w, 5.6, 0.79, 20.4, 0.79, 14, q=f, off=0.02, r=0.16)
    for x in (6.6, 14.2, 21.8):
        h = w.mid(x, uh - 0.01)
        spun(p, "Hardware", h - Vector((0.7, -0.35, 0)), h + Vector((0.7, -0.35, 0)), [(0, 0.55), (0.1, 0.75), (0.9, 0.75), (1, 0.55)], 12)
        p.slab("Ivory", w.frame(x, 0.64, 1, 0.0), box(-0.6, -0.9, 0.6, 0.9, 0.2), 0.45, 0.1)
    for x in (9.5, 18.0):  # the flap tracks of the airliner, underneath
        pipe(
            p,
            "Secondary",
            [w.pt(x, 0.4, -1, 0.0), w.pt(x, 0.68, -1, 0.9), w.pt(x, 0.92, -1, 0.7)],
            lambda t: 0.2 + 0.85 * math.sin(math.pi * min(0.95, t * 0.9 + 0.05)) ** 0.7,
            10,
            6,
        )
    return game(b, light={"Secondary": 0.5, "Ivory": 0.5, "*": 0.8}, spin=(FX, FY))
