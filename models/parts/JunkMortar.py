"""Stovepipe: a short fat trench mortar from scrap, a patched pipe on a round welded foot, held by two cheeks with pivots and two legs, its shells beside it.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

import random

from kit.remake import *  # noqa: F403
from kit.mortar import pipe as leaning
from kit.tier_junk import V, junk_look, patch, rust, strap, torn, weld, wire

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9000

M = leaning("Mortar")  # the pipe drawn lying flat: the mouth at y = 0, +z to the back of the mortar


def S(back, x=0.0, z=0.0):
    """A place on the leaning pipe, `back` studs behind its mouth."""
    return M @ V((x, -back, z))


def build():
    b = Remake("JunkMortar", (16, 20, 20), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    k = b.node("keep", soft=0)

    def ev(d):
        return V((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))

    def pt(d, y, r):
        return ev(d) * r + V((0, y, 0))

    def curved(a0, a1, y0, y1, r0, r1, wob=0.05):
        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            r = r0 + (r1 - r0) * v + wob * math.sin(u * 8 + v * 7)
            return (math.cos(a) * r, y0 + (y1 - y0) * v, math.sin(a) * r)

        return P

    def lathe(ch, y0, y1, r, sides=20, c=0.2):
        hoop(p, ch, y0, y1, 2.85, r, min(c, (y1 - y0) * 0.4), sides)  # hollow, or its ends would plug the bore

    def stud(a, n, r=0.34, q=p, ch="Detail"):
        a, n = V(a), V(n).normalized()
        spun(q, ch, a - n * 0.1, a + n * 0.28, [(0, r), (0.55, r), (1, r * 0.62)], 6)

    def seam(y, r, tube_r=0.22, wob=0.12, a0=0, a1=360):
        weld(p, [pt(d, y + wob * math.sin(d / 29), r) for d in range(a0, a1 + 1, 30)], tube_r)

    # ---------------- the pipe: odd lengths of scrap pipe, sleeved and welded
    with p.placed(M), k.placed(M):
        tube(p, "Hardware", [(-15.0, 3.05), (-0.4, 3.05), (-0.4, 2.58), (-9.0, 2.58), (-15.0, 2.58)], 24)
        spun(p, "Hardware", (0, -9.2, 0), (0, -8.7, 0), [(0, 2.66), (1, 2.66)], 24)
        lathe("Primary", -13.6, -9.4, 3.5, 20, 0.3)
        lathe("Secondary", -8.0, -3.7, 3.45, 20, 0.25)
        lathe("Red", -13.9, -13.2, 3.75)
        lathe("Accent", -9.8, -9.15, 3.72)
        seam(-13.15, 3.55)
        seam(-9.05, 3.45)
        seam(-7.95, 3.3, 0.24, 0.18)
        seam(-3.75, 3.35)
        # the mouth: two thick odd rings, open between them, held by crooked bars
        hoop(p, "Red", -3.6, -2.55, 3.0, 3.85, 0.25, 24)
        hoop(p, "Primary", -1.35, -0.08, 2.85, 4.0, 0.3, 24)
        hoop(p, "Detail", -0.42, 0.0, 2.7, 3.1, 0.08, 24)
        for d, ch, t in ((25, "Accent", 0.3), (100, "Secondary", -0.2), (165, "Hardware", 0.25), (232, "Detail", -0.3), (312, "Accent", 0.2)):
            p.bent(ch, [pt(d, -3.3, 3.65), pt(d + 10 * t, -2.0, 3.85), pt(d, -0.8, 3.95)], [1.15, 0.9, 1.2], 0.36, ev(d + 90))
        for i in range(8):
            a = 45 * i + 12
            stud(pt(a, -0.12, 3.5), (0, 1, 0), 0.33, k if i % 2 else p)
        # ragged sheets over the pipe, one plate gone at the front right
        torn(p, "Accent", curved(195, 292, -8.3, -3.3, 3.75, 3.72), 9, 6, 0.3, holes=[(0.45, 0.62, 0.15)], jag=0.55, seed=4)
        torn(p, "Primary", curved(-30, 48, -7.9, -3.9, 3.72, 3.68), 8, 5, 0.3, holes=[(0.55, 0.4, 0.14)], jag=0.6, seed=9)
        torn(p, "Secondary", curved(128, 215, -13.4, -9.9, 3.8, 3.75), 8, 5, 0.3, jag=0.55, seed=11)
        torn(p, "Accent", curved(20, 95, -12.9, -10.0, 3.74, 3.74), 7, 4, 0.28, holes=[(0.5, 0.5, 0.16)], jag=0.5, seed=15)
        torn(p, "Red", curved(62, 125, -7.6, -4.4, 3.68, 3.7), 7, 4, 0.26, jag=0.5, seed=17)
        torn(p, "Secondary", curved(40, 150, -3.3, -0.9, 4.12, 4.2), 9, 3, 0.26, holes=[(0.3, 0.5, 0.18)], jag=0.55, seed=23)
        torn(p, "Accent", curved(210, 285, -2.6, -0.2, 4.15, 4.2), 7, 3, 0.26, jag=0.6, seed=25)
        for d in (55, 135, 225, 270):
            stud(pt(d, -1.7, 4.3), ev(d), 0.34)
        for d, y in ((0, -0.8), (180, -2.9), (320, -0.8)):
            rust(p, curved(d - 20, d + 20, y - 0.8, y + 0.8, 4.02, 4.02, 0), 0.5, 0.5, 0.3, 0.36, int(d + 7), lift=0.14)
        # fat welds where the mouth ring was cut and joined again
        seam(-1.3, 3.92, 0.2, 0.22, 140, 300)
        weld(p, [pt(95 + 7 * math.sin(y * 4), y, 4.05) for y in (-1.35, -1.0, -0.65, -0.3)], 0.2)
        weld(p, [pt(12 + 6 * math.sin(y * 5), y, 4.05) for y in (-1.35, -1.0, -0.65, -0.3)], 0.2)
        for d, r_ in ((60, 3.45), (200, 3.55), (330, 3.5)):
            rust(p, lambda u, v, d=d, r_=r_: tuple(pt(d - 25 + 50 * u, -0.02, 2.95 + 0.9 * v)), 0.5, 0.5, 0.42, 0.34, d, lift=0.1)
        # the gap where the plate is gone shows ribs and a cable
        for y in (-7.0, -5.9, -4.8):
            p.bent("Hardware", [pt(d, y, 3.6) for d in (290, 308, 326, 344)], [0.45] * 4, 0.4, (0, 1, 0))
        pipe(p, "Detail", [pt(300, -8.8, 3.4), pt(312, -7.2, 4.15), pt(322, -5.0, 3.95), pt(318, -3.4, 3.5)], 0.24, 6, 3)
        # straps and wire that hold it together
        for y, seed in ((-12.3, 0), (-5.2, 1)):
            tube(p, "Detail", [(y - 0.28, 3.7), (y - 0.28, 4.02), (y + 0.28, 4.02), (y + 0.28, 3.7)], 24)
            for d in (40 + seed * 30, 150, 262):
                stud(pt(d, y, 4.05), ev(d), 0.34)
        wire(p, (0, -9.0, 0), (0, -8.2, 0), 3.55, 3.5, 0.16)
        wire(p, (0, -11.7, 0), (0, -10.5, 0), 3.9, 2.0, 0.22, "Detail")
        for d, y, r in ((150, -6.3, 3.5), (-60, -11.6, 3.55), (240, -2.4, 3.1), (65, -2.3, 3.1), (110, -11.0, 3.55), (10, -10.9, 3.55)):
            rust(k, curved(d - 22, d + 22, y - 1.0, y + 1.0, r, r, 0), 0.5, 0.5, 0.3, 0.32, int(d + 80), lift=0.16)
        # the breech: a stepped plug with a ball that sits in the foot
        spun(p, "Secondary", (0, -13.8, 0), (0, -15.6, 0), [(0, 3.5), (0.35, 3.45), (0.5, 2.7), (1, 2.4)], 20)
        spun(p, "Hardware", (0, -15.4, 0), (0, -17.0, 0), [(0, 1.5), (0.35, 1.3), (0.45, 1.85), (0.8, 1.8), (1, 1.0)], 16)
        for d in range(20, 380, 60):
            stud(pt(d, -15.0, 2.85), (ev(d) * 0.4 + V((0, -1, 0))), 0.36)
        # the clamp that the two legs hold, and the collar with the pivots
        tube(p, "Hardware", [(-4.45, 3.4), (-4.45, 4.1), (-3.75, 4.1), (-3.75, 3.4)], 24)
        tube(p, "Hardware", [(-8.75, 3.4), (-8.75, 3.95), (-8.05, 3.95), (-8.05, 3.4)], 24)
        for s in (1, -1):
            p.slab("Detail", frame((s * 3.8, -4.05, 0), (0, 1, 0), (0, 0, 1)) if s > 0 else frame((s * 3.8, -4.05, 0), (0, -1, 0), (0, 0, 1)), box(-0.55, -1.2, 0.55, 1.2, 0.2), 0.7, 0.12)

    pivot = S(8.4)

    # ---------------- the cradle: two cheeks from the foot to a trunnion on each side
    for s, ch, other in ((1, "Primary", "Secondary"), (-1, "Secondary", "Accent")):
        f = frame((s * 3.95, 0, 0), (0, s, 0), (0, 0, 1))
        y0, z0 = pivot.y, pivot.z
        pts = [(y0 - 3.4, -8.7), (y0 + 2.2, -8.7), (y0 + 1.9, -6.6), (y0 + 1.7, z0 + 0.3), (y0 + 0.9, z0 + 1.4), (y0 - 0.9, z0 + 1.4), (y0 - 1.8, z0 + 0.1), (y0 - 3.2, -6.2)]
        pts = [(y * s, z) for y, z in pts]
        p.slab(ch, f, pts if s > 0 else pts[::-1], 0.65, 0.16)
        out = f @ Matrix.Translation((0, 0, 0.6))
        # flanges along the edges, a bolted patch and rivets
        for a, c in (((y0 - 3.2, -8.3), (y0 - 1.5, z0 + 0.3)), ((y0 + 2.0, -8.3), (y0 + 1.4, z0 + 0.3))):
            strap(p, [(s * 4.75, a[0], a[1]), (s * 4.75, c[0], c[1])], 0.75, (0, 1, 0), "Hardware" if s > 0 else "Detail", 0.32)
        patch(p, other, out @ Matrix.Translation(((y0 - 0.6) * s, -5.2, 0)), 3.0, 3.2, 3 + s, 0.16 * s)
        for y, z in ((y0 - 2.2, -7.9), (y0 + 1.0, -7.9), (y0 - 0.9, -2.0), (y0 + 0.7, -2.0)):
            stud((s * 4.55, y, z), (s, 0, 0))
        # the trunnion: a drum, a ring of bolts and a big nut
        a = V((s * 3.2, y0, z0))
        spun(p, "Hardware", a, a + V((s * 2.3, 0, 0)), [(0, 1.7), (0.6, 1.7), (0.65, 1.95), (0.92, 1.95), (1, 1.7)], 18)
        spun(p, "Detail", a + V((s * 2.25, 0, 0)), a + V((s * 2.6, 0, 0)), [(0, 1.25), (1, 1.1)], 14)
        spun(p, "Accent", a + V((s * 2.55, 0, 0)), a + V((s * 3.15, 0, 0)), [(0, 0.75), (0.7, 0.75), (1, 0.55)], 6)
        for i in range(6):
            t = TAU * i / 6
            stud(a + V((s * 2.3, math.cos(t) * 1.55, math.sin(t) * 1.55)), (s, 0, 0), 0.3)
    strap(p, [(-4.4, pivot.y + 1.6, -7.0), (0, pivot.y + 2.0, -6.6), (4.4, pivot.y + 1.6, -7.0)], 0.9, (0, 0, 1), "Primary", 0.35)
    spun(p, "Detail", (-4.3, pivot.y - 2.9, -6.2), (4.3, pivot.y - 2.9, -6.2), [(0, 0.45), (1, 0.45)], 8)

    # ---------------- the round foot: a dark ring with ribs, a torn top plate, patches and bolts
    d = random.Random(5)

    def disk(ch, r, z0, z1, n=22, jag=0.0, seed=1, c=0.25):
        r_ = random.Random(seed)
        pts = [(math.cos(TAU * i / n) * (r - r_.uniform(0, jag)), math.sin(TAU * i / n) * (r - r_.uniform(0, jag))) for i in range(n)]
        p.slab(ch, frame((0, 0, z0), (1, 0, 0), (0, 1, 0)), pts, z1 - z0, c)

    tube_z = Matrix.Rotation(math.pi / 2, 4, "X")
    hoop(p, "Hardware", -10.0, -9.1, 6.1, 7.45, 0.22, 28, tube_z)
    disk("Hardware", 6.4, -9.55, -9.1, 20, 0, 1, 0.08)
    for i, (a0, a1, ch) in enumerate(((0.3, 3.3, "Detail"), (1.9, 4.6, "Secondary"), (5.5, 2.5, "Primary"))):
        u, w = (V((math.cos(a), math.sin(a), 0)) for a in (a0, a1))
        side = (w - u).normalized()
        p.bent(ch, [u * 6.4 + V((0, 0, -9.7)), w * 6.4 + V((0, 0, -9.7))], [1.0, 0.75], 0.58 - i * 0.05, (-side.y, side.x, 0))
        for q in (u, w):
            stud(q * 5.6 + V((0, 0, -9.75)), (0, 0, -1), 0.3)
    p.slab("Accent", frame((-2.6, 2.6, -9.5), (0.95, -0.3, 0), (-0.3, -0.95, 0)), [(-2.0, -1.4), (1.6, -1.8), (2.1, 0.2), (1.0, 0.5), (1.5, 1.6), (-1.6, 1.3)], 0.36, 0.08)
    spun(p, "Primary", (0, 0, -9.5), (0, 0, -10.0), [(0, 1.9), (0.7, 1.8), (1, 1.4)], 16)
    disk("Primary", 7.55, -9.2, -8.55, 24, 0.55, 3, 0.2)
    for i in range(9):
        a = TAU * i / 9 + 0.25
        stud((math.cos(a) * 6.45, math.sin(a) * 6.45, -8.55), (0, 0, 1), 0.45)

    def sector(ch, a0, a1, r0, r1, z, th, seed):
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            r = r0 + (r1 - r0) * v
            return (math.cos(a) * r, math.sin(a) * r, z)

        torn(p, ch, P, 7, 3, th, jag=0.45, seed=seed)

    sector("Secondary", 205, 262, 2.6, 7.3, -8.45, 0.22, 31)
    sector("Accent", 285, 325, 3.4, 7.2, -8.45, 0.22, 32)
    sector("Secondary", 55, 100, 4.6, 7.25, -8.45, 0.22, 33)
    sector("Red", 135, 180, 3.0, 6.8, -8.46, 0.2, 34)
    for a0 in (-20, 115, 190):
        weld(p, [(math.cos(math.radians(a0 + i * 9)) * 7.05, math.sin(math.radians(a0 + i * 9)) * 7.05, -8.45) for i in range(6)], 0.22)
    # the socket that takes the ball of the breech, on four welded gussets
    ball = S(16.3)
    spun(p, "Hardware", (0, ball.y, -8.7), (0, ball.y, ball.z - 0.2), [(0, 3.0), (0.4, 2.7), (0.5, 2.2), (0.85, 2.3), (1, 1.7)], 16)
    for a in (40, 140, 220, 320):
        u = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        f = frame(V((0, ball.y, -8.6)) + u * 2.0, u, (0, 0, 1))
        p.slab("Primary" if a in (40, 220) else "Secondary", f @ Matrix.Translation((0, 0, -0.3)), [(0, 0), (2.4, 0), (2.4, 0.5), (0.6, 2.7), (0, 2.7)], 0.6, 0.12)
        stud(V((0, ball.y, -8.4)) + u * 4.6, (0, 0, 1), 0.36)
    # two bent carry handles at the back of the foot
    for x in (-3.4, 3.4):
        pipe(p, "Accent" if x < 0 else "Detail", [(x - 1.1, -5.9, -8.6), (x - 1.0, -6.5, -7.3), (x + 1.0, -6.6, -7.2), (x + 1.1, -6.0, -8.6)], 0.32, 7, 3)

    # ---------------- two recoil springs behind the pipe, from the foot to the lower collar
    for s in (1, -1):
        top = S(11.0, s * 1.9, 3.5)
        low = V((s * 2.2, -4.7, -8.4))
        a, c = low.lerp(top, 0.12), low.lerp(top, 0.78)
        spun(p, "Hardware", low, low.lerp(top, 0.55), [(0, 0.55), (1, 0.55)], 10)
        spun(p, "Detail", low.lerp(top, 0.5), top, [(0, 0.34), (1, 0.34)], 8)
        coil(p, "Accent" if s > 0 else "Detail", a, c, 0.66, 4.5, 0.18, 5, 10)
        for q in (a, c):
            n = (top - low).normalized()
            spun(p, "Primary", q - n * 0.3, q + n * 0.3, [(0, 0.75), (0.3, 0.95), (0.7, 0.95), (1, 0.75)], 10)
        for q in (low, top):
            spun(p, "Hardware", q - V((0.6, 0, 0)), q + V((0.6, 0, 0)), [(0, 0.5), (0.2, 0.7), (0.8, 0.7), (1, 0.5)], 10)
        p.bent("Secondary", [S(11.0, s * 1.7, 2.4), top + V((0, 0, 0.0))], [1.2, 1.0], 0.5, (1, 0, 0))

    # ---------------- two legs in front: a dark sleeve, a bright rod, a spade foot
    feet = []
    for s, ch in ((1, "Secondary"), (-1, "Primary")):
        top, low = S(4.05, s * 4.5), V((s * 5.9, 7.0, -8.3))
        feet.append((top, low))
        mid = top.lerp(low, 0.45)
        spun(k, "Detail", top, mid, [(0, 0.48), (1, 0.48)], 8)
        u = (low - top).normalized()
        half = top.lerp(low, 0.245)
        if s > 0:  # a crooked splint, lashed on with two turns of wire
            out = V((s, 0.3, 0)).normalized()
            pipe(k, "Accent", [half - u * 1.25 + out * 0.45, half + out * 0.72, half + u * 1.2 + out * 0.5], 0.3, 6, 1)
            for d in (-0.75, 0.65):
                q = half + u * d + out * 0.18
                spun(k, "Hardware", q - u * 0.22, q + u * 0.22, [(0, 0.75), (0.3, 0.9), (0.7, 0.9), (1, 0.75)], 8)
        else:  # a patch of pipe welded over a break
            spun(k, "Secondary", half - u * 0.85, half + u * 0.8, [(0, 0.66), (0.1, 0.82), (0.9, 0.82), (1, 0.66)], 10)
            for d, ra in ((-0.85, 0.66), (0.8, 0.66)):
                spun(k, "Detail", half + u * (d - 0.14), half + u * (d + 0.14), [(0, ra), (0.5, ra + 0.14), (1, ra)], 8)
            stud(half + V((s * 0.82, 0, 0)), (s, 0, 0), 0.34)
        spun(p, ch, mid, low, [(0, 0.95), (0.06, 1.0), (0.1, 0.78), (0.86, 0.78), (0.9, 0.98), (1, 0.9)], 14)
        for t, r, col in ((0.45, 1.15, "Hardware"), (0.68, 0.98, "Accent"), (0.9, 1.08, "Hardware")):
            u = (low - top).normalized()
            q = top.lerp(low, t)
            spun(p, col, q - u * 0.35, q + u * 0.35, [(0, r * 0.85), (0.3, r), (0.7, r), (1, r * 0.85)], 12)
        spun(p, "Hardware", top - V((0.8, 0, 0)), top + V((0.8, 0, 0)), [(0, 0.6), (0.25, 0.9), (0.75, 0.9), (1, 0.6)], 12)
        stud(top + V((s * 0.8, 0, 0)), (s, 0, 0), 0.45, ch="Accent")
        p.slab("Hardware", frame((s * 5.9, 7.2, -8.75), (1, 0, 0), (0, 1, 0)), box(-1.45, -1.3, 1.45, 1.6, 0.6), 0.5, 0.15)
        p.slab(ch, frame((s * 5.9, 7.15, -8.3), (1, 0, 0), (0, 1, 0)), box(-1.0, -0.95, 1.0, 1.15, 0.45), 0.35, 0.12)
        # a block and a spade under the pad, down to the ground
        blade = [(-1.0, 0.0), (1.0, 0.0), (0.75, -0.4), (0.1 * s, -1.27), (-0.55, -0.6)]
        for f, pts in ((frame((s * 5.9, 7.45, -8.62), (1, 0, 0), (0, 0, 1)), blade), (frame((s * 5.9, 7.2, -8.62), (0, 1, 0), (0, 0, 1)), blade)):
            k.slab("Hardware", f @ Matrix.Translation((0, 0, -0.22)), pts[::-1] if pts[0][0] > pts[1][0] else pts, 0.44, 0.08)
        for x, y in ((-0.85, 0.95), (0.85, 0.95), (0.85, -0.8)):
            stud((s * 5.9 + x, 7.2 + y, -7.95), (0, 0, 1), 0.3)
    # the cross brace with a turnbuckle, and wire around one leg
    (t0, l0), (t1, l1) = feet
    a, c = t0.lerp(l0, 0.62), t1.lerp(l1, 0.62)
    spun(k, "Detail", a, c, [(0, 0.36), (1, 0.36)], 8)
    spun(p, "Accent", a.lerp(c, 0.36), a.lerp(c, 0.64), [(0, 0.5), (0.12, 0.8), (0.3, 0.55), (0.7, 0.55), (0.88, 0.8), (1, 0.5)], 6)
    strap(k, [t1.lerp(l1, 0.76), t0.lerp(l0, 0.53)], 0.6, (0, 0, 1), "Hardware", 0.3)
    for top, low, at in ((t0, l0, 0.53), (t0, l0, 0.62), (t1, l1, 0.62), (t1, l1, 0.76)):
        u, q = (low - top).normalized(), top.lerp(low, at)
        spun(k, "Hardware", q - u * 0.45, q + u * 0.45, [(0, 0.95), (0.2, 1.16), (0.8, 1.16), (1, 0.95)], 8)
        stud(q + V((0, 1.12, 0.3)), (0, 1, 0.3), 0.36)
    wire(p, t0.lerp(l0, 0.74), t0.lerp(l0, 0.85), 1.02, 3, 0.14)
    # a crank wheel on the left trunnion, to lay the gun
    hub_at = V((-6.95, pivot.y, pivot.z))
    p.loop("Accent", [hub_at + V((0, math.cos(TAU * i / 12) * 2.0, math.sin(TAU * i / 12) * 2.0)) for i in range(12)], 0.28, 6)
    for i in range(3):
        t = TAU * i / 3 + 0.5
        pipe(p, "Detail", [hub_at, hub_at + V((0, math.cos(t) * 2.0, math.sin(t) * 2.0))], 0.22, 5, 1)
    spun(p, "Hardware", hub_at + V((0.5, 0, 0)), hub_at - V((0.6, 0, 0)), [(0, 0.7), (1, 0.55)], 8)

    # ---------------- shells beside the pipe, in racks of bent strap; no two alike
    looks = {1: (("Secondary", "Accent", 7.4), ("Accent", "Hardware", 6.7)), -1: (("Primary", "Detail", 6.9), ("Secondary", "Accent", 7.5))}
    for s in (1, -1):
        for y, (body, band, high) in zip((1.0, -2.05), looks[s]):
            x, z = s * 6.3, -8.55
            h = high / 7.4
            spun(p, "Hardware", (x, y, z + 0.2), (x, y, z + 2.2 * h), [(0, 0.5), (0.1, 0.62), (0.8, 0.52), (1, 0.9)], 10)
            for i in range(4):
                u = V((math.cos(TAU * i / 4 + 0.78), math.sin(TAU * i / 4 + 0.78), 0))
                p.slab("Detail", frame(V((x, y, z)) + u * 0.3, u, (0, 0, 1)) @ Matrix.Translation((0, 0, -0.12)), [(0, 0), (1.05, 0), (1.05, 1.2), (0, 2.1)], 0.24, 0.05)
            out = 0.0 if s > 0 else math.pi
            dent_at, dent_t = out + (0.55 if y > 0 else -0.35) * s, 0.27 if y > 0 else 0.72
            rings = []
            for t, r in ((0, 0.75), (0.2, 1.3), (0.34, 1.42), (0.62, 1.42), (0.73, 1.3), (0.86, 1.05), (1, 0.55)):
                ring_ = []
                for i in range(14):
                    an = TAU * i / 14
                    da = math.atan2(math.sin(an - dent_at), math.cos(an - dent_at))
                    rr = r * (1 - 0.36 * math.exp(-((da / 0.55) ** 2) - ((t - dent_t) / 0.15) ** 2))
                    ring_.append((x + math.cos(an) * rr, y + math.sin(an) * rr, z + (2.0 + 4.5 * t) * h))
                rings.append(ring_)
            k.loft(body, FLAT, rings)
            spun(p, band, (x, y, z + 3.9 * h), (x, y, z + 4.5 * h), [(0, 1.5), (1, 1.5)], 14)
            spun(p, "Detail", (x, y, z + 6.4 * h), (x, y, z + 7.4 * h), [(0, 0.62), (0.4, 0.55), (1, 0.16)], 10)
        rail = [(s * 7.75, -3.8, -5.3), (s * 7.82, -0.5, -5.0), (s * 7.75, 2.75, -5.45)]
        p.bent("Hardware", [(s * 4.45, -2.3, -5.3), (s * 6.2, -3.75, -5.3), *rail, (s * 6.2, 2.7, -5.45), (s * 4.45, 2.0, -5.45)], [0.7] * 7, 0.28, (0, 0, 1))
        p.bent("Red" if s < 0 else "Accent", [(s * 4.45, -0.5, -5.0), (s * 7.9, -0.5, -5.0)], [0.6, 0.6], 0.3, (0, 1, 0))
        for y, fx, fy in ((-3.75, 5.8, -3.35), (2.68, 6.15, 2.4)):
            elbow = V((s * 7.4, y, -6.9))
            pipe(k, "Detail", [(s * 7.6, y, -5.2), elbow, (s * fx, fy, -8.45)], 0.36, 5, 1)
            spun(k, "Hardware", elbow - V((0, 0, 0.4)), elbow + V((0, 0, 0.4)), [(0, 0.6), (1, 0.6)], 6)
            k.slab("Hardware", frame((s * fx, fy, -8.6), (1, 0, 0), (0, 1, 0)), box(-0.7, -0.7, 0.7, 0.7, 0.3), 0.45, 0.0)
            weld(p, [(s * fx + math.cos(TAU * i / 8) * 0.75, fy + math.sin(TAU * i / 8) * 0.75, -8.3) for i in range(9)], 0.16)
            stud((s * 7.65, y, -5.3), (s, 0, 0), 0.32)

    # one shell is held in with wire, and the others have rust on them
    wire(p, (6.3, 1.0, -4.7), (6.3, 1.0, -3.9), 1.5, 2.5, 0.16)
    z = -8.55
    # rust rings where water stood, on two of the shells
    for x, y, high, at, rad, seed in ((6.3, 1.0, 7.4, 5.55, 1.2, 4), (-6.3, -2.05, 7.5, 5.5, 1.22, 6)):
        h, r_ = high / 7.4, random.Random(seed)
        edge = [(r_.uniform(-0.28, 0.12), r_.uniform(-0.1, 0.4)) for _ in range(14)]
        k.loft("Red", FLAT, [
            [(x + math.cos(TAU * i / 14) * (rad + grow), y + math.sin(TAU * i / 14) * (rad + grow), z + at * h + up + edge[i][side]) for i in range(14)]
            for grow, up, side in ((-0.08, -0.3, 0), (0.12, -0.2, 0), (0.12, 0.2, 1), (-0.08, 0.3, 1))
        ])
    # a crooked plate welded over a hole, on the red shell and the yellow one
    for x, y, high, ch, turn, seed, at, lean in ((-6.3, 1.0, 6.9, "Detail", math.pi - 0.25, 8, 4.7, 0.36), (6.3, -2.05, 6.7, "Secondary", -0.3, 12, 2.6, 0.0)):
        h = high / 7.4

        def skin(u, v, x=x, y=y, h=h, turn=turn, at=at, lean=lean):
            a = turn + (0.5 - u) * 1.3
            r = 1.44 + lean * (0.25 - v)
            return (x + math.cos(a) * r, y + math.sin(a) * r, z + (at + 1.1 * v + 0.2 * u) * h)

        torn(k, ch, skin, 4, 2, 0.24, jag=0.45, seed=seed)
        for u, v in ((0.15, 0.2), (0.85, 0.8)):
            a = V(skin(u, v))
            stud(a, (a.x - x, a.y - y, 0), 0.3)
    # a rust scab high on the yellow shell
    def scab(u, v, h=6.7 / 7.4):
        a, r = -0.75 + 1.5 * u, 1.54 - 0.36 * v
        return (6.3 + math.cos(a) * r, -2.05 + math.sin(a) * r, z + (4.75 + 1.05 * v) * h)

    torn(k, "Red", scab, 4, 2, 0.2, jag=0.6, seed=21)
    # bare metal where the paint is gone, and the deep rust goes into the rust paint
    chips(p, 26, 3, "Primary", 0.9)
    chips(p, 18, 5, "Secondary", 0.9)
    for part in (p, k):
        made = bpy.data.meshes.new("rust")
        part.mesh["Red"].to_mesh(made)
        part.mesh["Primary"].from_mesh(made)
        part.mesh["Red"].clear()
    junk_look(b)
    return b
