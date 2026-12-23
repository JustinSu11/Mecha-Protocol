"""GodBlink, "PillarOfLight". God blink, "Pillar of Light". A column split down the middle and floated apart: its curved stones are the jambs of an open door, a broken pointed arch above, and a tall opening of light between them. Gold rings turn around it. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(Primary="#a89d88", Secondary="#0650b8", Accent="#f0c25a", Hardware="#15141a", Detail="#a8782f", Gold="#d99a22", Ivory="#cdc3ab", Copper="#c9863f")
MESHES = {
    # the gold rings circle the door and the keystone floats above the light
    "Accent.HaloA": [("ring*", None)],
    "Accent.LampA": [("key", None)],
    "Primary": [("*", ("Primary", "Ivory"))],
    "Secondary": [("*", ("Secondary", "Hardware", "Foam", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#cfe4ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def doorway(point, _facing):
    """The way through: pointed doorways one inside the other, bluer as they go in, down to a white spot."""
    x, z = point.x, point.z
    up = z - 2.4
    inside = 3.0 - abs(x) if up <= 0 else (1.0 - math.sqrt(x * x / 9.0 + up * up / 12.25)) * 3.0
    d = max(0.0, min(inside, z + 6.2))
    spot = math.exp(-(x * x + (z + 0.4) ** 2) * 0.45)
    step = (d / 0.75) % 1.0
    deep = min(1.0, d / 2.6)
    rim = 1.0 if d < 0.3 or step < 0.34 else 0.0
    base = (0.05 - 0.04 * deep, 0.22 - 0.16 * deep, 0.62 - 0.3 * deep)
    edge = (0.45 - 0.25 * deep, 0.66 - 0.28 * deep, 0.9 - 0.15 * deep)
    lit = tuple(c + (b - c) * rim for c, b in zip(base, edge))
    return tuple(c + (w - c) * spot for c, w in zip(lit, (1.0, 0.95, 0.82)))


SHADES = {"Glow": doorway}



def rock(p, place, center, size, seed, ch="Rock", sub=3):
    """A piece of a meteorite: scooped out by its fall, not round."""
    r = random.Random(seed); dents = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.12, .34), r.uniform(.35, .75)) for _ in range(13)]
    for v in bmesh.ops.create_icosphere(p.mesh[ch], subdivisions=sub, radius=1)["verts"]:
        d = v.co.normalized(); k = 1.0
        for n, deep, wide in dents:
            x = (d - n).length / wide
            if x < 1: k -= deep * (1 - x * x)
        k = min(k, .98); q = [max(-.82, min(.82, d[i] * k * 1.12)) for i in range(3)]; v.co = place @ (Vector(center) + Vector([q[i] * size[i] for i in range(3)]))


def glyph(q, ch, at, rr, w, h, r): # a sign of a few strokes on a grid of 3 x 4 points. `at` turns its x and y into a place
    pts = [(x, y) for x in (0, 1, 2) for y in range(4)]; st = [((1, 0), (1, 3))] if rr.random() < .55 else [((0, 0), (0, 3))]
    for _ in range(rr.choice((2, 2, 3))): a, c = rr.sample(pts, 2); st.append((a, c))
    for a, c in st: q.horn(ch, [at((p[0] - 1) / 2 * w, (p[1] - 1.5) / 3 * h) for p in (a, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), c)], [r, r * 1.15, r * .8], 5)


def build():
    b = Remake("GodBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    rr = random.Random(11); V_ = lambda x, y, z: Vector((x, y, z))
    ER = lambda a, r, z=0: V_(math.cos(a) * r, math.sin(a) * r, z)
    def lathe(q, ch, prof, n=40, o=V_(0, 0, 0), sq=False):
        """A ring around the z axis from (z, r) points."""
        q.loft(ch, FLAT, [[tuple(ER(TAU * i / n + (TAU / n / 2 if sq else 0), r, z) - o) for i in range(n)] for z, r in prof + prof[:1]], False)
    def sector(q, ch, a0, a1, r0, r1, z0, z1, n=10, o=V_(0, 0, 0), jag=0, seed=1, c=.1, flute=0, nz=1):
        """A piece of a hollow drum: flutes outside, broken ends."""
        d = random.Random(seed); levels = [z0, z0 + c] + [z0 + (z1 - z0) * k / nz for k in range(1, nz)] + [z1 - c, z1]
        wob = [(d.uniform(-jag, jag), d.uniform(-jag, jag)) for _ in levels]; wob[1] = wob[0]; wob[-2] = wob[-1]; rings = []
        for li, z in enumerate(levels):
            b0, b1 = a0 + wob[li][0], a1 + wob[li][1]; cut = c if li in (0, len(levels) - 1) else 0; out = []
            for i in range(n + 1):
                a = b0 + (b1 - b0) * i / n; fl = flute * abs(math.sin(a * 10)) ** .7 if flute else 0; out.append(tuple(ER(a, r1 - fl - cut, z) - o))
            out += [tuple(ER(b1 + (b0 - b1) * i / n, r0 + cut, z) - o) for i in range(n + 1)]
            rings.append(out)
        q.loft(ch, FLAT, rings)
    def radial(a, r, z, o=V_(0, 0, 0)): return face(ER(a, r, z) - o, V_(-math.sin(a), math.cos(a), 0), V_(0, 0, 1), ER(a, 1))
    def flatz(a, r, z, o=V_(0, 0, 0), down=False): return face(ER(a, r, z) - o, ER(a, 1), ER(a + math.pi / 2, 1), V_(0, 0, -1 if down else 1))
    def gem(q, f, w, h, o_=0):
        q.slab("Gold", f, [(0, -h * 1.45), (w * 1.5, 0), (0, h * 1.45), (-w * 1.5, 0)], .14, .05); q.slab("Secondary", f @ Matrix.Translation((0, 0, .1)), [(0, -h), (w, 0), (0, h), (-w, 0)], .2, .09)
    # ---- the sill: a flat dark mounting plate across the doorway, no column base
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.8, -3.0, 5.8, 3.0, 1.3), .45, .12)
    p.slab("Detail", frame((0, 0, -6.55), X, Y), box(-5.2, -2.4, 5.2, 2.4, 1.0), .2, .06); p.band("Gold", frame((0, 0, -6.55), X, Y), box(-5.4, -2.6, 5.4, 2.6, 1.1), 0, .28, .06, .26)
    for x in (-4.9, -2.9, 2.9, 4.9):
        for y in (-2.45, 2.45): p.bolt(frame((x, y, -6.3), X, Y), 0, 0, 0, .25)
    for y in (-.95, .95): p.slab("Secondary", frame((0, y, -6.35), X, Y), box(-2.5, -.22, 2.5, .22, .08), .14, .04)
    for y, sg in ((3.0, 1), (-3.0, -1)):
        f = face(V_(0, y, -6.78), V_(-sg, 0, 0), V_(0, 0, 1), V_(0, sg, 0))
        for k in range(7): glyph(p, "Gold", lambda x, y_, k=k, f=f: f @ Vector((-1.8 + k * .6 + x, y_, .04)), rr, .32, .3, .04)
    # ---- the light of the door: a thin sheet with a pointed head, made of rows so that the game can paint the depth into it
    def halfw(z): return 3.0 if z <= 2.4 else 3.0 * math.sqrt(max(.003, 1 - ((z - 2.4) / 3.5) ** 2))
    d_ = b.node("door", soft=0); rows_ = [-6.2 + 12.07 * k / 48 for k in range(49)]
    d_.loft("Glow", FLAT, [[(halfw(z) * (i / 10 - 1), .06, z) for i in range(21)] + [(halfw(z) * (1 - i / 10), -.06, z) for i in range(21)] for z in rows_])
    def doorline(k): return [V_(-halfw(z) * k, 0, -6.2 + (z + 6.2) * k) for z in rows_] + [V_(halfw(z) * k, 0, -6.2 + (z + 6.2) * k) for z in rows_[::-1]]
    for y in (-.22, .22): pipe(p, "Gold", [v + V_(0, y, 0) for v in doorline(1.02)], .14, 8, 1)
    # ---- the column, split down its length: two half shells of three fluted stones each, floated apart into the jambs of a door
    drums = []; SPAN = math.radians(55)
    for k, (z0, z1, out, R) in enumerate(((-5.9, -3.1, 1.0, 4.3), (-2.4, .55, 1.75, 4.45), (1.2, 3.55, 1.15, 4.2))):
        for i, am in enumerate((0.0, math.pi)):
            a0, a1 = am - SPAN, am + SPAN; off = ER(am, out + (.2 if (i + k) % 2 else -.1), 0); o = ER(am, 3.4, (z0 + z1) / 2)
            name = f"drum{k}_{i}"; q = b.node(name, tuple(o + off), soft=0); drums.append([name, am, k])
            sector(q, "Primary", a0, a1, 2.9, R, z0, z1, 36, o, .06, k * 7 + i, .12, 0, 2)
            aa = a0 + .12
            while aa < a1 - .1: # the flutes: rounded ribs with sharp shadows between them
                if abs(aa - am) > .23: spun(q, "Ivory", ER(aa, R - .02, z0 + .24) - o, ER(aa, R - .02, z1 - .24) - o, [(0, .03), (.06, .16), (.94, .16), (1, .03)], 8)
                aa += .11
            for z, sg in ((z0, 1), (z1, -1)): sector(q, "Gold", a0 + .02, a1 - .02, R - .4, R + .14, z + sg * .2 - .09, z + sg * .2 + .09, 20, o, 0, 1, .04)
            sector(q, "Secondary", a0 + .04, a1 - .04, R - .2, R + .05, z0 + .34, z0 + .62, 20, o, 0, 1, .03)
            sector(q, "Hardware", a0 + .06, a1 - .08, 2.55, 2.95, z0 + .14, z1 - .14, 16, o, .03, k + i, .06)
            for zz in (z0 + .5, (z0 + z1) / 2, z1 - .5): sector(q, "Gold", a0 + .12, a1 - .12, 2.42, 2.6, zz - .06, zz + .06, 16, o, 0, 1, .03)
            for z, sg in ((z0, -1), (z1, 1)):
                sector(q, "Primary", a0 + .03, a1 - .03, R - .6, R + .1, z - .13 + sg * .04, z + .13 + sg * .04, 22, o, .02, k + i, .06)
                for u in (.1, .3, .5, .7, .9): a = a0 + (a1 - a0) * u; q.rivet(radial(a, R + .1, z + sg * .04, o), 0, 0, 0, .14, True)
            f = radial(am, R - .04, (z0 + z1) / 2, o); h = (z1 - z0) / 2 - .4; w = .68
            if (i + k) % 3 != 2: # an enamel shield with a sign
                q.slab("Gold", f, box(-w - .14, -h, w + .14, h, .28), .18, .05); q.slab("Secondary", f, box(-w, -h + .14, w, h - .14, .2), .25, .05); glyph(q, "Gold", lambda x, y, f=f: f @ Vector((x, y, .29)), rr, .65, h * 1.1, .08)
            else: gem(q, f, .36, .5); [q.slab("Gold", f @ Matrix.Translation((x, 0, 0)), box(-.07, -h, .07, h, .03), .14, .03) for x in (-.85, .85)]
            for u, sg in ((0, -1), (1, 1)): # the cut faces that looked into the light: gold lips and pins
                a = a0 if u == 0 else a1
                spun(q, "Gold", ER(a - sg * .02, R - .2, z0 + .15) - o, ER(a - sg * .02, R - .2, z1 - .15) - o, [(0, .08), (.03, .17), (.97, .17), (1, .08)], 8)
                for zz in (z0 + .55, z1 - .55): spun(q, "Detail", ER(a - sg * .08, 3.45, zz) - o, ER(a + sg * .09, 3.45, zz) - o, [(0, .26), (.6, .24), (1, .12)], 8)
    for i in range(6): # crumbs that came off
        q = b.node(f"crumb{i}", ((3.6 + rr.random()) * (1 if i % 2 else -1), rr.uniform(-2.6, 2.6), (-2.75, .9, 5.9)[i % 3] + rr.uniform(-.2, .2)), soft=0); rock(q, Matrix.Rotation(rr.random() * 6, 4, (1, 1, 0)), (0, 0, 0), (rr.uniform(.25, .42),) * 3, 5 + i, "Primary", 1)
    # ---- the head of the door: the pointed arch in four curved stones, broken at the crown, a keystone adrift above the light
    def arch(t, W, H): return (W * math.cos(t), 3.95 + H * math.sin(t) ** .85)
    for side in (1, -1):
        for j, (t0, t1, lift, away) in enumerate(((.03, .66, .1, .35), (.76, 1.32, .25, .12))):
            ts = [t0 + (t1 - t0) * k / 8 for k in range(9)]
            pts = [(side * arch(t, 5.0, 2.85)[0], arch(t, 5.0, 2.85)[1]) for t in ts] + [(side * arch(t, 3.25, 1.65)[0], arch(t, 3.25, 1.65)[1]) for t in ts[::-1]]
            if side < 0: pts = pts[::-1]
            cx = sum(x for x, z in pts) / len(pts); cz = sum(z for x, z in pts) / len(pts)
            q = b.node(f"arch{j}_{0 if side > 0 else 1}", (cx + side * away, 0, cz + lift), soft=0); loc = [(x - cx, z - cz) for x, z in pts]
            def fc(y, sg): return face(V_(0, y, 0), V_(1, 0, 0), V_(0, 0, 1), V_(0, sg, 0))
            def both(ch, outline, y0, y1, bev):
                n = inset(outline, bev); q.loft(ch, FLAT, [[(v.x, y0, v.y) for v in n], [(x, y0 + bev, z) for x, z in outline], [(x, y1 - bev, z) for x, z in outline], [(v.x, y1, v.y) for v in n]])
            both("Primary", loc, -1.7, 1.7, .2)
            both("Ivory", [(v.x, v.y) for v in inset(loc, .28)], -1.85, 1.85, .08)
            for sg in (1, -1):
                for off_, ch, r_ in ((0, "Gold", .16), (9, "Gold", .12)):
                    pipe(q, ch, [V_(x, sg * 1.82, z) for x, z in loc[off_:off_ + 9]], r_, 8, 1)
                mid = ((loc[4][0] + loc[13][0]) / 2, (loc[4][1] + loc[13][1]) / 2)
                q.slab("Secondary", face(V_(mid[0], sg * 1.83, mid[1]), V_(-sg, 0, 0), V_(0, 0, 1), V_(0, sg, 0)), [(0, -.55), (.4, 0), (0, .55), (-.4, 0)], .24, .08)
                for k in (1, 7, 10, 16): x, z = loc[k]; q.bolt(face(V_(x * .86, sg * 1.82, z * .86), V_(-sg, 0, 0), V_(0, 0, 1), V_(0, sg, 0)), 0, 0, 0, .15)
    k_ = b.node("key", (0, 0, 6.35), soft=0)
    for sg in (1, -1):
        f = face(V_(0, sg * 1.05, 0), V_(-sg, 0, 0), V_(0, 0, 1), V_(0, sg, 0)); gem(k_, f, .42, .5)
    k_.slab("Gold", face(V_(0, -1.0, 0), V_(1, 0, 0), V_(0, 0, 1), V_(0, 1, 0)), [(-.45, -.65), (.45, -.65), (.85, .45), (0, .7), (-.85, .45)], 2.0, .14)
    # ---- gold rings that turn around the light
    for k, (R, z, tilt, az) in enumerate(((6.6, -3.9, .14, .4), (6.25, 4.3, -.18, 2.0))):
        q = b.node(f"ring{k}", (0, 0, z), soft=0); o = V_(0, 0, z)
        for i in range(3):
            a0 = az + TAU * i / 3; a1 = a0 + TAU / 3 - .16
            sector(q, "Gold", a0, a1, R - .24, R + .08, z - .14, z + .14, 22, o, 0, 1, .09); sector(q, "Secondary", a0 + .2, a1 - .2, R + .06, R + .2, z - .09, z + .09, 18, o, 0, 1, .03)
            sector(q, "Detail", a0 + .05, a1 - .05, R - .46, R - .3, z - .09, z + .09, 16, o, 0, 1, .03)
            for u in (.07, .93): a = a0 + (a1 - a0) * u; f = radial(a, R - .12, z, o); q.slab("Ivory", f, box(-.34, -.34, .34, .34, .14), .46, .08); gem(q, f @ Matrix.Translation((0, 0, .46)), .14, .2)
            for u in (.5,): a = a0 + (a1 - a0) * u; spun(q, "Gold", ER(a, R - .12, z + .16) - o, ER(a, R - .12, z + .46) - o, [(0, .14), (.5, .18), (1, .07)], 8); spun(q, "Gold", ER(a, R - .12, z - .16) - o, ER(a, R - .12, z - .46) - o, [(0, .14), (.5, .18), (1, .07)], 8)
            a = a1 + .08; q.ball("Gold", ER(a, R - .12, z) - o, .3, 10)
    b.spots["drums"] = drums
    for n_ in b.nodes: n_[1].bevel = 0
    b.shine = dict(Primary=(.02, .6), Ivory=(.02, .62), Secondary=(.1, .3), Accent=(.95, .24), Gold=(.92, .34), Detail=(.85, .36), Hardware=(.7, .42))


    return b
