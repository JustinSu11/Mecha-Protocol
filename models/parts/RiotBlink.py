"""RiotBlink, "BreachStep". Riot blink, "Breach Step". A rescue spreader pries open a crack in space. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#c3151f", Secondary="#dfe0e4", Accent="#8d959f", Hardware="#141518", Detail="#c4c9d0", Rock="#8a8078", Gold="#f0b418", Red="#8d0f16", Ivory="#e8e6dc")
MESHES = {
    "Detail.LampA": [("shard*", ("Rock", "Secondary", "Hardware"))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock", "Secondary", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#aad6ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


# Half the width of the crack by height.
CRACK = ((-1, .05), (-.2, 1.1), (.8, 2.6), (2.2, 3.55), (3.6, 3.6), (5, 3.0), (6.2, 2.4), (7, 1.6), (7.9, .05))


def width(z):
    for (z0, w0), (z1, w1) in zip(CRACK, CRACK[1:]):
        if z <= z1:
            return w0 + (w1 - w0) * max(0, (z - z0) / (z1 - z0))
    return .05


def elsewhere(point, _facing):
    """Through the crack: deep blue, walls of ragged light one behind the other, a white gate with a bolt in the middle and a
    white torn edge. Lamps glow evenly."""
    if abs(point.y) > .2 or not -1.1 < point.z < 8 or abs(point.x) > 4.3:
        return 1.0
    x, z = point.x, point.z
    edge = abs(x) / max(.3, width(z) * .92)
    r = Vector((x, (z - 3.2) * .6)).length
    ragged = r + noise.noise(Vector((x * .9, z * .9, .3))) * .9
    color = [.02, .07, .32]
    ring = max(0, 1 - abs((ragged % 1.25) - .6) / .28)
    color = [c + ring * v for c, v in zip(color, (.03, .22, .5))]
    gate = max(0, 1 - Vector((x * 1.15, (z - 3.2) * .5)).length / 1.9)
    color = [c + gate * v for c, v in zip(color, (.32, .72, 1.0))]
    bolt = abs(x - .8 * noise.noise(Vector((z * 1.1, 7, 0))) - .3 * noise.noise(Vector((z * 3.3, 2, 0))))
    glint = max(0, 1 - bolt / .55) * max(0, 1 - abs(z - 3.4) / 4.2)
    rim = max(0, (edge - .72) / .28)
    color = [c + glint * v + rim * w for c, v, w in zip(color, (.8, 1, 1), (.55, .85, 1))]
    return tuple(min(1, c) for c in color)


SHADES = {"Glow": elsewhere}


def build():
    b = Remake("RiotBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    def plate(q, ch, o, y0, y1, c=.16): # a plate drawn in x and z
        if sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) < 0: o = o[::-1]
        n = inset(o, c); q.loft(ch, FLAT, [[(v.x, y0, v.y) for v in n], [(x, y0 + c, z) for x, z in o], [(x, y1 - c, z) for x, z in o], [(v.x, y1, v.y) for v in n]])
    FR = lambda x, z, y, s=1: frame((x, y, z), (-s, 0, 0), (0, 0, 1)) # a face that looks to +y (s=1) or -y (s=-1)
    V_ = lambda x, y, z: Vector((x, y, z))
    # the crack in space: a torn window into a blue elsewhere, seen from both sides
    for side in (1, -1):
        rows = []
        for i in range(45):
            z = -1.0 + 7.95 * i / 44
            wl = width(z) * (.8 + .3 * noise.noise(Vector((z * 1.7, 3.0, 0))))
            wr = width(z) * (.8 + .3 * noise.noise(Vector((z * 1.7, 17.0, 0))))
            rows.append([Vector((-wl + (wl + wr) * j / 22, -.06 * side, z)) for j in range(23)])
        bm = p.mesh["Glow"]
        made = [[bm.verts.new(v) for v in row] for row in rows]
        for low, high in zip(made, made[1:]):
            for j in range(22):
                quad = (low[j], low[j + 1], high[j + 1], high[j])
                bm.faces.new(quad if side > 0 else quad[::-1])
    # the foot
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.35), [(0, 5.2), (.3, 5.5), (1, 5.2)], 8); spun(p, "Accent", (0, 0, -6.4), (0, 0, -6.0), [(0, 4.4), (.6, 4.4), (1, 4.0)], 8)
    for i in range(8): a = TAU * i / 8 + TAU / 16; p.bolt(frame((math.cos(a) * 4.75, math.sin(a) * 4.75, -6.35), X, Y), 0, 0, 0, .3)
    # the ram cylinder: red barrel, steel caps, tie rods, a striped band
    spun(p, "Hardware", (0, 0, -6.1), (0, 0, -5.4), ring(0, 3.2, .7, .2), 32); spun(p, "Primary", (0, 0, -5.45), (0, 0, -3.3), [(0, 2.7), (1, 2.7)], 32)
    for z in (-5.3, -4.95, -4.6): spun(p, "Red", (0, 0, z), (0, 0, z + .16), ring(2.6, 2.95, .16, .04), 32)
    spun(p, "Accent", (0, 0, -3.45), (0, 0, -2.7), [(0, 2.8), (.2, 3.1), (.8, 3.1), (1, 2.6)], 32); spun(p, "Detail", (0, 0, -2.75), (0, 0, -1.7), [(0, .9), (1, .9)], 20)
    for i in range(10): a = TAU * i / 10 + .2; p.bolt(face(V_(math.cos(a) * 3.08, math.sin(a) * 3.08, -3.08), (-math.sin(a), math.cos(a), 0), Z, (math.cos(a), math.sin(a), 0)), 0, 0, 0, .2)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e = V_(math.cos(a), math.sin(a), 0); spun(p, "Detail", e * 3.15 + V_(0, 0, -5.9), e * 3.15 + V_(0, 0, -3.0), [(0, .22), (1, .22)], 10)
        for z in (-5.9, -3.15): spun(p, "Hardware", e * 3.15 + V_(0, 0, z), e * 3.15 + V_(0, 0, z + .42), [(0, .42), (1, .38)], 6)
    # the crosshead on the rod, and two links down to the tails of the jaws
    plate(p, "Hardware", [(-1.3, -2.35), (1.3, -2.35), (1.3, -1.6), (.7, -1.15), (-.7, -1.15), (-1.3, -1.6)], -1.15, 1.15)
    for s in (1, -1):
        plate(p, "Accent", [(s * .5, -2.3), (s * 1.0, -2.55), (s * 2.0, -2.9), (s * 1.85, -2.2), (s * .8, -1.6)], -1.3, -.85, .08); plate(p, "Accent", [(s * .5, -2.3), (s * 1.0, -2.55), (s * 2.0, -2.9), (s * 1.85, -2.2), (s * .8, -1.6)], .85, 1.3, .08)
        spun(p, "Detail", (s * .85, -1.45, -2.0), (s * .85, 1.45, -2.0), [(0, .28), (.1, .4), (.9, .4), (1, .28)], 12)
    # the two side plates that carry the pivot pins
    for s in (1, -1):
        o = [(-2.9, -3.0), (2.9, -3.0), (3.55, -2.0), (3.3, -.55), (2.2, -.1), (.9, -.75), (-.9, -.75), (-2.2, -.1), (-3.3, -.55), (-3.55, -2.0)]
        plate(p, "Primary", o, s * 1.75 - .28, s * 1.75 + .28); plate(p, "Hardware", [(-2.3, -2.75), (2.3, -2.75), (2.7, -2.1), (1.6, -1.55), (-1.6, -1.55), (-2.7, -2.1)], s * 2.1 - .1, s * 2.1 + .1, .06)
        for x in (-2.2, 2.2):
            spun(p, "Accent", (x, s * 1.95, -1.4), (x, s * 2.45, -1.4), [(0, 1.0), (.55, 1.0), (.75, .82), (1, .82)], 24); spun(p, "Detail", (x, s * 2.4, -1.4), (x, s * 2.8, -1.4), [(0, .55), (.7, .55), (1, .4)], 6)
            boltring(p, V_(x, s * 2.45, -1.4), V_(1, 0, 0), V_(0, 0, s), .68, 6, .13) if False else [p.bolt(FR(x + math.cos(TAU * i / 6) * .72, -1.4 + math.sin(TAU * i / 6) * .72, s * 2.45, s), 0, 0, 0, .11) for i in range(6)]
        stripes(p, FR(0, -2.45, s * 2.2, s), 2.6, .5, 6)
    # the two jaws, each a node that turns about its pin
    for s, nm in ((1, "jawR"), (-1, "jawL")):
        piv = V_(s * 2.2, 0, -1.4); q = b.node(nm, tuple(piv), None, .05)
        P = lambda pts: [(s * x - piv.x, z - piv.z) for x, z in pts]; L = lambda x, y, z: V_(s * x, y, z) - piv
        core = [(1.55, -3.2), (3.0, -2.9), (4.6, -1.2), (6.0, 1.2), (6.25, 3.0), (5.5, 5.0), (4.25, 6.9), (3.45, 7.0), (2.8, 6.6), (3.15, 5.9), (3.7, 4.7), (4.1, 3.0), (3.75, 1.4), (2.7, .1), (1.45, -.75), (1.0, -2.2)]
        plate(q, "Hardware", P(core), -.85, .85, .2)
        for y in (1, -1):
            plate(q, "Primary", P([(2.3, -2.3), (4.35, -.85), (5.7, 1.35), (5.9, 2.9), (5.3, 4.55), (4.4, 4.6), (4.65, 2.9), (4.3, 1.5), (3.0, -.1), (1.9, -.8)]), y * 1.1 - .28, y * 1.1 + .28, .14)
            plate(q, "Secondary", P([(4.45, .2), (5.3, 1.5), (5.45, 2.9), (5.0, 4.1), (4.85, 2.9), (4.55, 1.6), (3.95, .65)]), y * 1.42 - .08, y * 1.42 + .08, .05)
            plate(q, "Accent", P([(5.2, 4.85), (4.2, 6.5), (3.5, 6.85), (3.2, 6.55), (3.6, 5.7), (4.15, 4.9)]), y * .98 - .2, y * .98 + .2, .1)
            for x, z in ((2.55, -1.55), (3.7, -.55), (4.85, .95), (5.55, 2.35), (5.45, 3.85), (4.7, 4.4), (4.4, 5.5), (3.85, 6.35)):
                yy = y * (1.38 if z < 4.6 else 1.18); q.bolt(FR(0, 0, 0, y) @ Matrix.Translation((-(s * x - piv.x) * y, z - piv.z, yy * y)), 0, 0, 0, .17)
        spun(q, "Detail", L(2.2, -1.55, -1.4), L(2.2, 1.55, -1.4), [(0, .5), (1, .5)], 16)
        for x, z, w in ((5.95, 3.55, 1.0), (5.65, 4.4, 1.0), (5.3, 5.15, .9), (4.9, 5.8, .9), (4.45, 6.45, .85)): # teeth on the outside of the tip
            n = Vector((.83, 0, .55)); t = Vector((-.55, 0, .83)); o = V_(x - .12, 0, z)
            for y in (-.55, .55): q.loft("Detail", FLAT, [[tuple(L(*(o + t * u + Vector((0, y + v, 0))))) for u, v in ((-.34, -.4), (.34, -.4), (.34, .4), (-.34, .4))], [tuple(L(*(o + n * .55 + t * u + Vector((0, y + v, 0))))) for u, v in ((.05, -.28), (.24, -.28), (.24, .28), (.05, .28))]])
        for x, z in ((2.95, 6.4), (3.25, 5.75), (3.6, 5.05), (3.95, 4.15), (4.1, 3.2), (3.95, 2.2)): # and small ones inside, where they grip
            q.loft("Detail", FLAT, [[tuple(L(x + .1, y, z + u)) for u, y in ((-.3, -.7), (.3, -.7), (.3, .7), (-.3, .7))], [tuple(L(x - .38, y, z + u)) for u, y in ((.0, -.55), (.14, -.55), (.14, .55), (.0, .55))]])
        pipe(q, "Hardware", [L(3.0, 0, -2.6), L(4.9, 0, -.5), L(6.35, 0, 1.6), L(6.4, 0, 3.4)], .2, 8)
        for x, z in ((4.0, -1.6), (5.65, .5), (6.35, 2.4)): spun(q, "Gold", L(x - .2, 0, z - .22), L(x + .2, 0, z + .22), [(0, .34), (1, .34)], 10)
    # hydraulic lines: from a manifold at the foot up into the cylinder head
    for s, ch, pts in ((1, "Red", [(1.9, 4.2, -5.6), (3.6, 5.2, -4.6), (3.9, 3.9, -2.9), (2.3, 2.6, -3.0)]), (-1, "Gold", [(-1.9, 4.2, -5.6), (-3.7, 5.0, -4.2), (-3.6, 3.6, -2.5), (-2.0, 2.6, -2.95)])):
        braid(p, [V_(*v) for v in pts], .3, ch, "Hardware"); plate(p, "Accent", [(s * 1.3, -6.1), (s * 2.6, -6.1), (s * 2.6, -5.0), (s * 1.3, -5.0)], 3.3, 4.6)
    # front: the gauge and the rating plate
    spun(p, "Hardware", (0, 2.4, -4.35), (0, 3.2, -4.35), [(0, 1.25), (1, 1.15)], 24); gauge(p, FR(0, -4.35, 3.4), 1.15, "Gold")
    label(p, FR(0, -5.75, 3.35), 2.2, .7, "Ivory", 2, 5)
    # back: an accumulator bottle lies in two straps
    spun(p, "Secondary", (-4.0, -4.0, -4.6), (4.0, -4.0, -4.6), [(0, .6), (.04, 1.1), (.1, 1.35), (.9, 1.35), (.96, 1.1), (1, .6)], 28)
    for x in (-2.6, 2.6):
        spun(p, "Hardware", (x - .35, -4.0, -4.6), (x + .35, -4.0, -4.6), ring(1.3, 1.55, .7, .1), 28); p.slab("Hardware", frame((x - .35, -3.4, -6.0), Y, Z) if False else face(V_(x - .35, -3.3, -5.2), (0, 1, 0), Z, X), box(-.7, -.9, .7, .9, .2), .7, .1); p.bolt(FR(x, -4.6, -5.55, -1), 0, 0, 0, .22)
    for x in (-.9, 0, .9): spun(p, "Primary", (x - .22, -4.0, -4.6), (x + .22, -4.0, -4.6), ring(1.3, 1.42, .44, .05), 28)
    spun(p, "Gold", (4.0, -4.0, -4.6), (4.6, -4.0, -4.6), [(0, .5), (.5, .62), (1, .5)], 6); spun(p, "Red", (4.6, -4.0, -4.6), (5.0, -4.0, -4.6), [(0, .8), (.5, .9), (1, .7)], 12)
    braid(p, [V_(-4.0, -4.0, -4.6), V_(-5.0, -3.6, -3.6), V_(-4.0, -2.4, -2.6), V_(-2.4, -1.0, -3.0)], .26, "Red", "Hardware")
    # -x: the hand wheel of the release valve
    spun(p, "Accent", (-2.4, 0, -4.4), (-4.4, 0, -4.4), [(0, 1.0), (.3, 1.0), (.35, .55), (.7, .55), (.75, .8), (1, .8)], 16); w = b.node("wheel", (-5.0, 0, -4.4), None, .04)
    w.loop("Gold", [(0, math.cos(TAU * i / 24) * 1.75, math.sin(TAU * i / 24) * 1.75) for i in range(24)], .3, 10)
    for i in range(4): a = TAU * i / 4; pipe(w, "Accent", [V_(0, 0, 0), V_(.1, math.cos(a) * .9, math.sin(a) * .9), V_(0, math.cos(a) * 1.7, math.sin(a) * 1.7)], .2, 8)
    spun(w, "Hardware", (-.45, 0, 0), (.45, 0, 0), [(0, .45), (.3, .65), (1, .6)], 12); spun(w, "Red", (-.7, 0, 0), (-.4, 0, 0), [(0, .28), (1, .4)], 8)
    # +x: the carrying handle, a bent bar with a rubber grip
    pipe(p, "Accent", [V_(2.5, 0, -5.8), V_(5.0, 0, -5.9), V_(6.2, 0, -5.0), V_(6.2, 0, -3.3), V_(5.0, 0, -2.6), V_(2.7, 0, -2.9)], .34, 10, 6)
    spun(p, "Hardware", (6.2, 0, -5.0), (6.2, 0, -3.3), [(0, .42)] + [((k + .5) / 7, .55 if k % 2 else .48) for k in range(7)] + [(1, .42)], 12)
    for z in (-5.8, -2.9): spun(p, "Hardware", (2.4, 0, z), (3.3, 0, z), [(0, .6), (.5, .6), (1, .45)], 12)
    # pieces of the wall that was broken open hang at the rim
    rr = random.Random(11); spots = [(-4.4, 6.2, 1.3), (-1.2, 6.3, -1.6), (1.6, 6.5, 1.3), (-5.0, 4.4, -2.0), (4.9, 5.9, -1.5), (-2.2, 6.2, 2.3), (2.3, 5.6, -2.4), (1.4, 3.6, 2.6), (-1.9, 2.0, -2.5)]
    for i, (x, z, y) in enumerate(spots):
        q = b.node(f"shard{i}", (x, y, z), None, .02); k = rr.uniform(.65, 1.15) * (1 if i < 5 else .7); o = [(math.cos(TAU * j / 5 + rr.uniform(-.35, .35)) * k * rr.uniform(.6, 1.2), math.sin(TAU * j / 5 + rr.uniform(-.35, .35)) * k * rr.uniform(.6, 1.2)) for j in range(5)]
        plate(q, "Rock", o, -.22, .22, .09); plate(q, "Rock", [(a * .55 + .1, c * .55) for a, c in o], .18, .36, .06); plate(q, "Secondary" if i % 3 == 0 else "Rock", [(a * .8, c * .5 - .1) for a, c in o], -.34, -.2, .04); pipe(q, "Hardware", [(0, 0, 0), (k * .7, 0, -k * .9), (k * 1.1, 0, -k * .8)], .07, 6, 3); plate(q, "Glow", [(a * 1.12, c * 1.12) for a, c in o], -.05, .03, .01)
    b.spots["shards"] = len(spots)
    # --- second pass: what makes it a working tool
    def riv(q, o, y, off=Vector((0, 0, 0)), r=.13, step=.62, d=.3): # a row of rivets just inside the edge of a plate
        if sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) < 0: o = o[::-1]
        q.rivets(FR(-off.x, -off.z, y - off.y, 1 if y > 0 else -1) if False else Matrix(((1, 0, 0, 0), (0, 0, 1 if y < 0 else -1, 0), (0, 1 if y < 0 else 1, 0, 0), (0, 0, 0, 1))), [], 0) if False else None
        v = inset(o, d)
        for i in range(len(v)):
            a, c = v[i], v[(i + 1) % len(v)]; n = max(1, int((c - a).length / step))
            for k in range(n):
                u = a.lerp(c, (k + .5) / n); at = Vector((u.x, y, u.y)) - off; s_ = 1 if y > 0 else -1
                spun(q, "Detail", at - Vector((0, s_ * .04, 0)), at + Vector((0, s_ * .17, 0)), [(0, r * 1.3), (.45, r * 1.2), (.5, r), (1, r * .5)], 10)
    for s in (1, -1):
        riv(p, [(-2.9, -3.0), (2.9, -3.0), (3.55, -2.0), (3.3, -.55), (2.2, -.1), (.9, -.75), (-.9, -.75), (-2.2, -.1), (-3.3, -.55), (-3.55, -2.0)], s * 2.03, d=.26)
        for q_, sx in ([n for n in b.nodes if n[0] == "jawR"][0][1], 1), ([n for n in b.nodes if n[0] == "jawL"][0][1], -1):
            piv = Vector((sx * 2.2, 0, -1.4))
            riv(q_, [(sx * x, z) for x, z in [(2.3, -2.3), (4.35, -.85), (5.7, 1.35), (5.9, 2.9), (5.3, 4.55), (4.4, 4.6), (4.65, 2.9), (4.3, 1.5), (3.0, -.1), (1.9, -.8)]], s * 1.38, piv, .11, .55, .2)
    # a hose climbs the back of each jaw to a small work lamp at the elbow, which looks into the crack
    for s, nm in ((1, "jawR"), (-1, "jawL")):
        q = [n for n in b.nodes if n[0] == nm][0][1]; piv = Vector((s * 2.2, 0, -1.4)); L = lambda x, y, z: Vector((s * x, y, z)) - piv
        for y in (-.5, .5):
            braid(q, [L(2.3, y * 1.4, -2.9), L(4.6, y, -2.0), L(6.3, y, .6), L(6.6, y, 2.8), L(5.9, y, 4.6)], .2, "Gold" if y > 0 else "Red", "Hardware")
        for z, x in ((.4, 5.9), (2.6, 6.3)):
            q.slab("Accent", face(L(x + .15, 0, z), (0, 1, 0), (-s * .25, 0, 1), (s, 0, .2)), box(-1.0, -.28, 1.0, .28, .1), .55, .08)
            for y in (-.82, .82): spun(q, "Detail", L(x + .55, y, z), L(x + .95, y, z), [(0, .17), (1, .13)], 8)
        for y in (-1, 1): # a work lamp on each side of the elbow
            spun(q, "Hardware", L(5.05, y * 1.25, 3.3), L(5.05, y * 1.95, 3.3), [(0, .42), (.4, .66), (1, .66)], 24); spun(q, "Gold", L(5.05, y * 1.9, 3.3), L(5.05, y * 2.08, 3.3), ring(.46, .7, .18, .04), 24)
            g_ = b.node(f"lamp{nm}{y}", tuple(piv + L(5.05, y * 1.98, 3.3)), None, 0); spun(g_, "Glow", (0, -y * .05, 0), (0, y * .06, 0), [(0, .46), (1, .3)], 20)
            for k in (-.2, .2): pipe(q, "Accent", [L(4.55, y * 2.1, 3.3 + k), L(5.55, y * 2.1, 3.3 + k)], .05, 6, 1)
        for y in (-1.12, 1.12):
            for x, z in ((4.0, -.55), (5.15, 1.4)): q.slab("Hardware", face(L(x, y * 1.3, z), (s * .62, 0, .78), (-s * .78, 0, .62), (0, y, 0)), box(-.55, -.09, .55, .09, .05), .1, .02)
    # fins on the ram cylinder, two clamp feet with pins, a chain that keeps the safety pin
    for k in range(9): a = TAU * k / 9; pass
    for z in (-4.25, -3.95, -3.65): spun(p, "Accent", (0, 0, z), (0, 0, z + .14), ring(2.65, 3.02, .14, .04), 48)
    for sx in (1, -1):
        for sy in (1, -1):
            e = Vector((sx * .7, sy * .71, 0)); f = face(e * 4.55 + Vector((0, 0, -6.0)), e.cross(Vector(Z)), e, Z)
            p.slab("Primary", f, box(-.75, -.75, .75, .95, .25), .55, .1); p.bolt(f, 0, .35, .55, .26); p.slab("Gold", f @ Matrix.Translation((0, -.45, .55)), box(-.55, -.12, .55, .12, .04), .1, .02)
    for i in range(9):
        t = i / 8; c = Vector((-2.6 - 1.6 * math.sin(t * math.pi), 2.5 + 1.6 * t, -2.5 - 2.6 * t)); u = Vector((0, 1, -1.6)).normalized(); w_ = Vector((1, 0, 0)) if i % 2 else u.cross(Vector((1, 0, 0))).normalized()
        p.loop("Detail", [c + u * math.cos(TAU * j / 10) * .3 + w_ * math.sin(TAU * j / 10) * .19 for j in range(10)], .07, 6)
    spun(p, "Red", (-2.6, 4.1, -5.3), (-2.6, 5.2, -5.5), [(0, .3), (.3, .42), (1, .3)], 12)
    p.loop("Gold", [Vector((-2.6 + math.cos(TAU * j / 20) * .5, 5.55 + math.sin(TAU * j / 20) * .5, -5.55)) for j in range(20)], .12, 8)
    b.shine = dict(Primary=(.35, .34), Secondary=(.3, .36), Accent=(.85, .3), Detail=(.92, .24), Gold=(.45, .32), Red=(.35, .35), Ivory=(.1, .45), Rock=(.05, .8), Hardware=(.6, .4))
    chips(p, 8, 3, "Primary", .7)


    return b
