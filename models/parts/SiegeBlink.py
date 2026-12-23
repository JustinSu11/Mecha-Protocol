"""SiegeBlink, "SallyPort". Siege blink, "Sally Port". The hidden side gate of a fortress: an iron-bound tunnel mouth, a portcullis half raised, the winch that holds it. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#414554", Secondary="#77706b", Accent="#c99a3e", Hardware="#18171b", Detail="#77777f", Copper="#6e4424", Red="#9c2a1c", Gold="#e2b24a", Ivory="#d8cfb8", Rock="#22232b")
MESHES = {
    "Hardware.Slide": [("gate", ("Hardware", "Detail", "Gold", "Accent"))],
    "Primary": [("*", ("Primary", "Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd294"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def sheet(b, rows, back):
    """Faces of light between rings of points, each ring inside the one before it. It is a thin shell, with its far side `back`
    from each point, so that the near side looks at the viewer. It is a node of its own, which nothing gets trimmed from."""
    q = b.node("hole", (0, 0, 0), None, 0)
    q.trim_hidden = lambda: 0
    bm = q.mesh["Glow"]
    made = [[bm.verts.new(v) for v in row] for row in rows]
    made += [[bm.verts.new(v + back(v)) for v in row] for row in reversed(rows)]
    for one, two in zip(made, made[1:] + made[:1]):
        n = len(one)
        for i in range(n):
            bm.faces.new((one[i], one[(i + 1) % n], two[(i + 1) % n], two[i]))


def passage(point, _facing):
    """A vaulted passage of stone with a floor of slabs, ribs and light from torches that gets brighter the further it goes."""
    z = point.z + .3
    r = Vector((point.x, z)).length
    if abs(point.y) > 2.8 or r > 3.47:
        return 1.0
    deep = min(1, max(0, (2.75 - abs(point.y)) / 2.6))
    if deep > .9:
        return (1.0, .92, .62)
    floor = z < -r * .6 and point.z < -1.4
    along = deep * 7
    across = point.x * 1.6 if floor else math.atan2(point.x, z) * 4.5
    row = int(along)
    gap = along % 1 < .22 or (across + row * .5) % 1 < .13
    rib = not floor and row % 3 == 2
    tone = .85 + .4 * noise.noise(Vector((row * 2.3, int(across + row * .5) * 1.9, .4)))
    light = .1 + .7 * deep ** 1.3 + .28 * max(0, math.cos(deep * 14)) ** 4
    dim = (.3 if gap else 1) * (.35 if rib else 1) * tone * light
    base = (.75, .66, .52) if floor else (.95, .8, .6)
    return tuple(min(1, c * dim) for c in base)


SHADES = {"Glow": passage}


def build():
    b = Remake("SiegeBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V_ = lambda x, y, z: Vector((x, y, z)); ZC = -.3
    def plate(q, ch, o, y0, y1, c=.16):
        if sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) < 0: o = o[::-1]
        n = inset(o, c); q.loft(ch, FLAT, [[(v.x, y0, v.y) for v in n], [(x, y0 + c, z) for x, z in o], [(x, y1 - c, z) for x, z in o], [(v.x, y1, v.y) for v in n]])
    FR = lambda x, z, y, s=1: frame((x, y, z), (-s, 0, 0), (0, 0, 1))
    C2 = lambda a, r: (math.cos(a) * r, ZC + math.sin(a) * r)
    def sector(q, ch, r0, r1, a0, a1, y0, y1, c=.14, n=4):
        plate(q, ch, [C2(a0 + (a1 - a0) * i / n, r1) for i in range(n + 1)] + [C2(a1 - (a1 - a0) * i / n, r0) for i in range(n + 1)], y0, y1, c)
    def stud(q, x, z, y, r=.22, s=1, ch="Detail"): spun(q, ch, (x, y - s * .05, z), (x, y + s * r * 1.1, z), [(0, r * 1.25), (.3, r * 1.15), (.35, r), (.75, r * .7), (1, r * .1)], 10)
    rr = random.Random(4)
    # behind each mouth a passage runs down, painted with torchlight: it gets narrow and bright, so it looks deep
    for s in (1, -1):
        rows = []
        for i in range(31):
            t = i / 30
            y, r = s * (2.75 - 2.6 * t ** .8), 3.44 - 2.3 * t ** .9
            turn = [TAU * j / 64 * -s for j in range(64)]
            rows.append([Vector((math.cos(a) * r, y, max(ZC + math.sin(a) * r, ZC - r * .66))) for a in turn])
        rows.append([Vector((v.x * .05, s * .12, ZC + (v.z - ZC) * .05)) for v in rows[-1]])
        sheet(b, rows, lambda v: Vector((v.x, 0, v.z - ZC)).normalized() * .06 - Vector((0, s * .05, 0)))
    # the foot
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.4), [(0, 5.4), (.3, 5.8), (1, 5.4)], 8)
    for i in range(8): a = TAU * i / 8 + TAU / 16; p.bolt(frame((math.cos(a) * 5.1, math.sin(a) * 5.1, -6.4), X, Y), 0, 0, 0, .3)
    # the plinth: courses of squared stone, laid with gaps
    for row, (z0, z1, hx, hy) in enumerate(((-6.45, -5.55, 6.3, 3.9), (-5.5, -4.75, 5.9, 3.6))):
        x = -hx; k = 0
        while x < hx - .1:
            w = min(rr.uniform(1.5, 2.6), hx - x)
            if hx - x - w < .9: w = hx - x
            for sy in (1, -1): plate(p, "Secondary" if rr.random() < .3 else "Primary", [(x + .05, z0), (x + w - .05, z0), (x + w - .05, z1), (x + .05, z1)], min(sy * (hy - 1.2), sy * (hy + rr.uniform(-.1, .15))), max(sy * (hy - 1.2), sy * (hy + rr.uniform(-.1, .15))), .14)
            x += w; k += 1
        plate(p, "Rock", [(-hx + .2, z0), (hx - .2, z0), (hx - .2, z1), (-hx + .2, z1)], -hy + .3, hy - .3, .1)
    # the mouth: a ring of wedge stones, each cut on its own, a keystone with a boss on both faces
    N = 14
    for i in range(N):
        a0 = TAU * i / N - TAU / N / 2 + math.pi / 2; a1 = a0 + TAU / N - .025; key = i == 0; r1 = 6.15 if key else 5.75 + rr.uniform(-.12, .1); d = 3.25 if key else 2.9 + rr.uniform(-.1, .15)
        sector(p, "Secondary" if i % 2 == 0 else "Primary", 3.55, r1, a0, a1, -d, d, .2)
        for s in (1, -1):
            sector(p, "Rock", 4.45, r1 - .35, a0 + .07, a1 - .07, min(s * (d - .05), s * (d + .14)), max(s * (d - .05), s * (d + .14)), .08, 3)
            am = (a0 + a1) / 2; stud(p, *C2(am, 5.05), s * (d + .12), .24, s)
    sector(p, "Hardware", 3.4, 3.62, 0, TAU, -2.6, 2.6, .05, 48)
    # iron bands around the barrel of the gate, and the brass-studded rim of each mouth
    for y in (-1.9, 0, 1.9):
        sector(p, "Hardware", 5.45, 6.2, -.3, math.pi + .3, y - .32, y + .32, .09, 28)
        for i in range(11): a = -.25 + (math.pi + .5) * i / 10; x, z = C2(a, 6.2); spun(p, "Detail", (x, y, z), (x + math.cos(a) * .24, y, z + math.sin(a) * .24), [(0, .24), (.6, .18), (1, .04)], 8)
    for s in (1, -1):
        sector(p, "Hardware", 3.45, 4.25, 0, TAU, min(s * 2.9, s * 3.42), max(s * 2.9, s * 3.42), .12, 56); sector(p, "Accent", 3.55, 3.8, 0, TAU, min(s * 3.3, s * 3.62), max(s * 3.3, s * 3.62), .08, 56)
        for i in range(20): stud(p, *C2(TAU * i / 20, 4.03), s * 3.42, .19, s, "Gold")
        # the keystone carries a brass shield
        x, z = C2(math.pi / 2, 5.05); plate(p, "Accent", [(-.75, z + .65), (.75, z + .65), (.65, z - .25), (0, z - .8), (-.65, z - .25)], min(s * 3.2, s * 3.75), max(s * 3.2, s * 3.75), .1); plate(p, "Red", [(-.42, z + .38), (.42, z + .38), (.36, z - .15), (0, z - .46), (-.36, z - .15)], min(s * 3.7, s * 3.86), max(s * 3.7, s * 3.86), .05)
    # a buttress at each side with stepped stones, an iron strap and an arrow slit
    for sx in (1, -1):
        for j, (z0, z1, w) in enumerate(((-4.75, -3.0, 1.75), (-2.95, -1.3, 1.6))):
            x0, x1 = sx * 4.9, sx * (4.9 + w); plate(p, "Secondary" if (j + (sx > 0)) % 2 else "Primary", [(min(x0, x1), z0), (max(x0, x1), z0), (max(x0, x1), z1), (min(x0, x1), z1)], -2.5 + j * .1, 2.5 - j * .1, .22)
        x = sx * 5.55
        plate(p, "Hardware", [(min(x - .45, x + .45), -4.9), (x + .45, -4.9), (x + .45, -1.4), (x - .45, -1.4)], -2.75, 2.75, .12)
        for z in (-4.4, -3.2, -2.0):
            for s in (1, -1): stud(p, x, z, s * 2.75, .2, s)
        plate(p, "Accent", [(x - .75, -1.3), (x + .75, -1.3), (x + .75, -.85), (x - .75, -.85)], -2.4, 2.4, .12); spun(p, "Hardware", (x, 0, -.9), (x, 0, -.1), [(0, 1.0), (.4, .7), (1, .45)], 8)
        g_ = b.node(f"slit{sx}", (sx * 6.68, 0, -3.0), None, 0); g_.slab("Glow", frame((0, -.13, -.65), Y, Z) if sx > 0 else frame((0, .13, -.65), (0, -1, 0), Z), box(0, 0, .26, 1.3, .08), .08, .02)
        for y in (-.45, .45): plate(p, "Hardware", [(min(sx * 6.55, sx * 6.9), -3.6), (max(sx * 6.55, sx * 6.9), -3.6), (max(sx * 6.55, sx * 6.9), -2.0), (min(sx * 6.55, sx * 6.9), -2.0)], y - .17, y + .17, .07)
    # the guides of the portcullis
    for sx in (1, -1):
        x = sx * 3.75
        plate(p, "Hardware", [(x - .35, -4.7), (x + .35, -4.7), (x + .35, 1.5), (x, 1.9), (x - .35, 1.5)], 3.35, 4.7, .1)
        for z in (-4.2, -2.6, -1.0, .6): stud(p, x, z, 4.7, .2, 1)
        plate(p, "Accent", [(x - .55, -4.95), (x + .55, -4.95), (x + .55, -4.4), (x - .55, -4.4)], 3.2, 4.95, .12)
    # the portcullis itself: iron-shod bars with spikes, half raised
    g = b.node("gate", (0, 0, 0), None, .03)
    top = lambda x: ZC + math.sqrt(max(0, 4.35 ** 2 - x * x))
    for i in range(7):
        x = -3.0 + i * 1.0; zb = .45
        spun(g, "Hardware", (x, 4.05, zb), (x, 4.05, top(x)), [(0, .25), (1, .25)], 10); spun(g, "Detail", (x, 4.05, zb + .05), (x, 4.05, zb - .9), [(0, .3), (.15, .35), (1, .02)], 8)
    for z in (.9, 2.2, 3.35):
        hw = min(3.3, math.sqrt(max(0, 4.35 ** 2 - (z - ZC) ** 2)))
        plate(g, "Hardware", [(-hw, z - .19), (hw, z - .19), (hw, z + .19), (-hw, z + .19)], 3.95, 4.45, .07)
        for i in range(7):
            if abs(-3.0 + i) < hw - .1: stud(g, -3.0 + i, z, 4.45, .17, 1, "Gold" if z == .9 else "Detail")
    sector(g, "Hardware", 4.2, 4.75, .12, math.pi - .12, 3.95, 4.5, .1, 24); sector(g, "Accent", 4.4, 4.55, .2, math.pi - .2, 4.45, 4.62, .04, 24)
    for i in range(9): stud(g, *C2(.3 + (math.pi - .6) * i / 8, 4.48), 4.6, .15, 1, "Gold")
    for x in (-2.2, 2.2): g.loop("Accent", [V_(x + math.cos(TAU * j / 14) * .34, 4.35, top(x) + .6 + math.sin(TAU * j / 14) * .34) for j in range(14)], .12, 8)
    # the winch above: two cheeks, an axle with two drums of chain, a great toothed wheel at each end and a ratchet
    for sx in (1, -1):
        x = sx * 3.75; plate(p, "Primary", [(x - .45, 3.5), (x + .45, 3.5), (x + .45, 6.0), (x, 6.5), (x - .45, 6.0)], .9, 3.4, .14); plate(p, "Accent", [(x - .55, 3.7), (x + .55, 3.7), (x + .55, 4.05), (x - .55, 4.05)], .75, 3.55, .08)
        spun(p, "Accent", (x - .6 * 1, 2.4, 5.7), (x + .6, 2.4, 5.7), [(0, .5), (.1, .72), (.9, .72), (1, .5)], 20)
    ax = b.node("axle", (0, 2.4, 5.7), None, .03)
    spun(ax, "Detail", (-5.6, 0, 0), (5.6, 0, 0), [(0, .28), (1, .28)], 14)
    for sx in (1, -1):
        spun(ax, "Copper", (sx * 1.3, 0, 0), (sx * 3.1, 0, 0), [(0, .68), (1, .68)], 24)
        for x in (1.3, 3.1): spun(ax, "Hardware", (sx * (x - .12), 0, 0), (sx * (x + .12), 0, 0), [(0, .95), (1, .95)], 24)
        for k in range(8): x = sx * (1.52 + k * .2); ax.loop("Hardware" if k % 2 else "Detail", [V_(x, math.cos(TAU * j / 20) * .76, math.sin(TAU * j / 20) * .76) for j in range(20)], .1, 6)
    def gear(q, x, r, th=.55, n=16):
        o = []
        for i in range(n):
            a = TAU * i / n; w = TAU / n
            for u, rad in ((0, r - .3), (.18, r), (.48, r), (.66, r - .3)): o.append((math.cos(a + w * u) * rad, math.sin(a + w * u) * rad))
        f = frame((x - th / 2, 0, 0), Y, Z); q.band("Hardware", f, o, 0, .55, 0, th)
        for i in range(5): a = TAU * i / 5; q.slab("Accent", frame((x - th * .3, 0, 0), Y, Z) @ Matrix.Rotation(a, 4, "Z"), box(0, -.14, r - .65, .14, .05), th * .6, .05)
        spun(q, "Accent", (x - th * .7, 0, 0), (x + th * .7, 0, 0), [(0, .35), (.2, .6), (.8, .6), (1, .35)], 16); q.loop("Gold", [V_(x, math.cos(TAU * j / 32) * (r - .62), math.sin(TAU * j / 32) * (r - .62)) for j in range(32)], .14, 6)
    for sx, nm in ((1, "gearR"), (-1, "gearL")):
        q = b.node(nm, (sx * 4.75, 2.4, 5.7), None, .02); gear(q, 0, 1.55)
        q2 = b.node(nm + "s", (sx * 5.25, 1.0, 3.9), None, .02); gear(q2, 0, 1.05, .45, 11)
        plate(p, "Hardware", [(min(sx * 4.5, sx * 5.0), 2.3), (max(sx * 4.5, sx * 5.0), 2.3), (max(sx * 4.5, sx * 5.0), 4.2), (min(sx * 4.5, sx * 5.0), 4.2)], .6, 1.4, .1)
    # the chains from the drums to the gate, and behind the drums down to the counterweights
    def chain(q, a, c, link=.62, r=.085, ch="Detail"):
        a, c = Vector(a), Vector(c); u = (c - a).normalized(); n = max(1, int((c - a).length / (link * .72))); s = u.orthogonal().normalized(); t = u.cross(s)
        for i in range(n):
            m = a.lerp(c, (i + .5) / n); w = s if i % 2 else t
            q.loop(ch, [m + u * math.cos(TAU * j / 10) * link * .5 + w * math.sin(TAU * j / 10) * link * .27 for j in range(10)], r, 6)
    for sx in (1, -1):
        chain(p, (sx * 2.2, 3.2, 5.8), (sx * 2.2, 4.35, 4.3))
        chain(p, (sx * 2.9, 1.6, 5.6), (sx * 2.9, -3.9, 5.1)); chain(p, (sx * 2.9, -4.25, 4.8), (sx * 2.9, -4.25, 4.2))
        spun(p, "Accent", (sx * 2.6, -3.9, 4.9), (sx * 3.2, -3.9, 4.9), [(0, .4), (.2, .55), (.8, .55), (1, .4)], 16); plate(p, "Hardware", [(sx * 2.9 - .55, 4.6), (sx * 2.9 + .55, 4.6), (sx * 2.9 + .55, 5.2), (sx * 2.9 - .55, 5.2)], -3.9, -2.4, .1)
        w = b.node(f"weight{sx}", (sx * 2.9, -4.25, 3.75), None, .03); spun(w, "Rock", (0, 0, -.6), (0, 0, .6), [(0, .4), (.15, .62), (.85, .52), (1, .3)], 8)
        for z in (-.35, .15): spun(w, "Hardware", (0, 0, z), (0, 0, z + .22), ring(.45, .68, .22, .05), 16)
    # merlons stand out from the top of the ring, front and back of the winch
    for x in (-1.25, 0, 1.25):
        plate(p, "Secondary", [(x - .5, 5.1), (x + .5, 5.1), (x + .5, 6.35), (x + .2, 6.35), (x, 6.1), (x - .2, 6.35), (x - .5, 6.35)], -1.9, -.3, .12); plate(p, "Hardware", [(x - .58, 5.6), (x + .58, 5.6), (x + .58, 5.85), (x - .58, 5.85)], -2.0, -.2, .05)
    # the far mouth stands open: two plank doors on iron strap hinges
    for sx in (1, -1):
        hinge = V_(sx * 3.95, -3.55, 0); d = V_(sx * .90, -.436, 0); n = V_(-sx * .436, -.90, 0)
        at = lambda x, z, off: hinge + d * x + n * off + V_(0, 0, -4.7 + z)
        def board(ch, o, off0, off1): p.loft(ch, FLAT, [[tuple(at(x, z, off)) for x, z in o] for off in (off0, off1)])
        for k in range(3):
            x0 = .05 + k * .76; board("Copper", [(x0, 0), (x0 + .7, 0), (x0 + .7, 6.6 - k * .8), (x0 + .35, 6.95 - k * .8), (x0, 7.1 - k * .8)], -.2, .2)
        for z in (.7, 2.6, 4.5):
            for off0, off1 in ((.2, .34), (-.34, -.2)):
                board("Hardware", [(-.1, z - .27), (1.7, z - .2), (2.2, z), (1.7, z + .2), (-.1, z + .27)], off0, off1)
                for x in (.35, 1.0, 1.65): m = at(x, z, off1 if off1 > 0 else off0); u = n if off1 > 0 else -n; spun(p, "Detail", m - u * .03, m + u * .16, [(0, .17), (.4, .15), (1, .02)], 8)
            spun(p, "Accent", hinge + V_(0, 0, -5.05 + z), hinge + V_(0, 0, -4.35 + z), [(0, .24), (.2, .34), (.8, .34), (1, .24)], 12)
        p.loop("Gold", [at(1.85 + math.cos(TAU * j / 16) * .36, 3.55 + math.sin(TAU * j / 16) * .36, .33) for j in range(16)], .1, 8)
    # torches in iron baskets at both mouths
    for sx in (1, -1):
        for sy, y in ((1, 4.55), (-1, -3.7)):
            if sy < 0: continue
            x = sx * 5.45
            pipe(p, "Hardware", [V_(x, 2.6, -1.6), V_(x, 3.9, -1.2), V_(x, y, -.3), V_(x, y, .5)], .2, 8, 5); plate(p, "Accent", [(x - .5, -2.3), (x + .5, -2.3), (x + .35, -.9), (x - .35, -.9)], 2.4, 2.9, .1)
            spun(p, "Accent", (x, y, .3), (x, y, .8), [(0, .3), (.3, .55), (1, .65)], 12)
            for i in range(8): a = TAU * i / 8; pipe(p, "Hardware", [V_(x + math.cos(a) * .55, y + math.sin(a) * .55, .7), V_(x + math.cos(a) * .82, y + math.sin(a) * .82, 1.35), V_(x + math.cos(a) * .7, y + math.sin(a) * .7, 1.85)], .09, 6, 4)
            p.loop("Hardware", [V_(x + math.cos(TAU * j / 20) * .83, y + math.sin(TAU * j / 20) * .83, 1.35) for j in range(20)], .1, 6)
            g_ = b.node(f"coal{sx}", (x, y, 1.0), None, 0); spun(g_, "Glow", (0, 0, -.1), (0, 0, .35), [(0, .5), (.6, .45), (1, .15)], 8)
    # the fortress flies its colors on both flanks
    for sx in (1, -1):
        pipe(p, "Accent", [V_(sx * 6.75, -2.2, .1), V_(sx * 6.75, 2.2, .1)], .16, 8, 1)
        for y in (-2.2, 2.2): spun(p, "Gold", (sx * 6.75, y, .1), (sx * 6.75, y * 1.2, .1), [(0, .24), (.5, .34), (1, .05)], 10)
        for y in (-1.5, 1.5): p.bent("Hardware", [V_(sx * 5.4, y, 1.3), V_(sx * 6.5, y, .9), V_(sx * 6.75, y, .15)], [.3] * 3, .14, Y, .03)
        q = b.node(f"flag{sx}", (sx * 6.82, 0, .05), None, .02); x = .0
        q.loft("Red", FLAT, [[(x + sx * off, y, z) for y, z in ((-1.7, 0), (1.7, 0), (1.7, -2.3), (0, -1.75), (-1.7, -2.3))] for off in (-.06, .08)])
        for y in (-1.45, 1.45): q.loft("Gold", FLAT, [[(sx * off, y + w, z) for w, z in ((-.12, -.05), (.12, -.05), (.12, -2.15), (-.12, -2.15))] for off in (.06, .14)])
        q.loft("Gold", FLAT, [[(sx * off, y, z) for y, z in ((0, -.2), (.6, -.8), (0, -1.45), (-.6, -.8))] for off in (.06, .18)])
        q.loft("Hardware", FLAT, [[(sx * off, y, z) for y, z in ((0, -.5), (.3, -.82), (0, -1.15), (-.3, -.82))] for off in (.16, .24)])
    # iron hatches, rivet rows and drain spouts on the back of the vault, so the flanks are busy too
    for sx in (1, -1):
        for y in (-2.45, -.95, .95, 2.45):
            for k, ang in enumerate((.12, .5, .88)):
                a = ang if sx > 0 else math.pi - ang; e = V_(math.cos(a), 0, math.sin(a)); t = V_(-math.sin(a), 0, math.cos(a)); o = V_(0, y, ZC) + e * (5.62 if abs(y) > 2 else 5.72)
                f = face(o, t, Y, e); hw, hh = (.62, .28) if abs(y) > 2 else (.66, .5)
                p.slab("Hardware", f, box(-hw, -hh, hw, hh, .14), .26, .07)
                if abs(y) < 2: p.slab("Accent" if k == 1 else "Detail", f @ Matrix.Translation((0, 0, .22)), box(-.34, -.26, .34, .26, .08), .14, .04)
                for u in (-hw + .15, hw - .15):
                    for v in (-hh + .13, hh - .13): p.rivet(f, u, v, .27, .1)
        for y in (-1.9, 0, 1.9):
            for i in range(9):
                a = -.1 + i * .17 if sx > 0 else math.pi + .1 - i * .17; e = V_(math.cos(a), 0, math.sin(a)); p.rivet(face(V_(0, y, ZC) + e * 6.2, (-math.sin(a), 0, math.cos(a)), Y, e), 0, 0, 0, .13)
    b.spots["torch"] = [[5.45, 4.55, 1.35], [-5.45, 4.55, 1.35]]; b.spots["zc"] = ZC
    b.shine = dict(Primary=(.15, .62), Secondary=(.12, .6), Accent=(.92, .3), Gold=(.95, .24), Detail=(.85, .34), Hardware=(.75, .38), Copper=(.05, .62), Red=(.3, .4), Rock=(.1, .72))
    chips(p, 14, 3, "Primary", .8); chips(p, 8, 5, "Secondary", .7)


    return b
