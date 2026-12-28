"""Military wing. A ground-attack wing in army steel: faceted skin panels, a lift engine at the root whose nozzle swivels down, flap
tracks and split ailerons. The mech is at -x."""

from kit.tier_military import *  # noqa: F403
from parts.JunkWing import Foil, along_skin, beam, game, hinge, in_node, panel, section, span

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
MESHES = meshes({})
MESHES.pop("Glow")
PLAIN = 9000

WING = Foil([(-22, 14.0, -13.4, 0.5, 5.8), (-2, 7.4, -13.2, 0.8, 4.3), (24, -2.6, -12.6, 1.4, 2.6), (27.6, -4.0, -12.4, 1.5, 2.2)])
# The lift engine: where its axis runs, how thick its body is, and where the nozzle swivels.
EX, EZ, ER, SWIVEL = -15.8, 0.0, 3.5, -9.4


def flush(q, f, x, y, z, r=0.17):
    """The tier's flush bolt with fewer sides: a wing has hundreds of them."""
    a = f @ V(x, y, z)
    n = f.to_3x3() @ V(0, 0, 1)
    spun(q, "Detail", a - n * 0.05, a + n * 0.09, [(0, r), (0.6, r), (1, r * 0.75)], 7)
    spun(q, "Hardware", a + n * 0.07, a + n * 0.12, [(0, r * 0.42), (1, r * 0.34)], 4)


def build():
    b = Remake("MilitaryWing", (60, 30, 10), COL, MESHES)
    look(b, **LOOK)
    p, w = b.main, WING
    marks = b.node("keep", soft=0)

    def flat(x, u, side=1, off=0.04, r=0.17):
        flush(p, w.frame(x, u, side, off), 0, 0, 0, r)

    def rows(x0, u0, x1, u1, n, side=1, q=p, off=0.04, r=0.17):
        for i in range(n):
            t = i / max(1, n - 1)
            flush(q, w.frame(x0 + (x1 - x0) * t, u0 + (u1 - u0) * t, side, off), 0, 0, 0, r)

    # ---- the mount: a thick forged plate on the cube, and a clevis of two lugs that grips the wing's two spars
    face_ = frame((-30, 1.0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Secondary", face_, box(-9.6, -5.0, 9.6, 5.0, 2.2), 1.3, 0.3)
    p.slab("Hardware", face_ @ Matrix.Translation((0, 0, 1.2)), box(-8.4, -4.2, 8.4, 4.2, 1.8), 0.5, 0.12)
    for y in (-8.6, 8.6):
        for z in (-3.0, 0.0, 3.0):
            p.bolt(face_, y, z, 1.3, 0.52, "Detail")
    for y in (-5.6, 5.6):
        for z in (-4.3, 4.3):
            p.bolt(face_, y, z, 1.3, 0.45, "Detail")
    for z, up in ((3.0, 1), (-4.4, -1)):
        f = frame((0, 0, z), (1, 0, 0), (0, 1, 0))
        p.slab(
            "Primary", f, [(-28.8, -7.4), (-25.0, -6.4), (-19.6, -2.0), (-18.6, 1.6), (-19.6, 5.2), (-25.0, 9.4), (-28.8, 10.4)], 1.4, 0.32
        )
        top = z + 1.4 if up > 0 else z
        g = frame((0, 0, top), (1, 0, 0) if up > 0 else (0, 1, 0), (0, 1, 0) if up > 0 else (1, 0, 0))
        at = lambda x, y: (x, y) if up > 0 else (y, x)
        for x, y in ((-27.8, -6.0), (-27.8, 9.0), (-25.8, -5.0), (-25.8, 8.0), (-27.8, -2.0), (-27.8, 5.0)):
            flush(p, g, *at(x, y), 0, 0.42)
        # the pin's cap and the flange of bolts round it
        spun(p, "Secondary", (-21.6, 1.6, top), (-21.6, 1.6, top + up * 0.36), [(0, 2.1), (0.7, 2.1), (1, 1.8)], 28)
        spun(p, "Detail", (-21.6, 1.6, top + up * 0.3), (-21.6, 1.6, top + up * 0.6), [(0, 1.15), (0.6, 1.15), (1, 0.8)], 8)
        for i in range(8):
            a = TAU * i / 8 + 0.4
            flush(p, g, *at(-21.6 + math.cos(a) * 1.65, 1.6 + math.sin(a) * 1.65), 0.32 if up > 0 else 0.32, 0.22)
    spun(p, "Hardware", (-21.6, 1.6, -3.2), (-21.6, 1.6, 3.2), [(0, 2.0), (0.05, 2.3), (0.95, 2.3), (1, 2.0)], 28)
    for y in (-3.4, 0.6, 3.2):
        spun(p, "Detail", (-22.6, y, -3.25), (-22.6, y, 3.25), [(0, 0.3), (0.05, 0.45), (0.95, 0.45), (1, 0.3)], 10)
    for y, out_ in ((-8.6, -1), (10.6, 1)):
        eye(p, (-28.9, y, 2.4), (0, out_, 0), 0.8, (0, 0, 1))
    # two struts in forged steel carry the load from the foot of the mount to the lower skin
    for y, u in ((8.4, 0.2), (-5.6, 0.66)):
        p.piston(Vector((-28.4, y, -4.0)), w.pt(-6.0, u, -1, -0.2), 0.75, 0.4)

    # the root rib and its fittings fill the throat of the clevis
    for y in (6.4, -2.6, -9.4):
        u = w.u(-21.6, y)
        beam(p, "Secondary", (-28.6, y, 0.2), w.mid(-21.4, u), 1.5, 2.6)
        spun(p, "Detail", (-25.6, y, -1.5), (-25.6, y, 1.9), [(0, 0.55), (0.1, 0.8), (0.9, 0.8), (1, 0.55)], 10)
    braid(p, [Vector((-28.6, 3.6, -2.4)), Vector((-24, 2.0, -3.0)), Vector((-21.6, 3.0, -2.2))], 0.4, "Accent")
    braid(p, [Vector((-28.6, -6.0, -2.4)), Vector((-24, -5.0, -2.8)), Vector((-20.8, -6.4, -1.6))], 0.32, "Accent")
    section(p, "Secondary", w, -22.5, -21.6, 0.0, 0.999, 1, 24, -0.12)

    # ---- the wing box: a dark core that shows in every gap between the panels
    section(p, "Hardware", w, -22.0, -19.2, 0.02, 0.985, 2, 20, 0.3)
    section(p, "Hardware", w, -19.2, -12.4, 0.02, 0.80, 3, 18, 0.3)
    section(p, "Hardware", w, -12.4, 6.4, 0.02, 0.715, 8, 16, 0.3)
    section(p, "Hardware", w, 6.4, 27.6, 0.02, 0.715, 9, 16, 0.3)

    # ---- the skin: faceted panels with exact gaps and flush bolts, top and bottom
    cuts = [-12.4, -6.2, 0.2, 6.4, 13.2, 20.4, 27.6]
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        a, c = x0 + 0.13, x1 - 0.13
        for side in (1, -1):
            # the honeycomb leading edge, in dark olive
            section_ = (0.004, 0.14)
            panel(p, "Secondary", w, a, c, *section_, side, 0.34, 0.06, 3, 6)
            panel(p, "Primary", w, a, c, 0.152, 0.43, side, 0.32, 0.0, 3, 5)
            panel(p, "Primary" if i % 2 == 0 or side < 0 else "Secondary", w, a, c, 0.442, 0.70, side, 0.32, 0.0, 3, 5)
            for u in (0.175, 0.405, 0.465, 0.678):
                rows(a + 0.4, u, c - 0.4, u, 6 if side > 0 else 3, side)
            rows(a + 0.4, 0.105, c - 0.4, 0.105, 4, side)
            for x in (a + 0.4, c - 0.4):
                rows(x, 0.23, x, 0.36, 3, side)
                rows(x, 0.52, x, 0.62, 3, side)
    for side in (1, -1):
        for x0, x1, u1 in ((-22.0, -19.3, 0.70), (-19.0, -12.55, 0.78)):
            panel(p, "Secondary", w, x0, x1, 0.004, 0.14, side, 0.34, 0.06, 3, 6)
            panel(p, "Primary", w, x0, x1, 0.152, u1, side, 0.32, 0.0, 3, 9)
    # the trailing shroud over the flap, a thin lip with its own row of bolts
    panel(p, "Secondary", w, -12.3, 6.2, 0.705, 0.738, 1, 0.22, 0.05, 12, 2)
    panel(p, "Secondary", w, 6.5, 27.4, 0.705, 0.732, 1, 0.22, 0.05, 12, 2)
    # access covers with quick latches, a ribbed cover, a fuel cap
    for x, u, wide, high in ((-9.3, 0.29, 3.6, 3.6), (3.3, 0.565, 3.2, 2.6), (16.8, 0.29, 3.4, 2.6)):
        f = w.frame(x, u, 1, 0.0)
        ribbed(p, f @ Matrix.Translation((0, 0, 0.02)), wide, high, "Secondary", 0.34, 3)
        for s in (-1, 1):
            latch(p, f @ Matrix.Translation((s * (wide / 2 + 0.55), 0, 0.0)), 0.55)
    for x, u in ((-3.0, 0.56), (10.0, 0.57)):
        f = w.frame(x, u, 1, 0.02)
        spun(p, "Detail", f @ Vector((0, 0, -0.1)), f @ Vector((0, 0, 0.26)), [(0, 1.2), (0.7, 1.2), (1, 0.95)], 24)
        spun(p, "Secondary", f @ Vector((0, 0, 0.24)), f @ Vector((0, 0, 0.42)), [(0, 0.8), (1, 0.6)], 20)
        boltring(p, f @ Vector((0, 0, 0.26)), f.col[0].to_3d(), f.col[1].to_3d(), 0.98, 8, 0.12)
    # a wing fence and stall strip
    p.bent("Secondary", [w.pt(6.4, u, 1, 0.45) for u in (0.0, 0.08, 0.2, 0.36, 0.5)], [0.5, 0.95, 1.1, 0.9, 0.3], 0.24, (0, 0, 1))
    pipe(p, "Secondary", along_skin(w, -11.0, 0.005, -3.0, 0.005, 1, 0.14), 0.3, 6, 1)
    # stencils
    for text, x, u, h in (("05", 9.9, 0.30, 3.4), ("M-5", -3.0, 0.30, 1.8)):
        stencil(marks, w.frame(x, u, 1, 0.06), text, h)
    chevrons(marks, w.frame(23.6, 0.30, 1, 0.06), 3, 2.0)
    for x0, x1 in ((-11.6, -7.2), (21.4, 26.4)):
        for u in (0.645,):
            panel(marks, "Accent", w, x0, x1, u, u + 0.014, 1, 0.08, 0.07, 4, 1)

    # ---- the lift engine: intake at the front, a ringed body, and two bearing rings where the nozzle swivels
    e = lambda a: Vector((math.cos(a), 0, math.sin(a)))
    c = Vector((EX, 0, EZ))
    yy = lambda y: c + Vector((0, y, 0))

    def round_(ch, prof, sides=40):
        p.loft(ch, FLAT, [[tuple(yy(y) + e(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]], False)

    round_("Primary", [(14.6, 2.7), (14.9, 3.05), (14.6, 3.45), (13.4, 3.75), (10.4, ER), (10.4, 2.7), (13.4, 2.65)])
    round_("Accent", [(12.6, ER - 0.1), (12.6, ER + 0.14), (13.2, ER + 0.1), (13.2, ER - 0.15)])
    for i in range(20):
        a = TAU * i / 20
        flush(p, FR(yy(11.6) + e(a) * (ER + 0.08), e(a), (0, 1, 0)), 0, 0, 0, 0.17)
    for a in (0.0, math.pi / 2, math.pi):  # struts to the spinner
        p.bent("Secondary", [yy(12.2) + e(a + 0.3) * 0.8, yy(12.2) + e(a + 0.3) * 2.75], [0.55, 0.45], 0.22, (0, 1, 0))
    round_("Detail", [(14.3, 2.55), (14.75, 2.78), (14.5, 3.0), (14.0, 2.75)])
    spun(p, "Hardware", yy(10.6), yy(8.4), [(0, 2.9), (1, 2.9)], 32)
    for i in range(14):  # compressor blades behind the lip
        a = TAU * i / 14
        p.bent(
            "Detail", [yy(11.5) + e(a) * 0.9, yy(11.5) + e(a + 0.16) * 2.75], [0.55, 0.95], 0.1, e(a + math.pi / 2) + Vector((0, 0.7, 0))
        )
    spun(p, "Accent", yy(10.8), yy(13.4), [(0, 1.05), (0.4, 0.95), (0.8, 0.5), (1, 0.1)], 20)
    for y0, y1, ch in ((10.2, 5.2, "Secondary"), (4.9, -1.9, "Primary"), (-2.2, -6.2, "Secondary")):
        spun(p, ch, yy(y0), yy(y1), [(0, ER - 0.25), (0.05, ER), (0.95, ER), (1, ER - 0.25)], 40)
        for y in (y0 - 0.45, y1 + 0.45):
            for i in range(14):
                a = TAU * i / 14 + 0.2
                flush(p, FR(yy(y) + e(a) * ER, e(a), (0, 1, 0)), 0, 0, 0, 0.17)
    spun(p, "Hardware", yy(10.4), yy(-6.4), [(0, ER - 0.6), (1, ER - 0.6)], 32)
    for y in (5.05, -2.05):
        round_("Detail", [(y - 0.16, ER - 0.4), (y - 0.16, ER + 0.18), (y + 0.16, ER + 0.18), (y + 0.16, ER - 0.4)])
    ribbed(p, FR(yy(1.4) + Vector((0, 0, ER - 0.25)), (0, 0, 1), (0, 1, 0)), 3.0, 5.0, "Secondary", 0.4, 3)
    ribbed(p, FR(yy(1.4) - Vector((0, 0, ER - 0.25)), (0, 0, -1), (0, 1, 0)), 3.0, 5.0, "Secondary", 0.4, 3)
    for y, r in ((-6.9, ER - 0.05), (-8.5, ER - 0.35)):  # the swivel bearings
        round_("Hardware", [(y - 0.55, 2.2), (y - 0.55, r - 0.15), (y - 0.3, r), (y + 0.45, r), (y + 0.65, r - 0.2), (y + 0.65, 2.2)])
        round_("Accent" if y > -7 else "Detail", [(y - 0.12, r - 0.1), (y - 0.12, r + 0.16), (y + 0.2, r + 0.16), (y + 0.2, r - 0.1)])
        for i in range(18):
            a = TAU * i / 18
            flush(p, FR(yy(y - 0.55) + e(a) * (r - 0.45), (0, -1, 0), e(a)), 0, 0, 0, 0.13)
    # actuators that drive the swivel
    for a in (0.55, math.pi - 0.55, -0.55, math.pi + 0.55):
        p.piston(yy(-2.6) + e(a) * (ER + 0.25), yy(-7.4) + e(a) * (ER + 0.2), 0.42, 0.4)

    # the nozzle: a short elbow duct and a crown of flaps, which swivels from straight back to straight down
    at = (EX, SWIVEL, EZ)
    n = b.node("nozzle", at)

    def noz(ch, prof, sides=36):
        n.loft(ch, FLAT, [[tuple(Vector((0, y, 0)) + e(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]], False)

    noz("Secondary", [(0.3, 2.5), (0.3, 3.0), (-0.6, 3.1), (-1.6, 2.85), (-1.6, 2.35)])
    noz("Accent", [(-1.5, 2.6), (-1.5, 3.05), (-2.0, 3.05), (-2.0, 2.6)])
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        for ch, aa, pts, wide, th in (
            ("Primary" if i % 2 else "Secondary", a, [(-1.9, 2.85), (-3.0, 2.9), (-4.9, 2.32)], (1.38, 1.38, 1.08), 0.34),
            ("Detail", a + TAU / 24, [(-2.0, 2.6), (-3.0, 2.64), (-4.8, 2.14)], (0.8, 0.8, 0.55), 0.14),
        ):
            n.bent(ch, [Vector((0, y, 0)) + e(aa) * r for y, r in pts], list(wide), th, e(aa + math.pi / 2), 0.07)
        n.piston(e(a) * 3.25 + Vector((0, -1.5, 0)), e(a) * 2.95 + Vector((0, -3.3, 0)), 0.18, 0.45)
    noz("Hardware", [(0.3, 2.3), (-4.6, 1.95), (-4.6, 1.75), (0.3, 2.05)])
    for y in (-1.6, -2.9):
        noz("Hardware", [(y - 0.2, 1.6), (y - 0.2, 2.3), (y, 2.3), (y, 1.6)], 32)
    spun(n, "Detail", (0, 0.2, 0), (0, -2.6, 0), [(0, 1.2), (0.5, 0.9), (1, 0.15)], 20)
    spun(n, "Hardware", (0, 0.35, 0), (0, 0.1, 0), [(0, 2.4), (1, 2.4)], 32)

    # ---- the flap, on three tracks under the wing
    x0, x1, uh = -12.0, 6.0, 0.745
    at, turn = hinge(w, x0, x1, uh)
    f = b.node("flap", at, turn)
    with f.placed(in_node(Vector(at), turn)):
        section(f, "Hardware", w, x0 + 0.2, x1 - 0.2, uh + 0.008, 0.95, 8, 8, 0.24)
        for a, c in ((x0, -3.1), (-2.85, x1)):
            panel(f, "Primary", w, a, c, uh + 0.008, 0.955, 1, 0.24, 0.0, 6, 6)
            panel(f, "Primary", w, a, c, uh + 0.008, 0.955, -1, 0.24, 0.0, 6, 6)
            panel(f, "Secondary", w, a, c, 0.962, 0.998, 1, 0.2, 0.05, 6, 2)
            for u in (uh + 0.035, 0.93):
                rows(a + 0.4, u, c - 0.4, u, 6, 1, f, 0.03, 0.15)
                rows(a + 0.4, u, c - 0.4, u, 3, -1, f, 0.03, 0.15)
        for x in (x0 + 0.15, x1 - 0.15):
            section(f, "Secondary", w, x - 0.22, x + 0.22, uh + 0.004, 0.999, 1, 8, -0.06)
    d = (w.mid(x1, uh) - w.mid(x0, uh)).normalized()
    for x in (-10.4, -3.0, 4.4):
        h = w.mid(x, uh)
        spun(p, "Detail", h - d * 1.0, h + d * 1.0, [(0, 0.45), (0.08, 0.62), (0.92, 0.62), (1, 0.45)], 14)
        # the track: a canoe fairing under the wing with the rail, carriage and ram showing
        front, mid_, tail = w.pt(x, 0.44, -1, 0.1), w.pt(x, 0.70, -1, 1.1), w.pt(x, 0.93, -1, 1.05)
        pipe(p, "Primary", [front, mid_, tail], lambda t: 0.18 + 1.0 * math.sin(math.pi * min(0.95, t * 0.9 + 0.05)) ** 0.7, 12, 8)
        p.bent("Hardware", [w.pt(x, u, -1, off) for u, off in ((0.55, 1.5), (0.72, 2.0), (0.86, 1.95))], [0.34, 0.34, 0.34], 0.5, (1, 0, 0))
        for u in (0.64, 0.80):
            beam(p, "Secondary", w.pt(x, u, -1, 0.0), w.pt(x, u + 0.03, -1, 1.6), 0.5, 0.34)
    for x in (-7.0, 1.0):
        p.piston(w.pt(x, 0.56, -1, 0.5), w.pt(x, 0.82, -1, 0.75), 0.5, 0.45)
        p.slab("Hardware", w.frame(x, 0.56, -1), box(-0.8, -0.7, 0.8, 0.7, 0.2), 0.6, 0.1)

    # ---- the split ailerons: an upper and a lower half that stand a little open, with their rams between them
    x0, x1, uh = 6.8, 27.2, 0.738
    for side, ch in ((1, "Primary"), (-1, "Secondary")):
        opened = lambda a, k: 0.85 * k  # outward, on both sides
        for a, c in ((x0, 16.8), (17.05, x1)):
            panel(p, ch, w, a, c, uh + 0.006, 0.995, side, 0.3, -0.04, 8, 6, bend=opened)
            for i in range(7):
                x = a + 0.45 + (c - a - 0.9) * i / 6
                f_ = w.frame(x, 0.93, side, 0.0)
                flush(p, Matrix.Translation((0, 0, side * (0.85 * (0.93 - uh) / (0.995 - uh)))) @ f_, 0, 0, 0, 0.15)
            pipe(p, "Detail", [w.pt(x, 0.99, side, 0.75) for x in (a + 0.3, c - 0.3)], 0.14, 6, 1)
    pipe(p, "Detail", [w.mid(x, uh - 0.004) for x in (x0, 16.8, x1)], 0.55, 10, 1)
    for x in (7.6, 12.2, 16.9, 21.8, 26.4):
        h = w.mid(x, uh - 0.004)
        spun(
            p, "Hardware", h - Vector((0.45, -0.15, 0)), h + Vector((0.45, -0.15, 0)), [(0, 0.55), (0.1, 0.72), (0.9, 0.72), (1, 0.55)], 12
        )
    for x in (10.0, 20.0):
        for side in (1, -1):
            p.piston(w.mid(x, uh + 0.015), w.pt(x + 0.3, 0.9, side, 0.25), 0.22, 0.45)

    # ---- the tip, drooped, with a red lens in a steel bezel
    def tip(x, k, drop):
        u_ = [i / 12 for i in range(13)]
        m = w.at(27.6)[2]
        ring_ = [w.pt(27.6, u, 1) for u in u_] + [w.pt(27.6, u, -1) for u in reversed(u_)]
        cy = w.y(27.6, 0.55)
        return [(x, cy + (q.y - cy) * k[0], m - drop + (q.z - m) * k[1]) for q in ring_]

    p.loft(
        "Secondary",
        FLAT,
        [tip(27.6, (1.0, 1.05), 0), tip(28.7, (0.97, 1.0), 0.15), tip(29.3, (0.9, 0.8), 0.7), tip(29.75, (0.72, 0.35), 1.7)],
    )
    a = w.pt(27.7, 0.0, 1)
    spun(p, "Detail", (28.3, a.y - 0.8, a.z - 0.2), (28.3, a.y + 0.1, a.z - 0.2), [(0, 0.8), (0.8, 0.8), (1, 0.66)], 14)
    spun(p, "Red", (28.3, a.y + 0.05, a.z - 0.2), (28.3, a.y + 0.7, a.z - 0.2), [(0, 0.55), (0.6, 0.4), (1, 0.1)], 14)
    for u in (0.2, 0.4, 0.6, 0.8):
        flush(p, frame((28.2, w.y(27.6, u), w.pt(27.6, u, 1).z + 0.02), (1, 0, 0), (0, 1, 0)), 0, 0, 0, 0.16)
    return game(b, light={"Secondary": 0.6, "Detail": 0.8, "*": 0.85}, poses={"nozzle": 0.65, "flap": 0.17, "keepflap": 0.17})


# The tier's colors hold no red of their own: the lens on the tip.
COL = dict(COL, Red="#9c2a22")
