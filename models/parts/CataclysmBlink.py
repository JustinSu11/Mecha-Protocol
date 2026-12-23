"""CataclysmBlink, "RiftJumper". Cataclysm blink, "Rift Jumper", Hurricane. A torn slit in the air, held open by a broken ring of steel claws. Wind goes in at the back (-y) and comes out at the front (+y)"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(Primary="#11606e", Secondary="#e3e8e6", Accent="#f0761a", Hardware="#12161a", Detail="#b8c4c8", Copper="#c97a45", Gold="#e0ab3c", Ivory="#eadfc4", Red="#c81f18")
MESHES = {
    "Secondary.HaloA": [("scrap*", None)],
    "Primary.HaloB": [("bit*", ("Primary", "Secondary", "Accent", "Hardware", "Detail"))],
    "Primary": [("*", ("Primary", "Hardware", "Void"))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#e2fff8"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def slit(point, _facing):
    """The hole: dark in the deep with arms of light that wind into the middle, a white hot torn edge, and orange lamps."""
    v = (point.z - 0.35) / 5.0
    w = 2.3 * max(0.0, 1 - v * v) ** 0.8 + 0.05 + noise.noise(Vector((v * 6, 0, 1))) * 0.5 * (1 - v**4)
    if abs(point.y) < 0.4 and abs(point.x) < w + 0.4 and abs(v) <= 1.02:
        u = abs(point.x) / w
        r = math.hypot(point.x * 1.9, point.z - 0.35)
        a = math.atan2(point.z - 0.35, point.x * 1.9)
        arm = 0.5 + 0.5 * math.sin(a * 3 + r * 2.1 + noise.noise(point * 0.8) * 1.4)
        k = max(0.0, arm - 0.55) * 1.8 + max(0.0, u - 0.65) * 1.6
        core = max(0.0, 1 - r / 1.4)
        k = min(1.0, k + core * 0.35)
        if u > 0.8:  # the torn edge: bright turquoise
            return (0.03, 0.92, 0.74)
        return (0.12 * k * k, min(1.0, 0.03 + 0.55 * k * k), min(1.0, 0.05 + 0.5 * k * k))
    if point.z > 0.35 + 4.6 or math.hypot(point.x, point.z - 0.35) > 5.4 and abs(point.y) > 1.6:
        return (1.0, 0.62, 0.25)
    return (0.45, 0.95, 0.85)


SHADES = {"Glow": slit}


def build():
    b = Remake("CataclysmBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V3 = Vector; d = random.Random(9); CZ = .35; C0 = V3((0, 0, CZ))
    def sweep(q, ch, pts, side, w, h, c=.12):
        P = [V3(x) for x in pts]; side = V3(side); rings = []; m = len(P) - 1
        for i, a in enumerate(P):
            t = (P[min(i + 1, m)] - P[max(i - 1, 0)]).normalized(); s = (side - t * side.dot(t)).normalized(); n = t.cross(s); ww, hh = (w(i / m) if callable(w) else w), (h(i / m) if callable(h) else h); cc = min(c, ww * .45, hh * .45)
            rings.append([tuple(a + s * u + n * v) for u, v in ((-ww + cc, -hh), (ww - cc, -hh), (ww, -hh + cc), (ww, hh - cc), (ww - cc, hh), (-ww + cc, hh), (-ww, hh - cc), (-ww, -hh + cc))])
        q.loft(ch, FLAT, rings)
    def out(at, n, up=(0, 0, 1)):
        n = V3(n).normalized(); up = V3(up); up = (up - n * up.dot(n)); up = up.normalized() if up.length > .01 else V3(Y); return frame(at, up.cross(n), up)
    def P3(a, r, y=0.0): return V3((math.cos(a) * r, y, CZ + math.sin(a) * r))
    def arcpts(a0, a1, r, y, n=20): return [P3(a0 + (a1 - a0) * i / n, r, y) for i in range(n + 1)]
    def arc_(q, ch, a0, a1, r0, r1, y0, y1, c=.12, taper=1.0):
        n = max(3, int(abs(a1 - a0) * 16)); rings = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; k = taper if i in (0, n) else 1; rm, rw = (r0 + r1) / 2, (r1 - r0) / 2 * k; ym, yw = (y0 + y1) / 2, (y1 - y0) / 2 * k; cc = min(c, rw * .8, yw * .8)
            rings.append([tuple(P3(a, rm + u, ym + v)) for u, v in ((-rw + cc, -yw), (rw - cc, -yw), (rw, -yw + cc), (rw, yw - cc), (rw - cc, yw), (-rw + cc, yw), (-rw, yw - cc), (-rw, -yw + cc))])
        q.loft(ch, FLAT, rings)
    R_ = math.radians
    A0, A1 = R_(123), R_(417)  # the ring is open at the top
    # ---- the dark core of the ring: two bows, front and back, tied by struts, with pipes and coils between them
    for s in (1, -1):
        arc_(p, "Hardware", A0, A1, 5.0, 5.8, s * .55, s * 1.25, .16)
        for a in range(12): arc_(p, "Detail", R_(122 + a * 25.5), R_(125 + a * 25.5), 4.86, 5.95, s * .45, s * 1.35, .06)
    for i in range(22):
        a = A0 + (A1 - A0) * (i + .5) / 22; spun(p, "Hardware" if i % 2 else "Detail", P3(a, 5.4, -.6), P3(a, 5.4, .6), [(0, .22), (.2, .16), (.8, .16), (1, .22)], 8)
    pipe(p, "Accent", arcpts(A0 + .05, A1 - .05, 5.9, .25, 60), .17, 8, 1); pipe(p, "Copper", arcpts(A0 + .1, A1 - .1, 5.75, -.28, 60), .13, 6, 1)
    for k in range(7): a = R_(132 + k * 45); coil(p, "Copper", P3(a - .09, 5.4, 0), P3(a + .09, 5.4, 0), .55, 4, .1, 5, 10)
    # ---- armor on both faces: petrol plates with a white rim band, orange marks, bolts
    for s in (1, -1):
        for i, (a0, a1) in enumerate(((126, 160), (167, 210), (218, 250), (290, 322), (330, 373), (380, 414))):
            a0, a1 = R_(a0), R_(a1); am_ = (a0 + a1) / 2
            push = (.0, .05, .0, .0, .05, .0)[i]; arc_(p, "Primary", a0, a1, 5.05, 6.35 + push, s * 1.3, s * 1.85, .16, .8)
            arc_(p, "Secondary", a0 + .05, a1 - .05, 6.2 + push, 6.75 + push, s * .75, s * 1.6, .14, .7)
            arc_(p, "Detail", a0 + .09, a1 - .09, 5.0, 5.2, s * 1.7, s * 2.02, .05)
            if i % 2 == 0:
                for k in range(3): arc_(p, "Accent", am_ - .17 + k * .13, am_ - .095 + k * .13, 5.3, 6.15, s * 1.82, s * 1.93, .03)
            else:
                f = out(P3(am_, 5.75, s * 1.85), (0, s, 0), (math.cos(am_), 0, math.sin(am_))); p.slab("Hardware", f, box(-.95, -.45, .95, .45, .15), .16, .04)
                for k in range(5): p.slab("Secondary", f @ Matrix.Translation((-.66 + k * .33, 0, .14)), box(-.07, -.32, .07, .32), .1, .02)
            for a in (a0 + .09, a1 - .09):
                for r_ in (5.38, 6.02): p.bolt(out(P3(a, r_, s * 1.85), (0, s, 0)), 0, 0, 0, .17)
            for k in range(5): a = a0 + .14 + (a1 - a0 - .28) * k / 4; p.rivet(out(P3(a, 6.75, s * 1.2), (math.cos(a), 0, math.sin(a)), (0, 1, 0)), 0, 0, 0, .13)
    for k, ang in enumerate((148, 178, 2, 32, 208, 332)):
        a = R_(ang); e = 1 if ang < 90 or ang > 270 else -1; o = P3(a, 6.55, 0); t = V3((-math.sin(a), 0, math.cos(a))) * e; rad = V3((math.cos(a), 0, math.sin(a)))
        sweep(p, "Detail", [o - t * .5, o + rad * .35 + t * .35, o + rad * .5 + t * 1.3], (0, 1, 0), lambda u: .55 - .4 * u, .1, .04); p.bolt(out(o - t * .3 + rad * .2, rad, (0, 1, 0)), 0, 0, 0, .18)
    # ---- the two broken ends of the ring: a clamp head with a lamp, torn cables hanging
    heads = b.node("lamps", (0, 0, 0))
    for a, sg in ((A0, -1), (A1, 1)):
        arc_(p, "Accent", a - .07, a + .07, 4.75, 6.5, -1.7, 1.7, .2); arc_(p, "Hardware", a + sg * .07, a + sg * .12, 4.95, 6.25, -1.3, 1.3, .1)
        for s in (1, -1):
            for r_ in (5.15, 6.1): p.bolt(out(P3(a, r_, s * 1.7), (0, s, 0)), 0, 0, 0, .22)
            heads.slab("Glow", out(P3(a, 5.62, s * 1.72), (0, s, 0)), box(-.3, -.3, .3, .3, .12), .1, .03)
        t = V3((-math.sin(a), 0, math.cos(a))) * sg
        for k in range(4):
            o = P3(a + sg * .1, 5.15 + k * .32, -.7 + k * .45); e = o + t * d.uniform(.5, 1.1) + V3((0, d.uniform(-.3, .3), d.uniform(-.5, .2))); pipe(p, "Accent" if k % 2 else "Hardware", [o, o.lerp(e, .5) + t * .2, e], .11, 6, 4); spun(p, "Copper", e, e + (e - o).normalized() * .25, [(0, .14), (1, .05)], 6)
    # ---- the claws: a lug on the ring, a hydraulic ram, a wrist and hooked talons that have the edge of the slit
    def edge(z): return 2.35 * max(0.0, 1 - (z / 5.0) ** 2) ** .8
    for k, ang in enumerate((150, 193, 236, 304, 347, 30)):
        a = R_(ang); base = P3(a, 5.05, 0); zz = base.z - CZ; z1 = zz * .6; tip = V3((math.copysign(edge(z1) + .05, math.cos(a)), 0, CZ + z1)); dr = (tip - base).normalized(); L = (tip - base).length; side = V3((-dr.z, 0, dr.x))
        wrist = base + dr * L * .36
        lug(p, base + V3((0, -1.0, 0)), base + V3((0, 1.0, 0)), .6)
        p.piston(base + dr * .2, wrist, .62, .42)
        for e in (1, -1):
            sweep(p, "Accent", [base + side * e * .75, base.lerp(wrist, .5) + side * e * 1.05, wrist + side * e * .55], V3((0, 1, 0)), .42, .2, .07)
            for u in (.25, .75): o = base.lerp(wrist, u) + side * e * .98; p.bolt(out(o + V3((0, .42, 0)), (0, 1, 0)), 0, 0, 0, .13); p.bolt(out(o - V3((0, .42, 0)), (0, -1, 0)), 0, 0, 0, .13)
        spun(p, "Hardware", wrist - V3((0, 1.0, 0)), wrist + V3((0, 1.0, 0)), [(0, .45), (.1, .8), (.9, .8), (1, .45)], 14)
        for e in (1, -1): spun(p, "Accent", wrist + V3((0, e * 1.0, 0)), wrist + V3((0, e * 1.16, 0)), [(0, .28), (1, .2)], 6)
        # three curved steel hooks: the two outer ones come round the front and the back of the edge, the middle one bites into it
        ed = V3((math.copysign(edge(z1), math.cos(a)), 0, CZ + z1)); bend = side * (1 if k % 2 else -1)
        spun(p, "Hardware", wrist, wrist + dr * .7, [(0, .72), (.7, .66), (1, .42)], 10)
        for y in (-1, 0, 1):
            root = wrist + dr * .45 + V3((0, y * .45, 0))
            k1 = root.lerp(ed, .45) + bend * (.7 if y == 0 else .5) + V3((0, y * .95, 0))
            k2 = ed + bend * .25 - dr * .25 + V3((0, y * .85, 0)); tipp = ed + dr * .55 - bend * .25 + V3((0, y * .2, 0))
            sweep(p, "Secondary" if y else "Detail", [root, k1, k2, tipp], bend.cross(dr), lambda u: .34 * (1 - u * .8), lambda u: .55 * (1 - u) + .05, .1); sweep(p, "Detail", [k2, k2.lerp(tipp, .55), tipp + dr * .25], bend.cross(dr), lambda u: .2 * (1 - u) + .03, lambda u: .26 * (1 - u) + .03, .04)
            spun(p, "Accent", k1 - V3((0, .3, 0)), k1 + V3((0, .3, 0)), [(0, .22), (.2, .34), (.8, .34), (1, .22)], 8)
    # ---- the back takes the wind in: four bell mouths with vanes. The front lets it out: four flat blade nozzles
    mouths = b.node("mouths", (0, 0, 0))
    for ang in (138, 222, 318, 42):
        a = R_(ang); c = P3(a, 5.6, 0); inw = V3((-math.cos(a) * .12, -1, -math.sin(a) * .12)).normalized()
        o = c + V3((0, -1.7, 0))
        spun(p, "Secondary", o, o + inw * 1.9, [(0, .72), (.35, .7), (.6, .85), (.85, 1.12), (1, 1.2), (.99, .98), (.8, .82), (.45, .62)], 24)
        spun(p, "Accent", o + inw * 1.55, o + inw * 1.75, [(0, 1.08), (0, 1.2), (1, 1.3), (1, 1.14), (0, 1.08)], 24); spun(p, "Primary", o + inw * .2, o + inw * .75, [(0, .8), (.2, .92), (.8, .92), (1, .82)], 12)
        spun(mouths, "Glow", o + inw * .55, o + inw * .65, [(0, .6), (1, .6)], 16)
        fr = along(o + inw * .7, o + inw * 2)
        for k in range(6): p.slab("Hardware", fr @ Matrix.Rotation(TAU * k / 6, 4, "Z") @ Matrix.Translation((.45, 0, .3)) @ Matrix.Rotation(R_(35), 4, "X"), box(-.32, -.09, .44, .09, .03), .07, .02)
        spun(p, "Detail", o + inw * .7, o + inw * 1.55, [(0, .3), (.6, .24), (1, .03)], 10)
        # the nozzle in front
        f0 = c + V3((0, 1.75, 0)); rad = V3((math.cos(a), 0, math.sin(a))); tan = V3((-math.sin(a), 0, math.cos(a)))
        sweep(p, "Primary", [f0, f0 + V3((0, .9, 0)) - rad * .1, f0 + V3((0, 1.7, 0)) - rad * .45], tan, lambda u: 1.0 - .2 * u, lambda u: .5 - .32 * u, .1)
        for k in (-1, 0, 1): sweep(p, "Secondary", [f0 + tan * k * .5 + V3((0, .5, 0)) + rad * .45, f0 + tan * k * .45 + V3((0, 1.9, 0)) - rad * .22], tan, .09, .2, .03)
        mouths.slab("Glow", out(f0 + V3((0, 1.72, 0)) - rad * .45, (0, 1, 0), tuple(rad)), box(-.62, -.1, .62, .1, .03), .05, .01)
        for k in (-1, 1): p.bolt(out(f0 + tan * k * .65 + V3((0, .2, 0)) + rad * .48, rad, (0, 1, 0)), 0, 0, 0, .17)
    # ---- the foot: a bolted plate, a yoke that holds the ring, two pressure bottles and a gauge
    def zt(q, ch, prof, n=8): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + TAU / 16) * r, math.sin(TAU * i / n + TAU / 16) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    zt(p, "Hardware", [(-7, .4), (-7, 4.3), (-6.75, 4.6), (-6.4, 4.6), (-6.2, 4.1), (-6.2, .4)])
    zt(p, "Accent", [(-6.25, 3.3), (-6.25, 3.75), (-6.05, 3.75), (-6.05, 3.3)])
    for i in range(8): a = TAU * i / 8; p.bolt(frame((math.cos(a) * 4.0, math.sin(a) * 4.0, -6.2), X, Y), 0, 0, 0, .24)
    p.slab("Primary", frame((0, 0, -6.25), X, Y), box(-2.4, -2.2, 2.4, 2.2, .7), .55, .14)
    for s in (1, -1):
        p.slab("Primary", out((0, s * 1.55, -5.1), (0, s, 0)), [(-2.6, -1.1), (2.6, -1.1), (1.7, .55), (.9, .8), (-.9, .8), (-1.7, .55)], .4, .1); p.slab("Secondary", out((0, s * 1.95, -5.2), (0, s, 0)), box(-1.3, -.62, 1.3, .5, .2), .14, .04)
        for x in (-1.05, 1.05): p.bolt(out((x, s * 2.08, -5.2), (0, s, 0)), 0, 0, 0, .17)
        gauge(p, out((0, s * 2.1, -5.2), (0, s, 0)), .55) if s > 0 else label(p, out((0, s * 2.1, -5.2), (0, s, 0)), 1.6, .75)
        x = s * 3.3
        spun(p, "Secondary", (x, -2.0, -5.35), (x, 2.0, -5.35), [(0, .25), (.06, .65), (.14, .78), (.86, .78), (.94, .65), (1, .25)], 20)
        for y in (-1.15, 1.15): spun(p, "Hardware", (x, y - .2, -5.35), (x, y + .2, -5.35), [(0, .78), (.2, .92), (.8, .92), (1, .78)], 20); p.slab("Hardware", frame((x, y, -6.3), X, Y), box(-.45, -.25, .45, .25, .1), .4, .06)
        spun(p, "Accent", (x, -.25, -5.35), (x, .25, -5.35), [(0, .8), (1, .8)], 20); spun(p, "Copper", (x, 2.0, -5.35), (x, 2.45, -5.35), [(0, .3), (.5, .34), (1, .18)], 6)
        braid(p, [(x, 2.3, -5.35), (x * 1.3, 2.7, -4.4), (x * 1.45, 1.9, -2.8), (math.cos(R_(215 if s < 0 else 325)) * 5.7, 1.0, CZ + math.sin(R_(215 if s < 0 else 325)) * 5.7)], .2, "Accent")
    # ---- loose pieces: broken segments that float in the gap, and scraps that go through the slit
    for i, (a0, a1) in enumerate(((63, 76), (84, 97), (104, 116))):
        am_ = R_((a0 + a1) / 2); c = P3(am_, 5.75, 0); q = b.node(f"bit{i}", tuple(c), None, .03); h = R_((a1 - a0) / 2)
        def Q(a, r, y): return P3(am_ + a, r, y) - c
        for ch, r0, r1, y0, y1, k in (("Hardware", 5.2, 5.8, -.9, .9, 1.0), ("Primary", 5.35, 6.3, .9, 1.45, .9), ("Primary", 5.35, 6.3, -1.45, -.9, .9), ("Secondary", 6.0, 6.55, -.8, .8, .7), ("Detail", 6.45, 6.9, -.25, .25, .9)):
            q.loft(ch, FLAT, [[tuple(Q(h * k * u, rr + (.25 if u < 0 and rr == r0 else 0), yy)) for rr, yy in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))] for u in (-1, -.3, .4, 1)])
        for s in (1, -1):
            q.bolt(out(Q(0, 5.8, s * 1.45), (0, s, 0)), 0, 0, 0, .2); q.slab("Accent", out(Q(h * .4, 5.8, s * 1.45), (0, s, 0)), box(-.12, -.4, .12, .4, .04), .08, .02)
        q.slab("Glow", out(Q(-h * .9, 5.6, 0), tuple(Q(-h * 1.6, 5.6, 0) - Q(-h * .9, 5.6, 0)), (0, 1, 0)), box(-.5, -.18, .5, .18, .05), .06, .01)
    N = 12
    for i in range(N):
        a_ = TAU * i / N; q = b.node(f"scrap{i}", (math.cos(a_) * 6.3, math.sin(a_) * 6.3, CZ + (i * 5 % N - N / 2) * .8), None, .02); w = d.uniform(.3, .65); h = d.uniform(.35, .75); o = [(-w, -h), (w * .7, -h * .8), (w, h * d.uniform(.1, .5)), (-w * .2, h), (-w * .9, h * .3)]
        q.slab("Primary" if i % 3 == 0 else "Secondary" if i % 3 == 1 else "Hardware", frame((0, 0, -.1), X, Y), o, .22, .05); q.slab("Accent" if i % 4 == 0 else "Detail", frame((0, 0, .1), X, Y), [(x * .5, y * .4) for x, y in o], .1, .02); q.rivet(frame((0, 0, .2), X, Y), 0, 0, 0, .12)
    b.spots["scraps"] = N; b.spots["cz"] = CZ
    b.shine = dict(Primary=(.45, .32), Secondary=(.3, .34), Accent=(.4, .36), Detail=(.92, .26), Copper=(.95, .28), Hardware=(.7, .42))
    chips(p, 30, 3, "Primary", .7)


    # the slit: a torn hole onto another sky, seen from the front and the back
    hole_ = b.node("hole", (0, 0, 0), None, 0).mesh["Glow"]
    NV, NU = 48, 14
    for side in (1, -1):
        rows = []
        for i in range(NV + 1):
            v = i / NV * 2 - 1
            w = 2.3 * max(0.0, 1 - v * v) ** .8 + .05 + (noise.noise(Vector((v * 6, 0, 1))) * .5) * (1 - v ** 4)
            rows.append([hole_.verts.new((w * (j / NU * 2 - 1), side * (.04 + .22 * (1 - (j / NU * 2 - 1) ** 2)), CZ + v * 5.0)) for j in range(NU + 1)])
        for i in range(NV):
            for j in range(NU):
                q_ = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
                hole_.faces.new(q_ if side < 0 else q_[::-1])
    # a rim round the torn edge, so its light holds on the small model too
    ends = [[], []]
    for i in range(NV + 1):
        v = i / NV * 2 - 1
        w = 2.3 * max(0.0, 1 - v * v) ** .8 + .05 + (noise.noise(Vector((v * 6, 0, 1))) * .5) * (1 - v ** 4)
        for k, sx in enumerate((-1, 1)): ends[k].append(Vector((sx * w, 0, CZ + v * 5.0)))
    rim = b.node("rim", (0, 0, 0), None, 0)
    for line in ends: pipe(rim, "Glow", line, lambda t: .14 + .17 * math.sin(math.pi * t), 5, 1)
    return b
