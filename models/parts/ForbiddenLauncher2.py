"""Green Jaws: two heavy jaws of black armor hinge on the bearings and hold one giant grenade full of green fire in front of a caged tube.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from parts.ForbiddenLauncher import Rig, blend, hex_, shell_, tinted

GRADE = "Forbidden"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#1a2622",  # black green steel
    "Secondary": "#0f7a4a",  # emerald enamel
    "Accent": "#d6b06a",  # gold
    "Hardware": "#0c100f",
    "Detail": "#76877f",
    "Ivory": "#e2e4c6",  # teeth
    "Copper": "#94723e",  # old gold
    "Glow": "#ecffd2",
}
GLOW = "#ecffd2"
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10400
SHADES = {"Glow": tinted(GLOW)}
V = Vector

ABYSS, MOSS, POISON, LIME, HOT = (hex_(c) for c in ("#08301c", "#0f7a38", "#2ecc48", "#8cf04c", "#ecffd2"))


def brew(at):
    """Green fire that swims behind glass."""
    at = V(at)
    n = 0.45 + 0.9 * noise.noise(V((at.x * 0.5, at.y * 0.32 + at.x * 0.2, at.z * 0.5))) + 0.35 * noise.noise(at * 1.5)
    return blend([ABYSS, MOSS, POISON, POISON, LIME], n * 0.95)


# The shape of a jaw along the gun: (y, outer radius, half of the angle it covers).
JAW = [(-2.7, 4.5, 38), (0.4, 5.55, 52), (4.0, 6.25, 60), (8.0, 6.3, 60), (11.0, 5.8, 54), (13.1, 4.85, 44), (13.95, 4.2, 38)]


def jaw_at(y):
    y = min(max(y, JAW[0][0]), JAW[-1][0])
    for (a, r0, h0), (b, r1, h1) in zip(JAW, JAW[1:]):
        if y <= b:
            u = (y - a) / (b - a)
            return r0 + (r1 - r0) * u, h0 + (h1 - h0) * u


def facet(g, deg, y0, y1, j, lift=0.0, of=3):
    """The plane of one flat side of a jaw plate, with half its width and half its length."""
    spots = []
    for y in (y0, y1):
        r, h = jaw_at(y)
        spots.append([g.at(deg - h + 2 * h * k / of, r + lift, y) for k in (j, j + 1)])
    (a, b), (c, d) = spots
    mid, way = (a + b + c + d) / 4, ((c + d) - (a + b)) / 2
    side = ((b + d) - (a + c)) / 2
    v = way.normalized()
    u = (side - v * side.dot(v)).normalized()
    out = u.cross(v)
    e = V((mid.x, 0, mid.z))
    return face(mid, u, v, out if out.dot(e) > 0 else -out), min((b - a).length, (d - c).length) / 2, way.length / 2


def roof(g, q, ch, stations, n=3):
    """The outside of a curved plate, without its hidden back: (y, r_in, r_out, middle angle, half angle)."""
    bm, rows = q.mesh[ch], []
    for y, ri, ro, mid, half in stations:
        turns = [mid - half + 2 * half * i / n for i in range(n + 1)]
        spots = [g.at(turns[0], ri, y), *(g.at(t, ro, y) for t in turns), g.at(turns[-1], ri, y)]
        rows.append([bm.verts.new(p) for p in spots])
    for low, top in zip(rows, rows[1:]):
        for i in range(len(low) - 1):
            bm.faces.new((low[i], low[i + 1], top[i + 1], top[i]))


def tooth(g, at, way, back, long, r, q=None):
    """A curved ivory tooth in a gold socket."""
    q = q or g.k
    at, way, back = V(at), V(way).normalized(), V(back).normalized()
    side = way.cross(back).normalized()
    rows = []
    for u, w in ((-0.12, 1.0), (0.45, 0.72), (1.0, 0.08)):
        c = at + way * long * u + back * long * 0.3 * u * u
        rows.append([c + (side * math.cos(TAU * i / 5) + back * math.sin(TAU * i / 5) * 1.1) * r * w for i in range(5)])
    g.skin(q, "Ivory", rows, end=True)
    g.husk(q, "Accent", at - way * 0.3, at + way * 0.18, [(0, r * 1.4), (1, r * 1.25)], 5, end=True)


def jaw(g, deg):
    """One jaw: a dark core, five plates that overlap to the front with green gills between them, teeth along its edges and fangs at its tip."""
    k, o = g.k, g.o
    ys = [-2.4, 3.0, 9.5, 13.4]
    shell_(k, "Hardware", [(y, jaw_at(y)[0] - 1.25, jaw_at(y)[0] - 0.45, deg, jaw_at(y)[1] - 2) for y in ys], 3)
    plates = [(-2.7, 0.55), (1.0, 3.75), (4.2, 6.95), (7.4, 10.0), (10.45, 13.8)]
    for n, (y0, y1) in enumerate(plates):
        rows, rim = [], []
        for y, up in ((y0, -0.1), (y1 - 0.3, 0.18), (y1, 0.02)):
            r, h = jaw_at(y)
            rows.append((y, r - 0.75, r + up, deg, h))
        shell_(k, "Primary", rows, 3)
        for y in (y0 + 0.1, y1 - (0.42 if n < 4 else 0.5)):
            r, h = jaw_at(y)
            up = -0.1 + 0.28 * (y - y0) / (y1 - 0.3 - y0)
            rim = [(v, r - 0.8, r + up + 0.09, deg, h + 0.9) for v in (y, y + 0.17)]
            roof(g, k, "Accent", rim)
        if n < 4:
            y = (y1 + plates[n + 1][0]) / 2
            r, h = jaw_at(y)
            with g.tint(lambda at: blend([MOSS, POISON, LIME], 0.6 + 0.7 * noise.noise(at * 0.8))):
                roof(g, k, "Glow", [(v, r - 0.6, r - 0.32, deg, h - 3) for v in (y - 0.3, y + 0.3)])
        for j in range(12):  # rivets behind its gold edge
            r, h = jaw_at(y0 + 0.42)
            t = (j + 0.5) / 12 * 3
            a, b = (g.at(deg - h + 2 * h * q / 3, r - 0.07, y0 + 0.42) for q in (int(t), int(t) + 1))
            g.bolt(a.lerp(b, t - int(t)), g.out(deg - h + 2 * h * (int(t) + 0.5) / 3), 0.1, "Detail")
        # what sits on its three flat sides
        for j in range(3):
            f, wide, long = facet(g, deg, y0 + 0.35, y1 - 0.55 if n < 4 else 13.35, j, 0.07)
            a, b = wide - 0.42, long - 0.28
            if j == 1 and n in (1, 2, 3):
                # the ridge: a second plate with a gold thorn that points back
                g.trimmed(f, [(-a * 0.8, -b), (a * 0.8, -b), (a * 0.8, b * 0.5), (0, b * 1.12), (-a * 0.8, b * 0.5)], 0.3, 0.1, c=0.1, flat=True)
                rows = [[f @ V((x, v, z)) for x, v in ((-u, v0), (u, v0), (u, v1), (-u, v1))] for z, u, v0, v1 in ((0.2, 0.42, -0.75, 0.55), (0.42, 0.28, -0.85, 0.15), (0.72, 0.05, -1.05, -0.9))]
                g.skin(k, "Accent", rows, True, True)
                for s in (-1, 1):
                    g.nut(f, s * a * 0.55, -b * 0.7, 0.3, 0.17)
                    g.nut(f, s * a * 0.55, b * 0.35, 0.3, 0.17)
            elif j == 1:
                g.vent(f, a * 1.3, b * 1.5, 3)
                for s in (-1, 1):
                    for v in (-1, 1):
                        g.nut(f, s * (a * 0.9), v * b * 0.8, 0, 0.18)
            elif n in (1, 3):
                g.window(f, [(-a, -b), (a, -b), (a, b * 0.55), (a * 0.5, b), (-a * 0.5, b), (-a, b * 0.55)], 0.02, tone=brew, stars=7, seed=n * 10 + j)
            elif n == 2:
                g.trimmed(f, box(-a, -b, a, b, 0.35), 0.26, 0.09, c=0.09, flat=True)
                g.vent(f @ Matrix.Translation((0, 0, 0.24)), a * 1.25, b * 1.25, 3)
                for s in (-1, 1):
                    for v in (-1, 1):
                        g.nut(f, s * a * 0.84, v * b * 0.84, 0.26, 0.14)
            else:
                g.trimmed(f, box(-a * 0.92, -b * 0.92, a * 0.92, b * 0.92, 0.3), 0.24, 0.09, c=0.09, flat=True)
                g.trace(f, [(-a * 0.6, -b * 0.6), (-a * 0.6, b * 0.1), (a * 0.5, b * 0.55)], 0.24)
                g.trace(f, [(a * 0.6, -b * 0.6), (a * 0.6, -b * 0.05), (0, -b * 0.05)], 0.24)
                for s in (-1, 1):
                    for v in (-1, 1):
                        g.nut(f, s * a * 0.74, v * b * 0.78, 0.24, 0.14)
    # the edges: a gold gum with teeth that point at the other jaw
    for s in (-1, 1):
        rail = [3.3, 5.6, 8.0, 10.4, 12.7]
        way = [g.at(deg + s * (jaw_at(y)[1] + 1.5), jaw_at(y)[0] - 0.75, y) for y in rail]
        pipe(k, "Accent", way, 0.3, 5, 1)
        for y, long, r in ((3.9, 1.25, 0.42), (5.6, 1.6, 0.48), (7.3, 1.3, 0.42), (9.0, 1.85, 0.52), (10.7, 1.4, 0.44), (12.2, 1.9, 0.52)):
            rad, h = jaw_at(y)
            a = deg + s * (h + 2.5)
            e = g.out(a)
            t = V((-e.z, 0, e.x)) * s
            tooth(g, g.at(a, rad - 0.75, y), t - e * 0.35, (0, -1, 0), long, r)
    # the fangs at the tip bend in over the grenade
    for d, long, r in ((-27, 1.7, 0.5), (0, 2.1, 0.6), (27, 1.7, 0.5)):
        e = g.out(deg + d)
        at = g.at(deg + d, 3.75, 13.1)
        tooth(g, at, -e + V((0, 0.28, 0)), (0, -1, 0), long, r)
    r, h = jaw_at(13.8)
    shell_(k, "Accent", [(13.72, r - 0.3, r + 0.1, deg, h + 1), (13.97, r - 0.3, r - 0.02, deg, h + 0.5)], 3)
    for d in (-33, -19, -7, 7, 19, 33):
        g.bolt(g.at(deg + d, r - 0.52, 13.78), Y, 0.12, "Accent")
    # its palate glows between dark ribs
    with g.tint(lambda at: blend([POISON, MOSS, ABYSS], (at.y - 10.4) / 3.0 + 0.4 * noise.noise(at))):
        bm = k.mesh["Glow"]
        rows = [[bm.verts.new(g.at(deg - h + 2 * h * i / 3, r, y)) for i in range(4)] for y, r, h in ((10.6, 4.55, 50), (12.2, 3.95, 44), (13.45, 3.38, 36))]
        for low, top in zip(rows, rows[1:]):
            for i in range(3):
                bm.faces.new((low[i], low[i + 1], top[i + 1], top[i]))
    for y in (11.0, 11.9, 12.75):
        r, h = jaw_at(y)
        shell_(k, "Hardware", [(v, r - 1.62, r - 1.1, deg, h - 4) for v in (y - 0.16, y + 0.16)], 3)
        for d in (-22, 0, 22):
            g.bolt(g.at(deg + d, r - 1.55, y), -g.out(deg + d), 0.13, "Accent")
    # its ram: from the breech to the back of the jaw
    for s in (-1, 1):
        e = g.out(deg)
        x = X[0] * s * 2.05
        g.ram(V((x, -7.4, 0)) + e * 3.95, V((x, -2.0, 0)) + e * 4.3, 0.44, 0.52)
        for y, r in ((-7.3, 3.4), (-2.2, 3.75)):
            k.slab("Hardware", frame(V((x - 0.42, y - 0.5, 0)) + e * r, Y, e) if e.z > 0 else frame(V((x + 0.42, y - 0.5, 0)) + e * r, Y, e), box(0, -0.4, 1.0, 0.95), 0.84, 0.06)


def tube_(g):
    """The caged tube, with the giant grenade in it."""
    k, o = g.k, g.o
    husk = lambda ch, prof: g.skin(k, ch, [[g.at(15 + 30 * i, r, y) for i in range(12)] for y, r in prof])
    g.lathe(k, "Hardware", [(-5.2, 3.3), (-4.9, 3.7), (0.6, 3.7), (1.2, 3.5)], 12, 15)
    # the neck, between the feed and the hinge: gold hoops, burning slots and dark ribs
    husk("Accent", [(-4.75, 3.6), (-4.75, 4.0), (-4.45, 4.0), (-4.45, 3.6)])
    husk("Primary", [(-3.4, 3.6), (-3.4, 4.15)])
    for i in range(12):
        f = g.face(30 * i, 3.58, -3.95)
        with g.tint(brew):
            g.prism(k if i % 2 else o, "Glow", f, box(-0.42, -0.34, 0.42, 0.34), 0.16)
        o.slab("Detail", g.face(30 * i + 15, 3.6, -3.95), box(-0.24, -0.5, 0.24, 0.5, 0.08), 0.34, 0.06)
        g.bolt(g.at(30 * i, 3.85, -4.6), g.out(30 * i), 0.12, "Detail")
        g.bolt(g.at(30 * i, 4.0, -3.15), g.out(30 * i), 0.15, "Accent")
    for y0, y1, r in ((1.0, 2.1, 4.35), (5.0, 5.9, 4.3)):
        husk("Primary", [(y0, 3.3), (y0, r - 0.18), (y0 + 0.18, r), (y1 - 0.18, r), (y1, r - 0.18), (y1, 3.3)])
        g.skin(k if y0 > 3 else o, "Accent", [[g.at(15 + 30 * i, r + 0.09, (y0 + y1) / 2 + v) for i in range(12)] for v in (-0.12, 0.12)])
        for i in range(12):
            g.bolt(g.at(30 * i, r - 0.14, y0 + 0.2), g.out(30 * i), 0.13, "Accent")
            g.bolt(g.at(30 * i, r - 0.14, y1 - 0.2), g.out(30 * i), 0.13, "Accent")
    # the mouth of the tube
    husk("Primary", [(8.5, 3.45), (8.5, 4.5), (8.75, 4.75), (9.95, 4.75), (10.25, 4.45), (10.25, 3.45)])
    g.skin(k, "Accent", [[g.at(15 + 30 * i, r, y) for i in range(12)] for y, r in ((10.1, 4.45), (10.42, 4.4), (10.42, 3.5), (9.9, 3.4))])
    g.skin(o, "Accent", [[g.at(15 + 30 * i, 4.84, y) for i in range(12)] for y in (8.75, 8.95)])
    with g.tint(lambda at: LIME):
        g.skin(k, "Glow", [[g.at(15 + 30 * i, r, y) for i in range(12)] for y, r in ((9.75, 3.5), (9.75, 3.36), (9.2, 3.36), (9.2, 3.5))])
    for i in range(12):
        f = g.face(30 * i, 4.6, 9.45)
        o.slab("Hardware", f, box(-0.72, -0.36, 0.72, 0.36, 0.12), 0.12, 0.03)
        with g.tint(POISON):
            g.prism(o, "Glow", f, box(-0.5, -0.17, 0.5, 0.17), 0.18)
        g.bolt(g.at(30 * i, 3.95, 10.4), Y, 0.17, "Accent")
        g.bolt(g.at(30 * i + 15, 4.0, 10.4), Y, 0.1, "Detail")
    for i in range(6):
        a = 60 * i
        g.husk(k, "Hardware", g.at(a, 3.85, 1.6), g.at(a, 3.85, 8.8), [(0, 0.32), (1, 0.32)], 5)
        for y in (3.4, 7.2):
            spun(k, "Accent", g.at(a, 3.85, y - 0.25), g.at(a, 3.85, y + 0.25), [(0, 0.46), (1, 0.46)], 4)
        for y in (2.5, 2.8, 4.2, 4.5, 6.3, 6.6, 7.9, 8.2):
            g.husk(o, "Detail", g.at(a, 3.85, y - 0.09), g.at(a, 3.85, y + 0.09), [(0, 0.31), (0.5, 0.41), (1, 0.31)], 10)
    # the giant grenade: green fire in a glass body, held by gold ribs, with a gold base and tip
    glass = [(2.1, 2.9), (6.9, 2.95), (8.2, 2.82), (9.4, 2.5), (10.7, 1.9), (11.7, 1.2), (12.3, 0.65)]
    with g.tint(brew):
        g.skin(k, "Glow", [[g.at(360 * i / 14 + 7 * n, r, y) for i in range(14)] for n, (y, r) in enumerate(glass)], end=True)
    g.skin(k, "Accent", [[g.at(30 * i, r, y) for i in range(12)] for y, r in ((1.2, 2.3), (1.5, 3.12), (2.3, 3.12), (2.35, 2.7))], start=True)
    g.skin(k, "Accent", [[g.at(30 * i, r, y) for i in range(12)] for y, r in ((6.9, 2.8), (6.9, 3.14), (7.5, 3.14), (7.5, 2.7))])
    g.skin(k, "Accent", [[g.at(45 * i, r, y) for i in range(8)] for y, r in ((11.9, 1.2), (12.35, 0.95), (12.9, 0.35))], end=True)
    for i in range(6):
        a = 60 * i + 30
        ribs = [(2.2, 3.06, 5), (7.0, 3.12, 5), (9.4, 2.64, 6), (11.0, 1.84, 7), (12.1, 1.05, 9)]
        roof(g, k, "Hardware", [(y, r - 0.35, r + 0.02, a, h) for y, r, h in ribs], 1)
        roof(g, k, "Accent", [(y, r - 0.2, r + 0.12, a, h * 0.42) for y, r, h in ribs[1:]], 1)
        for y, r in ((3.1, 3.02), (4.3, 3.1), (6.3, 3.12), (8.2, 2.9)):
            g.bolt(g.at(a, r, y), g.out(a), 0.14, "Accent")
        g.bolt(g.at(a + 30, 3.12, 7.2), g.out(a + 30), 0.17, "Detail")
        g.bolt(g.at(a, 3.12, 7.2), g.out(a), 0.17, "Detail")
    dice = random.Random(3)
    with g.tint(HOT):  # bubbles in the brew
        for _ in range(60):
            y = dice.uniform(2.6, 9.4)
            r = 2.98 if y < 7 else 2.98 - 0.19 * (y - 7)
            a = dice.uniform(0, 360)
            q = g.face(a, r - 0.05, y)
            z = dice.choice((0.05, 0.08, 0.13))
            g.prism(o, "Glow", q, poly(6, z), 0.1)


def hinge(g):
    """The cheeks that carry both jaws on the bearings."""
    k, o = g.k, g.o
    for s in (-1, 1):
        f = face((s * 4.25, 0, 0), Y, Z, (s, 0, 0))
        m = 1 if f.col[0].y > 0 else -1
        turn = lambda pts: [(y * m, z) for y, z in (pts if m > 0 else pts[::-1])]
        shape = [(-3.1, -1.5), (-2.4, -3.3), (-1.2, -4.35), (2.3, -4.35), (3.5, -3.2), (2.9, -1.4), (2.9, 1.4), (3.5, 3.2), (2.3, 4.35), (-1.2, 4.35), (-2.4, 3.3), (-3.1, 1.5)]
        g.trimmed(f, turn(shape), 0.62, 0.12, c=0.16)
        for z in (-1, 1):
            g.window(f, turn([(-1.3, z * 3.0), (1.9, z * 3.0), (2.4, z * 3.35), (1.9, z * 3.95), (-0.9, z * 3.95)][:: 1 if z > 0 else -1]), 0.62, tone=brew, stars=6, seed=7 + z)
            for y, q in ((-2.2, 2.6), (2.75, 2.5), (-2.75, 1.5), (2.6, 1.5)):
                g.nut(f, y * m, z * q, 0.62, 0.18)


def rack(g):
    """The breech with the feed: three fat grenades above and three below, that lean to the front in a toothed rack."""
    k, o = g.k, g.o
    w, h, cut = 3.7, 3.0, 1.15
    row = lambda y, d: [V((x, y, z)) for x, z in inset(box(-w, -h, w, h, cut), d)]
    g.skin(k, "Primary", [row(-13.1, 0.35), row(-12.7, 0), row(-5.4, 0), row(-5.0, 0.35)], True, True)
    for y in (-12.35, -9.1, -5.9):
        g.skin(k, "Accent", [row(y, 0.05), row(y, -0.11), row(y + 0.2, -0.11), row(y + 0.2, 0.05)])
    for s in (-1, 1):
        f = face((s * w, -7.4, 0), Y, Z, (s, 0, 0))
        g.window(f, box(-1.05, -1.25, 1.05, 1.25, 0.4), 0.02, tone=brew, stars=8, seed=31 + s)
        f = face((s * w, -10.65, 0), Y, Z, (s, 0, 0))
        g.vent(f, 2.1, 2.6, 4)
        for y in (-12.0, -9.3, -8.8, -6.05):
            for z in (-1.55, 1.55):
                g.nut(face((s * w, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.17)
        for z in (-1, 1):
            # hoses on the cut corners
            e = V((s, 0, z)).normalized()
            c = V((s * (w - cut / 2), 0, z * (h - cut / 2)))
            g.hose_([c + e * q + V((0, y, 0)) for y, q in ((-12.8, 0.1), (-11.6, 0.42), (-9.0, 0.45), (-6.4, 0.42), (-4.9, -0.1))], 0.3, "Detail", 2.7, smooth=1)
    for z in (-1, 1):
        for i in range(3):
            tilt = math.radians(42)
            d = V((0, math.cos(tilt), z * math.sin(tilt)))
            a = V((0, -13.0 + 2.55 * i, z * 2.35))
            g.grenade(a, a + d * 5.6, 1.38, lambda at: blend([POISON, LIME, HOT], 0.5 + 0.6 * noise.noise(at)), 10, base=i == 0)
            g.husk(k, "Hardware", a + d * 1.15, a + d * 2.05, [(0, 1.3), (0, 1.66), (1, 1.66), (1, 1.3)], 8)
        # the toothed walls of the rack
        for s in (-1, 1):
            f = face((s * 1.72, 0, 0), Y, Z, (s, 0, 0))
            m = 1 if f.col[0].y > 0 else -1
            pts = [(-13.2, 2.8)]
            for i in range(3):
                pts += [(-13.45 + 2.55 * i, 4.2), (-12.6 + 2.55 * i, 4.95), (-11.1 + 2.55 * i, 3.75)]
            pts += [(-4.9, 3.55), (-5.0, 2.8)]
            pts = [(y * m, z * q) for y, q in pts]
            pts = pts if m * z < 0 else pts[::-1]
            g.trimmed(f, pts, 0.36, 0.09, c=0.08)
            for i in range(3):
                g.nut(f, (-12.45 + 2.55 * i) * m, z * 4.35, 0.36, 0.2)
                g.trace(f, [((-12.6 + 2.55 * i) * m, z * 3.25), ((-11.4 + 2.55 * i) * m, z * 3.25)], 0.36)


def back(g):
    """The breech door: a burning eye of green light behind four black claws in a gold ring."""
    k, o = g.k, g.o
    g.ring(k, "Hardware", -13.4, -12.9, 2.75, 1.5, sides=12, c=0.1, turn=15)
    g.skin(k, "Accent", [[g.at(15 + 30 * i, r, y) for i in range(12)] for y, r in ((-13.2, 2.62), (-13.72, 2.5), (-13.72, 2.05), (-13.3, 1.9))])
    with g.tint(lambda at: blend([HOT, LIME, POISON, MOSS], math.hypot(at.x, at.z) / 2.0)):
        g.skin(k, "Glow", [[g.at(15 + 30 * i, r, y) for i in range(12)] for y, r in ((-13.2, 2.0), (-13.35, 1.2), (-13.75, 0.45))], end=True)
    for i in range(4):
        a = 90 * i + 45
        rows = [(2.45, 0.62, -13.5), (1.7, 0.46, -13.95), (0.62, 0.07, -13.98)]
        side = V((-g.out(a).z, 0, g.out(a).x))
        g.skin(k, "Primary", [[g.at(a, r, y) + side * w * u + V((0, v, 0)) for u, v in ((-1, 0), (1, 0), (0.7, 0.45), (-0.7, 0.45))] for r, w, y in rows], True, True)
        g.bolt(g.at(a, 2.3, -13.66), (0, -1, 0), 0.2, "Accent")
    for i in range(12):
        g.bolt(g.at(30 * i, 2.3, -13.7), (0, -1, 0), 0.11, "Hardware")


def build():
    g = Rig("ForbiddenLauncher2", PAINTS, MESHES)
    tube_(g)
    jaw(g, 90)
    jaw(g, 270)
    hinge(g)
    rack(g)
    back(g)
    g.bearing(4.0)
    g.anchor((0, -9.0, 0))
    return g.b
