"""WarlordShield, "WarlordsWard". Warlord's Ward, Red Banner. A horo: the silk cape on ribs that caught arrows on a samurai's back. A lacquered cage, silk that breathes, broken arrows. A lantern inside"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#1a151c", Secondary="#a81430", Accent="#dca23c", Hardware="#141416", Detail="#b9b4bc", Red="#d8243c", Ivory="#d8c49a", Gold="#f0b848")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd8a0"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def silk(point, _facing):
    """The silk is crimson, lit from inside in the middle of each panel, with a gold crest and two gold hems. The lantern's paper
    shows a flame on each of its six panes."""
    a = math.atan2(point.y, point.x)
    if math.hypot(point.x, point.y) < 2.45:
        u = ((a / (TAU / 6)) % 1 - 0.5) * 2.3
        h = (point.z + 1.5) / 3.4
        width = max(0.85 * math.sqrt(max(h, 0)) * (1 - h) * 1.9, 0.001)
        d = abs(u) / width
        if 0 <= h <= 1 and d < 0.5 and h < 0.5:
            return (1.0, 1.0, 0.9)
        if 0 <= h <= 1 and d < 0.95:
            return (0.9, 0.5, 0.14)
        return (0.18, 0.05, 0.05) if abs(point.z) > 1.3 else (0.27, 0.08, 0.06)
    k = int((a + TAU / 16) // (TAU / 8)) % 8
    u = (((a + TAU / 16) / (TAU / 8)) % 1 - 0.06) / 0.88
    v = (point.z + 4.0) / 8.3
    glow = max(0, 1 - math.hypot((u - 0.5) * 1.7, (v - 0.5) * 1.25))
    fold = 0.78 + 0.22 * math.sin(u * 18.85)
    if k not in (1, 5) and (abs(v - 0.1) < 0.03 or abs(v - 0.9) < 0.03):
        return (0.36, 0.32, 0.26)
    edge = 0.5 if min(u, 1 - u) < 0.07 else 1.0
    base = 1.0 if k % 2 == 0 else 0.7
    return tuple(c * edge * fold for c in (0.15 * base + 0.12 * glow**2, 0.012 + 0.07 * glow**2, 0.03 + 0.04 * glow**2))


SHADES = {"Glow": silk}


def build():
    b = Remake("WarlordShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    E = lambda a: Vector((math.cos(a), math.sin(a), 0)); T_ = lambda a: Vector((-math.sin(a), math.cos(a), 0))
    PZ = [(-4.8, 3.3), (-3.6, 4.85), (-1.6, 6.0), (.8, 6.2), (2.8, 5.45), (4.3, 3.9), (5.2, 2.5)]
    def R(z):
        for (z0, r0), (z1, r1) in zip(PZ, PZ[1:]):
            if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return PZ[-1][1]
    P = lambda a, z, d=0: E(a) * (R(z) + d) + Vector((0, 0, z))
    ZS = [-4.8 + 10 * i / 24 for i in range(25)]
    # eight ribs of black lacquer with a gold spine, gold collars and red cord where the hoops cross
    for k in range(8):
        a = TAU * (k + .5) / 8
        p.bent("Primary", [P(a, z) for z in ZS], [.72] * 25, .42, T_(a), .1); p.bent("Accent", [P(a, z, .26) for z in ZS], [.2] * 25, .12, T_(a), .03)
        for z in (-2.7, 3.0):
            e = E(a); p.slab("Accent", face(P(a, z, .22), T_(a), Vector(Z), e), box(-.62, -.55, .62, .55, .2), .42, .08)
            for x in (-.38, .38): p.rivet(face(P(a, z, .64), T_(a), Vector(Z), e), x, .28, 0, .12); p.rivet(face(P(a, z, .64), T_(a), Vector(Z), e), x, -.28, 0, .12)
            for dz in (-.85, -.66, .66, .85): pipe(p, "Red", [P(a, z + dz, .3) + T_(a) * .46, P(a, z + dz, .5), P(a, z + dz, .3) - T_(a) * .46], .085, 6, 4)
        for z in (-.5, .35, 1.2): p.rivet(face(P(a, z, .32), T_(a), Vector(Z), E(a)), 0, 0, 0, .15)
        # a claw of gold at each rib's end, on the free side
        pipe(p, "Gold", [P(a, 4.3, .3), P(a, 5.25, .35), P(a, 5.9, -.15), P(a, 6.0, -.7)], lambda t: .3 - .2 * t, 8, 4); spun(p, "Gold", P(a, 4.7, .2), P(a, 5.15, .2), [(0, .34), (.3, .5), (.7, .5), (1, .34)], 12)
    # two hoops of braided red and gold cord tie the ribs
    for z in (-2.7, 3.0):
        for dz, ch, r, d in ((0, "Accent", .17, .62), (.3, "Red", .11, .52), (-.3, "Red", .11, .52)):
            pipe(p, ch, [P(TAU * i / 64, z + dz, d if ch == "Accent" else d - .02) for i in range(65)], r, 6, 1)
    # the silk: a panel between each two ribs, full and bellied. The front and the back one are drawn aside like curtains and tied, so the lantern shows
    NU, NV = 12, 26
    for k in range(8):
        q = b.node(f"silk{k}", (0, 0, 0), None, 0); ac = TAU * k / 8; half = TAU / 16 - .045; open_ = k in (1, 5)
        for part in ((0, 1) if not open_ else (0, 1)):
            rings_o, rings_i = [], []
            for j in range(NV + 1):
                v = j / NV; z = -4.0 + 8.3 * v
                if open_: w = .05 + .42 * abs(v - .42) ** 1.3; u0, u1 = (0, w) if part == 0 else (1 - w, 1)
                else: u0, u1 = (0, .5) if part == 0 else (.5, 1)
                row = []
                for i in range(NU // 2 + 1):
                    u = u0 + (u1 - u0) * i / (NU // 2); a = ac - half + 2 * half * u; belly = math.sin(math.pi * u) ** .8 * math.sin(math.pi * v) ** .5; pleat = .09 * math.sin(u * math.pi * 6) * math.sin(math.pi * v)
                    row.append(P(a, z, -.18 + .62 * belly + pleat))
                rings_o.append([tuple(c) for c in row])
            bm = q.mesh["Glow"]; V_ = [[bm.verts.new(c) for c in r] for r in rings_o]
            for l, h in zip(V_, V_[1:]):
                for i in range(len(l) - 1): bm.faces.new((l[i], l[i + 1], h[i + 1], h[i]))
        if not open_:
            # the crest, stitched onto the silk: a ring with three diamonds, or two bars
            def on(mx, my, lift=.1):
                u, v = .5 + mx / 4.9, .5 + my / 8.3
                belly = math.sin(math.pi * u) ** .8 * math.sin(math.pi * v) ** .5
                return P(ac - half + 2 * half * u, -4.0 + 8.3 * v, -.18 + .62 * belly + .09 * math.sin(u * math.pi * 6) * math.sin(math.pi * v) + lift)
            if k % 2 == 0:
                pipe(p, "Ivory", [on(math.cos(TAU * i / 28) * 1.5, math.sin(TAU * i / 28) * 1.5) for i in range(29)], .13, 5, 1)
                for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
                    cx, cy = math.cos(t) * .58, math.sin(t) * .58
                    for h_ in (-.3, -.15, 0, .15, .3):
                        half_w = .46 * (1 - abs(h_) / .4)
                        pipe(p, "Ivory", [on(cx - half_w, cy + h_), on(cx, cy + h_, .13), on(cx + half_w, cy + h_)], .1, 4, 1)
            else:
                for y_ in (.55, -.35):
                    pipe(p, "Ivory", [on(-1.6 + .4 * i, y_) for i in range(9)], .2, 5, 1)
            # gold binding at the hem and at the top, a row of fringe, and two stitched cross bands
            for z, r in ((-4.0, .13), (4.3, .13)): pipe(p, "Gold", [P(ac - half + 2 * half * i / 10, z, -.14) for i in range(11)], r, 6, 2)
            for i in range(1, 9): a = ac - half + 2 * half * i / 9; spun(p, "Gold", P(a, -4.0, -.1), P(a, -4.55, -.05), [(0, .07), (.25, .14), (1, .08)], 6)
        else:
            # the tie: a cord around each half, a knot and a tassel
            for u, s in ((.05, 1), (.95, -1)):
                a = ac - half + 2 * half * u; e = E(a); c = P(a, -.55, .3); coil(p, "Gold", c - T_(a) * .42, c + T_(a) * .42, .34, 3, .1, 6, 12)
                spun(p, "Gold", c + e * .25, c + e * .75, [(0, .2), (.5, .38), (1, .15)], 14); t0 = c + e * .5
                pipe(p, "Red", [t0, t0 + Vector((0, 0, -.6)) + e * .15, t0 + Vector((0, 0, -1.1)) + e * .12], .09, 6, 3); spun(p, "Gold", t0 + Vector((0, 0, -1.1)) + e * .12, t0 + Vector((0, 0, -1.5)) + e * .12, [(0, .16), (.6, .24), (1, .2)], 10); spun(p, "Red", t0 + Vector((0, 0, -1.45)) + e * .12, t0 + Vector((0, 0, -2.3)) + e * .2, [(0, .22), (.8, .36), (1, .3)], 10)
    # the lantern inside: six gold posts, paper panes that glow, lattice bars, lacquer caps. It stands on a black pole
    q = b.node("lamp", (0, 0, 0), None, 0)
    # the paper panes, finely divided so that a flame can be painted on each of the six
    prof = [(-2.3, 1.9), (-1.6, 2.2), (0, 2.35), (1.6, 2.2), (2.3, 1.9)]
    lv = [-2.3 + 4.6 * j / 22 for j in range(23)]
    rad = lambda z: next(r0 + (r1 - r0) * (z - z0) / (z1 - z0) for (z0, r0), (z1, r1) in zip(prof, prof[1:]) if z <= z1 + 1e-6)
    bm = q.mesh["Glow"]
    for i in range(6):
        c0, c1 = E(TAU * i / 6), E(TAU * (i + 1) / 6)
        V_ = [[bm.verts.new((c0.lerp(c1, k / 10)) * rad(z) + Vector((0, 0, z))) for k in range(11)] for z in lv]
        for lo, hi in zip(V_, V_[1:]):
            for k in range(10): bm.faces.new((lo[k], lo[k + 1], hi[k + 1], hi[k]))
    for i in range(6):
        a = TAU * i / 6; pipe(p, "Gold", [E(a) * 2.02 + Vector((0, 0, -2.4)), E(a) * 2.38 + Vector((0, 0, -1.6)), E(a) * 2.5 + Vector((0, 0, 0)), E(a) * 2.38 + Vector((0, 0, 1.6)), E(a) * 2.02 + Vector((0, 0, 2.4))], .17, 8, 5)
    for z, r in ((-1.45, 2.36), (0, 2.52), (1.45, 2.36)): pipe(p, "Primary", [E(TAU * i / 6) * r + Vector((0, 0, z)) for i in range(7)], .09, 6, 1)
    for s in (1, -1):
        prof = [(2.2, .3), (2.2, 2.35), (2.45, 2.55), (2.75, 2.35), (3.0, 1.4), (3.5, 1.1), (3.6, .5)]; q_ = p
        spun(p, "Primary", (0, 0, s * 2.2), (0, 0, s * 3.6), [((z - 2.2) / 1.4, r) for z, r in prof], 6); spun(p, "Gold", (0, 0, s * 2.3), (0, 0, s * 2.55), [(0, 2.62), (.5, 2.72), (1, 2.62)], 6)
        for i in range(6): a = TAU * (i + .5) / 6; p.bolt(face(E(a) * 2.2 + Vector((0, 0, s * 2.62)), T_(a), E(a) * -s, Vector((0, 0, s))), 0, 0, 0, .15, "Gold")
    spun(p, "Primary", (0, 0, -5.3), (0, 0, -3.4), [(0, .9), (1, .7)], 12); spun(p, "Primary", (0, 0, 3.4), (0, 0, 5.6), [(0, .6), (1, .6)], 12)
    for z in (-4.5, -3.9, 4.0, 4.6): spun(p, "Gold", (0, 0, z), (0, 0, z + .28), [(0, .8), (.5, .98), (1, .8)], 16)
    for i in range(6):
        a = TAU * (i + .5) / 6; c = E(a) * 2.07
        for x in (-.55, .55): pipe(p, "Primary", [E(a) * (r_ - .02) + T_(a) * x + Vector((0, 0, z)) for r_, z in ((1.66, -2.25), (2.05, -1.2), (2.12, 0), (2.05, 1.2), (1.66, 2.25))], .055, 5, 4)
    # the free end: an eight-sided lacquer cap with gold rim and a crest, spokes to the ribs
    spun(p, "Hardware", (0, 0, 5.2), (0, 0, 5.8), [(0, 2.2), (.4, 2.75), (1, 2.6)], 8); spun(p, "Primary", (0, 0, 5.75), (0, 0, 6.3), [(0, 2.45), (.7, 2.3), (1, 1.9)], 8)
    pipe(p, "Gold", [E(TAU * (i + .5) / 8) * 2.5 + Vector((0, 0, 5.85)) for i in range(9)], .16, 8, 1)
    pipe(p, "Gold", [E(TAU * i / 32) * 1.45 + Vector((0, 0, 6.38)) for i in range(33)], .14, 8, 1)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2; c = E(a) * .66; p.slab("Gold", frame(c + Vector((0, 0, 6.25)), E(a + math.pi / 2), -E(a)), [(-.55, 0), (0, -.62), (.55, 0), (0, .62)], .28, .08)
    spun(p, "Gold", (0, 0, 6.2), (0, 0, 7.0), [(0, .3), (.4, .42), (.6, .2), (.8, .28), (1, .06)], 12)
    for k in range(8):
        a = TAU * (k + .5) / 8; p.bent("Primary", [E(a) * r + Vector((0, 0, z)) for r, z in ((2.3, 5.5), (2.9, 5.35), (R(5.0), 5.0))], [.55] * 3, .34, T_(a), .08); p.bolt(frame(E(a) * 2.0 + Vector((0, 0, 6.3)), X, Y), 0, 0, 0, .17, "Gold")
        a2 = TAU * k / 8; p.rivet(frame(E(a2) * 1.95 + Vector((0, 0, 6.3)), X, Y), 0, 0, 0, .13)
    # the top of the stand is not bare: a ribbed lacquer deck with rivets
    for i in range(8):
        a = TAU * i / 8 + TAU / 16; p.slab("Primary", frame(E(a) * 2.2 + Vector((0, 0, -4.82)), E(a), T_(a)), [(-.55, -.45), (.75, -.75), (.75, .75), (-.55, .45)], .3, .08); p.slab("Accent", frame(E(a) * 2.3 + Vector((0, 0, -4.55)), E(a), T_(a)), box(-.45, -.08, .55, .08), .14, .03)
        for r_ in (1.75, 2.75): p.rivet(frame(E(a) * r_ + Vector((0, 0, -4.5)), X, Y), 0, 0, 0, .13)
    # the mounting foot and the lacquer stand, with a skirt of small laced plates as on a suit of armor
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.3), [(0, 4.6), (.3, 5.2), (1, 4.95)], 8)
    for i in range(8): a = TAU * i / 8 + TAU / 16; p.bolt(frame(E(a) * 4.35 + Vector((0, 0, -6.3)), X, Y), 0, 0, 0, .28)
    spun(p, "Primary", (0, 0, -6.35), (0, 0, -5.3), [(0, 3.9), (.6, 3.8), (1, 3.3)], 8); spun(p, "Gold", (0, 0, -5.95), (0, 0, -5.75), [(0, 4.0), (.5, 4.1), (1, 3.95)], 8)
    spun(p, "Primary", (0, 0, -5.35), (0, 0, -4.7), [(0, 2.9), (.7, 3.4), (1, 3.25)], 16); coil(p, "Red", (0, 0, -5.25), (0, 0, -4.65), 3.45, 4, .13, 6, 28)
    for i in range(8):
        a = TAU * i / 8; e, t = E(a), T_(a); c = e * 4.15 + Vector((0, 0, -5.45)); up = (Vector((0, 0, 1)) + e * .55).normalized(); n = (e - Vector((0, 0, .55))).normalized()
        for r, (w, ch) in enumerate(((1.55, "Primary"), (1.45, "Secondary"), (1.3, "Primary"))):
            o = c + up * (r * .5 - .55) + n * (.25 - r * .13) + e * .1; f = face(o, t, up, n)
            p.slab(ch, f, [(-w, -.34), (w, -.34), (w * .93, .34), (-w * .93, .34)], .24, .07)
            for x in (-.62, 0, .62): p.rivet(f, x * w, -.12, .24, .11); pipe(p, "Red" if r != 1 else "Gold", [f @ Vector((x * w - .18, -.3, .26)), f @ Vector((x * w + .18, .5, .2))], .07, 5, 1)
        p.slab("Gold", face(c + up * .95 + n * .15, t, up, n), box(-.5, -.18, .5, .18, .1), .3, .06)
    # arrows that the silk caught: some stuck by the head, with their feathers standing out, some broken off with splinters
    def arrow(a, z, tilt, up, L, broken, side=0.0, fc="Ivory"):
        o = P(a, z, .1); d = (E(a + side) + Vector((0, 0, up)) + T_(a) * tilt).normalized(); tip = o + d * L
        pipe(p, "Ivory", [o - d * 1.1, tip], .17, 8, 1); spun(p, "Hardware", o - d * .05, o + d * .28, [(0, .3), (.4, .24), (1, .13)], 8)
        u = d.cross(Vector(Z)).normalized(); v = d.cross(u)
        if broken:
            for i, (du, l) in enumerate(((u, .65), (v, .4), (-u - v, .5))): spun(p, "Ivory", tip + du.normalized() * .05, tip + d * l + du.normalized() * .14, [(0, .09), (1, .01)], 5)
            spun(p, "Red", tip - d * .7, tip - d * .35, [(0, .17), (1, .17)], 8)
        else:
            for s, n in ((u, v), (-u, v), (v, u)):
                f = frame(tip - d * 1.6, d, s); p.slab(fc, f, [(0, .1), (.15, .42), (1.05, .6), (1.7, .12)], .07, .015, True)
                p.slab("Hardware", f, [(.45, .14), (.75, .5), (.95, .52), (.7, .14)], .09, .01, True)
            for x in (1.42, .02, -.06): spun(p, "Gold" if x > 1 else "Hardware", tip - d * x, tip - d * (x - .14), [(0, .18), (1, .18)], 8)
            spun(p, "Gold", tip - d * .02, tip + d * .2, [(0, .17), (1, .12)], 8)
    for deg, z, tl, up, L, br, fc in ((112, 2.0, -.3, .4, 2.4, False, "Ivory"), (135, -.9, -.15, .2, 3.2, False, "Red"), (340, .8, .3, .35, 1.0, True, "Ivory"), (196, 1.8, -.5, .4, 1.3, True, "Ivory"),
            (315, 2.3, .15, .55, 3.3, False, "Red"), (240, .2, -.3, .25, 2.2, False, "Ivory"), (110, -1.9, .5, -.1, 1.4, True, "Ivory"), (140, 3.3, .1, .6, 2.6, False, "Ivory"), (305, -1.9, -.1, -.2, 2.2, True, "Ivory"), (20, -2.2, -.5, -.1, 1.7, False, "Red")):
        arrow(math.radians(deg), z, tl, up, L * .7 - (.45 if deg in (112, 135, 315, 305, 20, 140) else 0), br, 0, fc)
    b.shine = dict(Primary=(.35, .4), Secondary=(.3, .45), Accent=(.9, .32), Gold=(.95, .34), Red=(.2, .5), Ivory=(.05, .5), Detail=(.85, .3))


    return b
