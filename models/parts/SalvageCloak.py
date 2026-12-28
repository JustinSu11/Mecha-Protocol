"""SalvageCloak: two shells of good plates cut from other machines, spliced with new bolts and strapped, half closed round a lens."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import *  # noqa: F403
from kit.cloak import *  # noqa: F403  (last: its `shell` is the cloak's, not kit.shell's)
from parts.JunkCloak import THICK, bolt_on, lean, lens, on, point, shut_points, slim, slim_hose, slim_piston, slim_rails, strap_round, tuck, yoke
from parts.JunkCloak import slim_strip as strip

V = Vector  # the grade kit's own V takes three numbers
GRADE = "Salvage"
PAINTS = dict(PAINT, Void="#1d3148")
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one. The whole part is built with about that few and put in
# a node that the thinning leaves alone, so that nothing on it breaks.
PLAIN = 14000
# The donor of each slat: never two neighbors from one machine.
DONOR = ("Accent", "Secondary", "Primary", "Accent", "Secondary", "Primary", "Accent", "Secondary")
# The paint of the parts that are screwed onto a donor's plate, so that they stand out on it.
ON = {"Primary": "Secondary", "Secondary": "Primary", "Accent": "Secondary"}


def digits(q, ch, k, text, u, v, w=0.22, h=0.19):
    """The donor's stencil number, bent round slat k. Whole bars, one of them scraped short."""
    du, dv, gap = w * 0.24, h * 0.17, w * 0.34
    x = u - (len(text) * (w + gap) - gap) / 2
    n = 0
    for c in text:
        bars = dict(
            a=(0, h - dv, w, h),
            g=(0, h / 2 - dv / 2, w, h / 2 + dv / 2),
            d=(0, 0, w, dv),
            f=(0, h / 2, du, h),
            b=(w - du, h / 2, w, h),
            e=(0, 0, du, h / 2),
            c=(w - du, 0, w, h / 2),
        )
        for i, s in enumerate(SEG[c]):
            x0, y0, x1, y1 = bars[s]
            if n == 3:
                y0 = y0 + (y1 - y0) * 0.45 if y1 - y0 > x1 - x0 else y0
            strip(q, ch, k, x + x0, x + x1, v + y0, v + y1, -0.05, 0.1 + 0.008 * i, 2, 2, 0.02)
            n += 1
        x += w + gap


def splice(q, k, v, u0=0.66, u1=0.99, tall=0.085):
    """A bare steel adapter plate over the lap of two plates, with new bolts."""
    strip(q, "Ivory", k, u0, u1, v - tall / 2, v + tall / 2, -0.05, 0.14, 4, 2, 0.08)
    for u in (u0 + 0.07, u1 - 0.07):
        bolt_on(q, k, u, v, 0.28, "Detail", 0.14)


def build():
    b = Remake("SalvageCloak", (14, 14, 14), PAINTS, MESHES)
    b.shine = dict(MAT, Void=(0.55, 0.08))
    kept = b.node("keepnumbers", soft=0)  # the donor numbers have to show in the game too
    keep = p = lean(b)
    slim(keep)

    lens(keep, "Hardware", "Ivory", "Gold", "Detail")
    for s in (1, -1):  # the lens ring came from two machines, spliced
        for a0, a1, ch in ((28, 152, "Primary"), (208, 332, "Accent")):
            place = frame(LENS + yv(s * 1.48), X, Z) if s < 0 else frame(LENS + yv(s * 1.48), (-1, 0, 0), Z)
            arc(p, ch, place, 3.5, 4.12, math.radians(a0), math.radians(a1), -0.06, 0.2, 0.08, 5, 0.85)
        for a in (0, 180):
            d = across(math.radians(a))[0]
            f = face(LENS + d * 3.66 + yv(s * 1.55), Z, d, (0, s, 0))
            p.slab("Ivory", f, box(-0.85, -0.45, 0.85, 0.45, 0.18), 0.22, 0.06)
            for x in (-0.45, 0.45):
                p.bolt(f, x, 0, 0.17, 0.26, "Detail")
    yoke(p, "Hardware", "Primary", "Detail")
    slim_rails(p, "Hardware", "Ivory", "Gold", "Hardware")

    # ---- the eight plates
    for k, ch in enumerate(DONOR):
        # the second plate of a shell lies almost flush over the first one; with few steps the first has to sit a little deeper, or it cuts
        # through
        strip(p, ch, k, 0.0, 1.0, 0.0, 1.0, -THICK, -0.07 if k % 4 == 0 else 0.0, 8, 16, 0.14)
        strip(p, "Hardware", k, 0.08, 0.92, 0.04, 0.96, -THICK - 0.1, -THICK + 0.04, 6, 6)  # the dark liner
        for v in (0.3, 0.72):  # stiffeners inside
            strip(p, "Ivory", k, 0.14, 0.86, v - 0.022, v + 0.022, -THICK - 0.26, -THICK, 5, 1)
        for u, v in ((0.13, 0.045), (0.87, 0.045), (0.13, 0.955), (0.87, 0.955)):
            bolt_on(p, k, u, v, 0.26, "Detail")

    # pressed ribs from an old truck body
    for k, v0 in ((0, 0.42), (4, 0.5), (3, 0.13), (7, 0.62)):
        for i in range(3):
            v = v0 + 0.09 * i
            strip(p, DONOR[k], k, 0.14, 0.86, v - 0.028, v + 0.028, -0.05, 0.17, 6, 1, 0.1)
    # engine covers: louvres with the dark behind them
    for k, v0, n in ((2, 0.34, 4), (5, 0.36, 4), (7, 0.2, 3)):
        hi = v0 + 0.072 * n
        strip(p, ON[DONOR[k]], k, 0.2, 0.8, v0 - 0.03, hi + 0.015, -0.05, 0.1, 6, 6, 0.08)
        for i in range(n):
            v = v0 + 0.072 * i
            strip(p, "Hardware", k, 0.28, 0.72, v, v + 0.033, 0.06, 0.135, 4, 1, 0.02)
            strip(p, ON[DONOR[k]], k, 0.27, 0.73, v + 0.032, v + 0.05, 0.06, 0.24, 4, 1, 0.04)
        for u in (0.23, 0.77):
            for v in (v0 - 0.01, hi - 0.008):
                bolt_on(p, k, u, v, 0.26, "Detail", 0.09)
    # doubled brackets and a hatch on the other plates
    for k, v in ((1, 0.33), (6, 0.34), (0, 0.19), (4, 0.22), (3, 0.56), (7, 0.47)):
        strip(p, ON[DONOR[k]], k, 0.22, 0.78, v - 0.075, v + 0.075, -0.05, 0.13, 5, 3, 0.12)
        strip(p, "Ivory", k, 0.3, 0.7, v - 0.018, v + 0.018, 0.1, 0.24, 4, 1, 0.04)
        for u in (0.3, 0.7):
            for dv in (-0.045, 0.045):
                bolt_on(p, k, u, v + dv, 0.26, "Detail", 0.12)
    digits(kept, "Hardware", 1, "47", 0.5, 0.55)
    digits(kept, "Hardware", 6, "16", 0.5, 0.56)
    digits(kept, "Secondary", 3, "8", 0.5, 0.655, 0.24, 0.135)
    # adapter plates over the laps
    for k, vs in ((0, (0.34, 0.78)), (1, (0.14, 0.82)), (2, (0.2, 0.72)), (4, (0.38, 0.8)), (5, (0.16, 0.8)), (6, (0.2, 0.78))):
        for v in vs:
            splice(p, k, v)
    # old empty bolt holes
    for k, u, v in ((3, 0.35, 0.82), (3, 0.62, 0.82), (7, 0.4, 0.85), (2, 0.4, 0.84), (5, 0.55, 0.86), (0, 0.45, 0.72), (4, 0.5, 0.11)):
        f = on(k, u, v, 0.0)
        o, n = f.translation.copy(), f.to_3x3() @ Vector((0, 0, 1))
        spun(keep, "Ivory", o - n * 0.1, o + n * 0.07, [(0, 0.34), (1, 0.3), (1, 0.2)], 7)
        spun(keep, "Hardware", o - n * 0.1, o + n * 0.09, [(0, 0.19), (1, 0.19)], 6)

    # ---- one ratchet strap round each shell, and clamps along the upper edge
    for side in (1, -1):
        pts = strap_round(side, -2.55)
        p.bent("Gold", pts, [0.85] * len(pts), 0.2, Z, 0.05)
        for i in (0, -1):
            d = V((pts[i].x, pts[i].y, 0)).normalized()
            p.bolt(face(pts[i] + d * 0.05, (-d.y, d.x, 0), Z, d), 0, 0, 0, 0.34, "Detail")
        a = pts[24 if side > 0 else 21]
        d = V((a.x, a.y, 0)).normalized()
        ratchet(p, a, (-d.y, d.x, 0), d, 0.8)
        for k in range(8):
            if SLATS[k][0] != side:
                continue
            u = 0.45
            pts = [
                point(k, u, 0.93, 0.06),
                point(k, u, 1.0, 0.12),
                point(k, u, 1.012, -THICK / 2),
                point(k, u, 0.99, -THICK - 0.14),
                point(k, u, 0.93, -THICK - 0.1),
            ]
            p.bent("Ivory", pts, [0.5] * 5, 0.14, on(k, u, 0.97).to_3x3() @ Vector((1, 0, 0)), 0.04)
            o = point(k, u, 0.945, 0.08)
            n = on(k, u, 0.945).to_3x3() @ Vector((0, 0, 1))
            spun(p, "Detail", o, o + n * 0.22, [(0, 0.27), (0.6, 0.25), (1, 0.14)], 6)

    # ---- hydraulic cylinders from another machine, held by saddle clamps
    for side in (1, -1):
        a, c = shut_points(side)
        slim_piston(p, a, c, 0.46, 0.42)
        spun(p, "Primary", a.lerp(c, 0.2), a.lerp(c, 0.38), ring(0.3, 0.64, 0.6, 0.08), 12)
        slim_hose(
            p,
            [a.lerp(c, 0.12) + V((0, 0.55, 0)), a + V((0, 1.5, -0.8)), V((side * 3.6, 2.4, -2.9)), V((side * 2.4, 2.0, -4.3))],
            0.2,
            "Ivory",
            "Hardware",
        )

    # ---- the drum: two flanged halves of a winch, spliced in the middle
    spun(p, "Hardware", (0, 0, -5.4), (0, 0, -3.5), [(0, 2.6), (1, 2.6)], 24)
    spun(p, "Secondary", (0, 0, -4.85), (0, 0, -3.95), [(0, 2.6), (0.12, 2.95), (0.88, 2.95), (1, 2.6)], 24)
    for z, r0, r1, w, n, turn in ((-5.05, 2.4, 3.55, 0.55, 8, 0.2), (-3.72, 2.2, 3.15, 0.46, 7, 0.5)):  # two bolted flanges
        spun(p, "Ivory", (0, 0, z - w / 2), (0, 0, z + w / 2), [(0, r0), (0, r1 - 0.12), (0.2, r1), (0.8, r1), (1, r1 - 0.12), (1, r0)], 20)
        spun(p, "Hardware", (0, 0, z - 0.06), (0, 0, z + 0.06), [(0, r1 + 0.08), (1, r1 + 0.08)], 20)
        for i in range(n):
            a = TAU * i / n + turn
            p.bolt(frame((0, 0, z + w / 2 - 0.02), X, Y), math.cos(a) * (r1 - 0.34), math.sin(a) * (r1 - 0.34), 0, 0.24, "Detail")
    for deg, ch in ((90, "Primary"), (-90, "Accent")):
        a = math.radians(deg)
        d = V((math.cos(a), math.sin(a), 0))
        f = face(d * 2.9 + V((0, 0, -4.4)), (-d.y, d.x, 0), Z, d)
        p.slab(ch, f, box(-1.1, -0.42, 1.1, 0.42, 0.18), 0.28, 0.07)
        for x in (-0.7, 0.7):
            p.bolt(f, x, 0, 0.26, 0.28, "Detail")

    # ---- the foot: a dark base plate, two donor sheets and bare adapter plates on the sides
    half, low, high = FOOT
    p.slab("Hardware", frame((0, 0, low), X, Y), box(-half, -half, half, half, 2.1), high - low - 0.25, 0.22)
    for i, (x, ch) in enumerate(((-2.45, "Primary"), (2.45, "Accent"))):
        f = frame((x, 0, high - 0.3 + 0.03 * i), X, Y)
        donor(p, ch, f, box(-2.3, -4.0, 2.3, 4.0, 0.9), 0.28, holes=[(-1.0, 0.5), (0.9, -0.6)])
        for bx in (-1.55, 1.55):
            for by in (-3.3, 3.3):
                p.bolt(f, bx, by, 0.24, 0.32, "Detail")
    adapter(p, frame((0, 0, high - 0.08), X, Y), 2.0, 7.6, 0.25, 0.4, 0.26, (2, 4))
    for i, deg in enumerate((0, 90, 180, 270)):
        a = math.radians(deg)
        d = V((math.cos(a), math.sin(a), 0))
        f = face(d * (half - 0.05) + V((0, 0, (low + high) / 2 - 0.05)), (-d.y, d.x, 0), Z, d)
        adapter(p, f, 4.2, 1.35, 0.3, 0.3, 0.24, (3, 2), "Ivory" if i % 2 else ("Primary", "Secondary")[i // 2])

    # ---- cables from the foot to the pivots
    slim_hose(p, [(3.6, -3.4, high - 0.1), (4.4, -3.0, -3.8), (5.0, -1.4, -1.4), (4.85, -0.4, 0.5)], 0.25, "Ivory", "Hardware")
    slim_hose(p, [(-3.4, -3.6, high - 0.1), (-4.4, -2.8, -3.8), (-4.9, -1.5, -1.6), (-4.8, -0.5, 0.4)], 0.25, "Ivory", "Hardware")

    for ch, seed in (("Primary", 3), ("Secondary", 5), ("Accent", 8)):
        chips(p, 4, seed, ch, 0.7)
    tuck(b)
    return b
