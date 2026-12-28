"""Riot wing. A police aircraft's wing: broad and square, black with white armor and a checker band, hinged shield plates along the
leading edge behind a tube ram bar, a lift fan under a hinged mesh guard, and a riot shield as the end plate. The mech is at -x."""

from kit.tier_riot import *  # noqa: F403
from parts.JunkWing import Foil, beam, dome, game, hinge as flap_hinge, in_node, panel, section

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
MESHES = meshes({"Detail.Fan": [("fan", None)]})
MESHES.pop("Glow")
PLAIN = 9000

WING = Foil([(-21.0, 8.8, -12.4, 0.0, 4.2), (6.0, 6.6, -10.8, 0.2, 3.4), (26.5, 3.8, -8.8, 0.4, 2.4)])
# The lift fan: its middle and how wide the hole is.
FX_, FY, FR_ = -5.0, -0.5, 5.2
# The segments of the word POLICE, as on a seven segment display, and the bar of the I.
LETTERS = dict(P="abefg", O="abcdef", L="def", I="i", C="adef", E="adefg")


def word(q, f, text, h, z=0.0, ch="Secondary"):
    """Big block letters, centred on the frame."""
    w, t = h * 0.6, h * 0.19
    adv = w + h * 0.2
    x0 = -(len(text) * adv - h * 0.2) / 2
    seg = dict(
        a=(0, h - t, w, h),
        g=(0, h / 2 - t / 2, w, h / 2 + t / 2),
        d=(0, 0, w, t),
        f=(0, h / 2, t, h),
        b=(w - t, h / 2, w, h),
        e=(0, 0, t, h / 2),
        c=(w - t, 0, w, h / 2),
        i=(w / 2 - t / 2, 0, w / 2 + t / 2, h),
    )
    with q.readable(f):
        for n, c in enumerate(text):
            for k, s in enumerate(LETTERS[c]):
                a, b, c_, d = seg[s]
                q.slab(ch, f @ Matrix.Translation((x0 + n * adv, -h / 2, z + k * 0.004)), box(a, b, c_, d), 0.12, 0.03)


def build():
    b = Remake("RiotWing", (60, 30, 10), COL, MESHES)
    look(b, **dict(LOOK, Primary=(0.15, 0.62), Secondary=(0.15, 0.55), Accent=(0.2, 0.55)))
    p, w = b.main, WING
    marks = b.node("bolts", soft=0, ornament=True)
    fixed = b.node("keeprivets", soft=0)  # the rows of rivets, which the plain model has too

    def bolt(x, u, side=1, off=0.0, r=0.27):
        f = w.frame(x, u, side, off)
        dome(fixed, f @ Vector((0, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), r + 0.1)

    def rows(x0, u0, x1, u1, n, side=1, off=0.0, r=0.27):
        for i in range(n):
            k = i / max(1, n - 1)
            bolt(x0 + (x1 - x0) * k, u0 + (u1 - u0) * k, side, off, r)

    # ---- the mount: a plate on the cube, and a fork of two lugs round a thick folding hinge
    face_ = frame((-30, -1.0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Secondary", face_, box(-9.0, -4.8, 9.0, 4.8, 1.6), 1.2, 0.3)
    p.slab("Hardware", face_ @ Matrix.Translation((0, 0, 1.1)), box(-8.0, -4.1, 8.0, 4.1, 1.2), 0.5, 0.12)
    for y in (-7.8, -4.0, 4.0, 7.8):
        for z in (-3.4, 3.4):
            p.bolt(face_, y, z, 1.6, 0.5, "Detail")
    for s in (-1, 1):
        edge(p, face((-29.25, -1.0 + s * 9.03, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)), 1.4, 1.2)
    for z in (2.4, -3.8):
        f = frame((0, 0, z), (1, 0, 0), (0, 1, 0))
        p.slab("Primary", f, [(-28.8, -9.0), (-22.5, -6.4), (-20.2, -2.0), (-20.2, 2.0), (-22.5, 6.4), (-28.8, 7.4)], 1.4, 0.3)
    for y in (-6.4, 3.8):
        for z, up in ((3.8, 1), (-3.8, -1)):
            f = frame((-26.0, y, z), (1, 0, 0), (0, 1, 0)) if up > 0 else frame((-26.0, y, z), (0, 1, 0), (1, 0, 0))
            p.bolt(f, 0, 0, 0, 0.62, "Detail")
    # the hinge: knuckles on one pin
    for i in range(7):
        y0 = -8.4 + i * 2.2
        ch = "Hardware" if i % 2 == 0 else "Detail"
        spun(p, ch, (-23.6, y0, 0), (-23.6, y0 + 2.05, 0), [(0, 1.8), (0.1, 2.3), (0.9, 2.3), (1, 1.8)], 20)
    spun(p, "Accent", (-23.6, -9.4, 0), (-23.6, 7.6, 0), [(0, 0.9), (0.04, 1.15), (0.96, 1.15), (1, 0.9)], 12)
    # spars from the hinge into the wing, and struts under it
    for y in (-7.0, 0.0, 5.0):
        beam(p, "Hardware", (-23.4, y, 0.0), w.mid(-19.6, w.u(-19.6, y)), 2.0, 2.4)
    for y, u in ((5.0, 0.22), (-7.6, 0.68)):
        p.piston(Vector((-28.6, y, -4.0)), w.pt(-12.0, u, -1, -0.1), 0.85, 0.4)
    braid(p, [Vector((-28.6, -2.6, -2.6)), Vector((-24, -3.4, -3.4)), Vector((-19.0, -3.0, -2.2))], 0.45, "Accent")

    # ---- the wing: a solid black box up to the flap, open where the fan sits
    panel(p, "Primary", w, -21.0, FX_ - 7.0, 0.04, 0.715, 1, 0.45, 0.0, 6, 14)
    panel(p, "Primary", w, FX_ - 7.0, FX_ + 7.0, 0.04, 0.715, 1, 0.45, 0.0, 28, 30, (FX_, FY, FR_))
    panel(p, "Primary", w, FX_ + 7.0, 26.5, 0.04, 0.715, 1, 0.45, 0.0, 10, 14)
    panel(p, "Primary", w, -21.0, FX_ - 7.0, 0.04, 0.715, -1, 0.45, 0.0, 6, 14)
    panel(p, "Primary", w, FX_ - 7.0, FX_ + 7.0, 0.04, 0.715, -1, 0.45, 0.0, 28, 30, (FX_, FY, FR_))
    panel(p, "Primary", w, FX_ + 7.0, 26.5, 0.04, 0.715, -1, 0.45, 0.0, 10, 14)
    section(p, "Secondary", w, -21.0, 26.5, 0.0, 0.07, 6, 4, -0.08)
    section(p, "Hardware", w, -21.0, FX_ - 7.0, 0.07, 0.7, 3, 10, 0.7)
    section(p, "Hardware", w, FX_ + 7.0, 26.4, 0.07, 0.7, 6, 10, 0.7)
    section(p, "Hardware", w, -21.2, -20.4, 0.0, 0.999, 1, 16, -0.2)
    section(p, "Hardware", w, 26.2, 27.0, 0.0, 0.999, 1, 16, -0.15)
    # ribs
    for x in (-13.6, 3.6, 12.6, 20.6):
        for side in (1, -1):
            panel(p, "Hardware", w, x - 0.35, x + 0.35, 0.05, 0.71, side, 0.3, 0.14, 2, 12)
            rows(x, 0.14, x, 0.64, 6, side, 0.16, 0.24)

    # ---- the armor on top: white plates at the root, the word, a checker band and the yellow and black tip edge
    for side in (1, -1):
        panel(p, "Secondary", w, -20.0, -14.6, 0.09, 0.69, side, 0.34, 0.18, 4, 10)
        for u in (0.13, 0.65):
            rows(-19.4, u, -15.2, u, 4, side, 0.2, 0.3)
        rows(-19.4, 0.3, -19.4, 0.5, 2, side, 0.2, 0.3)
        rows(-15.2, 0.3, -15.2, 0.5, 2, side, 0.2, 0.3)
        # the checker band
        for i in range(3):
            for j in range(5):
                u0 = 0.085 + j * 0.124
                x0 = 14.0 + i * 2.1
                panel(p, "Secondary" if (i + j) % 2 == 0 else "Hardware", w, x0, x0 + 2.1, u0, u0 + 0.124, side, 0.2, 0.12, 1, 2)
        # the tip bands
        for i in range(6):
            u0 = 0.075 + i * 0.104
            panel(p, "Accent" if i % 2 == 0 else "Hardware", w, 21.6, 25.6, u0, u0 + 0.104, side, 0.2, 0.12, 2, 2)
    word(p, w.frame(9.0, 0.36, 1, 0.04), "POLICE", 2.15)
    for x0 in (3.9, 4.5):
        panel(p, "Accent", w, x0 + 0.1, 13.2 if x0 < 4 else 12.4, 0.57 if x0 < 4 else 0.63, 0.6 if x0 < 4 else 0.66, 1, 0.18, 0.12, 6, 1)
    rows(-12.8, 0.66, 2.4, 0.66, 8, 1, 0.0, 0.24)
    rows(-12.8, 0.09, 2.4, 0.09, 8, 1, 0.0, 0.24)

    # ---- the lift fan's rim, and the hinged mesh guard over it
    at = Vector((FX_, FY, w.pt(FX_, w.u(FX_, FY), 1).z))
    hoop_ = lambda ch, z0, z1, r0, r1, sides=40: p.loft(
        ch,
        FLAT,
        [
            [(at.x + math.cos(TAU * i / sides) * r, at.y + math.sin(TAU * i / sides) * r, z) for i in range(sides)]
            for z, r in ((z0, r0), (z0, r1), (z1 - 0.2, r1), (z1, r1 - 0.2), (z1, r0), (z0, r0))
        ],
        False,
    )
    hoop_("Secondary", at.z - 0.5, at.z + 0.45, FR_ - 0.1, FR_ + 1.1)
    hoop_("Hardware", -2.3, at.z - 0.4, FR_ - 0.05, FR_ + 0.5)
    for i in range(16):
        a = TAU * i / 16
        marks.bolt(frame(at + Vector((math.cos(a) * (FR_ + 0.55), math.sin(a) * (FR_ + 0.55), 0.45)), X, Y), 0, 0, 0, 0.26, "Detail")
    lid = face(at + Vector((0, 0, 0.4)), X, Y, Z)
    cage(p, lid, 11.8, 11.2, 1.25, 1.45, 0.14, 0.4)
    for s in (-1, 1):
        hinge(p, lid, s * 3.4, 6.1, 2.6, 0.5, 1.25)
        edge(p, lid @ Matrix.Translation((0, s * 5.6, 1.55)), 10.2, 0.7)
    # stator struts under the fan and the hub bearing
    for i in range(3):
        a = TAU * i / 3 + 0.3
        beam(p, "Hardware", (FX_, FY, -1.9), (FX_ + math.cos(a) * (FR_ + 0.2), FY + math.sin(a) * (FR_ + 0.2), -1.9), 0.7, 0.6)
    spun(p, "Hardware", (FX_, FY, -2.4), (FX_, FY, -1.2), [(0, 1.0), (0.2, 1.4), (0.8, 1.4), (1, 1.0)], 16)
    f = b.node("fan", (FX_, FY, 0.0), soft=0)
    spun(f, "Hardware", (0, 0, -1.2), (0, 0, 0.3), [(0, 1.5), (0.8, 1.5), (1, 1.2)], 20)
    spun(f, "Accent", (0, 0, 0.3), (0, 0, 1.3), [(0, 1.2), (0.5, 0.95), (1, 0.2)], 16)
    for i in range(10):
        a = TAU * i / 10
        e = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-math.sin(a), math.cos(a), 0))
        f.bent(
            "Detail",
            [e * 1.3 + Vector((0, 0, -0.35)), e * 3.2 + Vector((0, 0, -0.35)), e * (FR_ - 0.4) + Vector((0, 0, -0.35))],
            [1.3, 2.2, 2.7],
            0.2,
            [t + Vector((0, 0, 0.45))] * 3,
        )

    # ---- the leading edge: hinged shield plates, and the ram bar in front of them
    spans = ((-19.6, -12.2), (-11.6, -4.2), (-3.6, 3.8), (4.4, 11.8), (12.4, 19.8))
    for x0, x1 in spans:
        mx = (x0 + x1) / 2
        y = w.y(mx, 0.0)
        along_ = Vector((x1 - x0, w.y(x1, 0) - w.y(x0, 0), 0.4 * (x1 - x0) / 47)).normalized()
        out = Vector((0, 0.45, 1)).normalized()
        up = Vector((0, -1, 0.45)).normalized()
        f = face((mx, y + 2.4, w.at(mx)[2] + 0.7), along_, up, out)
        shield(p, f, x1 - x0 - 0.5, 3.6, "Secondary", "Primary", 0.45)
        for s in (-1, 1):
            beam(p, "Hardware", (mx + s * 2.2, y - 0.4, w.at(mx)[2]), (mx + s * 2.2, y + 2.0, w.at(mx)[2] + 0.2), 0.9, 1.1)
            beam(p, "Hardware", (mx + s * 2.2, y + 1.6, w.at(mx)[2] - 0.6), (mx + s * 2.2, y + 4.4, w.at(mx)[2] - 1.5), 0.8, 0.8)
    bar = [(x, w.y(x, 0) + 4.7, w.at(x)[2] - 1.6) for x in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0)]
    rambar(p, bar, 0.6, (0, 2, 4), 1)
    for x, y, z in bar[1:-1]:
        clampblock(p, (x, y, z), (1, -0.04, 0), 0.62)
    rambar(p, [bar[-1], (23.5, w.y(23.5, 0) + 3.4, -1.0), (24.6, w.y(24.6, 0) + 0.2, 0.2)], 0.55, (), 1)

    # ---- the end plate: a riot shield standing at the tip, with a small mesh guard over the navigation lamp
    tip = face((27.2, -2.4, 0.0), (0, -1, 0), (0, 0, 1), (1, 0, 0))
    shield(p, tip, 13.6, 8.6, "Secondary", "Primary", 0.7, False, True)
    for y in (1.8, -6.4):
        hinge(p, face((27.9, y, 4.5), (0, -1, 0), (-1, 0, 0), (0, 0, 1)), 0, 0, 2.6, 0.45, 0.1)
        beam(p, "Hardware", (26.0, y, 1.6), (27.3, y, 1.6), 1.2, 1.2)
    lamp = face((27.9, 1.8, 2.0), (0, -1, 0), (0, 0, 1), (1, 0, 0))
    spun(p, "Accent", lamp @ Vector((0, 0, 0)), lamp @ Vector((0, 0, 0.9)), [(0, 0.9), (0.5, 0.85), (1, 0.3)], 14)
    cage(p, lamp, 2.6, 2.4, 1.1, 0.7, 0.1, 0.18)

    # ---- the flap, in two halves on brackets under the wing
    x0, x1, uh = -20.0, 25.4, 0.74
    at, turn = flap_hinge(w, x0, x1, uh)
    fl = b.node("flap", at, turn)
    fm = b.node("boltflap", at, turn, soft=0, ornament=True)
    with fl.placed(in_node(Vector(at), turn)), fm.placed(in_node(Vector(at), turn)):
        for i, (a, c) in enumerate(((-20.0, -7.6), (-7.0, 7.0), (7.6, 25.4))):
            section(fl, "Primary", w, a, c, 0.745, 1.0, 8, 8)
            for side in (1, -1):
                panel(fl, "Secondary", w, a + 0.6, c - 0.6, 0.76, 0.86, side, 0.2, 0.12, 6, 3)
                for j in range(int((c - a) / 2.2)):
                    panel(
                        fl,
                        "Accent" if j % 2 == 0 else "Hardware",
                        w,
                        a + 0.2 + j * 2.2,
                        min(c, a + 0.2 + (j + 1) * 2.2),
                        0.915,
                        0.985,
                        side,
                        0.16,
                        0.1,
                        1,
                        1,
                    )
                for j in range(4):
                    fm.bolt(w.frame(a + 1.2 + (c - a - 2.4) * j / 3, 0.81, side, 0.13), 0, 0, 0, 0.24, "Detail")
    for x in (-19.2, -7.3, 7.3, 24.6):
        a, c = w.mid(x, 0.66), w.mid(x, uh)
        for side in (-1, 1):
            beam(p, "Hardware", a + Vector((0, 0, side * w.half(x, 0.66))), c + Vector((0, 0, side * 0.5)), 0.8, 0.6)
        spun(p, "Detail", c - Vector((0.6, 0, 0)), c + Vector((0.6, 0, 0)), [(0, 0.7), (0.2, 0.9), (0.8, 0.9), (1, 0.7)], 12)
    return game(
        b,
        light={"Primary": 0.6, "Secondary": 0.4, "Accent": 0.65, "Detail": 0.6},
        poses={"flap": 0.1, "boltflap": 0.1, "keepflaprivets": 0.1},
        spin=(FX_, FY),
    )
