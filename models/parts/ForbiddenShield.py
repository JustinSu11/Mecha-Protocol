"""ForbiddenShield, "Untouchable". Untouchable (Forbidden Knowledge, 12). A cube in four dimensions: eight black armored corners that touch nothing hold a room that is bigger than the part. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(Primary="#141022", Secondary="#565a68", Accent="#d8a640", Hardware="#141416", Detail="#a6a8b6")
ALL = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The inner cube, the room that is bigger than the part, turns slowly inside the frame.
MESHES = {
    "Secondary.HaloA": [("core", ALL)],
    "Glow.HaloA": [("core", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void", "Secondary", "Foam", "Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#b08cff"
VIOLET, DEEP, ICE, PALE = (0.34, 0.06, 1.0), (0.16, 0.02, 0.5), (0.2, 0.7, 1.0), (0.74, 0.66, 1.0)
# Which color the small shapes inside have: (low corner, high corner, color). build() fills it.
ZONES = []


def neon(point, _facing):
    """Violet lines with ice blue at the corners. The stairs and doors have their own colors."""
    at = tuple(v / 0.967 for v in point)
    for low, high, color in ZONES:
        if all(low[i] <= at[i] <= high[i] for i in range(3)):
            return color
    near = sorted(abs(v) for v in at)
    # A line along an outer edge turns ice blue toward its two corners.
    if near[1] > 6.4:
        return ICE if near[0] > 4.5 else VIOLET
    return VIOLET


SHADES = {"Glow": neon}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def build():
    b = Remake("ForbiddenShield", (14, 14, 14), PAINTS, MESHES); p = b.main; p.bevel = 0
    V3 = lambda *a: Vector(a)
    def K(l): return l if l < .9 else .9 + (l - .9) * .84
    def prism(q, ch, o, a, u, v, sec, stations, ):
        """A bar along a from o: sec is its outline in (u, v), stations are (length, scale)."""
        q.loft(ch, FLAT, [[tuple(o + a * l + u * (x * s) + v * (y * s)) for x, y in sec] for l, s in stations])
    def cbox(q, ch, o, a, u, v, l0, l1, u0, u1, v0, v1, c=.07):
        """A chamfered brick in the frame a, u, v."""
        sec = lambda d: [o + u * x + v * y for x, y in box(u0 + d, v0 + d, u1 - d, v1 - d, c)]
        q.loft(ch, FLAT, [[tuple(pt + a * l) for pt in sec(d)] for l, d in ((l0, c * .7), (l0 + c, 0), (l1 - c, 0), (l1, c * .7))])
    def stud(q, at, n, r=.13, ch="Detail"): spun(q, ch, at, at + n * r * 1.1, [(0, r * 1.15), (.45, r), (1, r * .5)], 7)
    def rod(q, ch, a, b_, r, n=8): spun(q, ch, a, b_, [(0, r), (1, r)], n)
    C = 6.05
    CORNERS = [(sx, sy, sz) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    b.spots["corners"] = CORNERS
    for i, s in enumerate(CORNERS):
        q = b.node(f"c{i}", (0, 0, 0), None, .0); P = V3(*s) * C; ax = [V3(-s[0], 0, 0), V3(0, -s[1], 0), V3(0, 0, -s[2])]
        for k in range(3):
            a, u, v = ax[k], -ax[(k + 1) % 3], -ax[(k + 2) % 3]  # u and v point outward
            # dark bone of the arm, with rings that show between the plates
            cbox(q, "Hardware", P, a, u, v, .6, K(3.5), -.52, .46, -.52, .46, .14)
            for l in (1.55, 2.62): cbox(q, "Secondary", P, a, u, v, K(l), K(l) + .2, -.66, .6, -.66, .6, .12)
            for f, g in ((u, v), (v, u)):  # one long blade of black glass on both outer faces, edged with gold, and a small cap behind it
                for l0, l1, w0, w1 in ((.92, 2.72, .7, .52), (2.92, 3.45, .52, .44)):
                    l0, l1 = K(l0), K(l1)
                    out = lambda d: [(l0 + d, -w0 + d), (l1 - .3 - d, -w1 + d), (l1 - d, 0), (l1 - .3 - d, w1 - d), (l0 + d, w0 - d)] if l1 - l0 > .8 else [(l0 + d, -w0 + d), (l1 - d, -w1 + d), (l1 - d, w1 - d), (l0 + d, w0 - d)]
                    q.loft("Primary", FLAT, [[tuple(P + a * l + g * x + f * h) for l, x in out(d)] for h, d in ((.45, 0), (.74, 0), (.9, .14))])
                    pts = [P + a * l + g * x + f * .9 for l, x in out(.15)]
                    for n in range(len(pts)): rod(q, "Accent", pts[n], pts[(n + 1) % len(pts)], .045, 6)
                    for l, x in out(.3): stud(q, P + a * l + g * x + f * .9, f, .08, "Accent")
                # a window slit of light and a gold keel on the long blade
                cbox(q, "Hardware", P, a, f, g, K(1.3), K(2.2), .86, .97, -.16, .16, .04); spun(q, "Glow", P + f * .99 + a * K(1.42), P + f * .99 + a * K(2.08), [(0, .02), (.15, .065), (.85, .065), (1, .02)], 6)
            # the inner faces: conduits and clamps
            for f, g in ((-u, v), (-v, u)):
                for x in (-.22, .22): pipe(q, "Accent" if x > 0 else "Detail", [P + a * .9 + f * .62 + g * x, P + a * 1.4 + f * .72 + g * x, P + a * K(2.9) + f * .72 + g * x, P + a * K(3.35) + f * .55 + g * x], .085, 6, 2)
                for l in (1.3, 2.25, 3.0): cbox(q, "Hardware", P, a, f, g, K(l), K(l) + .16, .55, .85, -.4, .4, .05)
            # the end of the arm: a clamp, two prongs and a lens that faces the next corner
            cbox(q, "Secondary", P, a, u, v, K(3.45), K(3.45) + .38, -.68, .68, -.68, .68, .16); cbox(q, "Accent", P, a, u, v, K(3.45) + .12, K(3.45) + .26, -.73, .73, -.73, .73, .16)
            for x, y in ((-1, -1), (1, 1), (-1, 1), (1, -1)): rod(q, "Detail", P + a * (3.8 - .42) + u * x * .44 + v * y * .44, P + a * (4.12 - .42) + u * x * .36 + v * y * .36, .09, 6)
            spun(q, "Hardware", P + a * (3.8 - .42), P + a * (4.02 - .42), [(0, .4), (.7, .36), (1, .26)], 12); spun(q, "Glow", P + a * (3.98 - .42), P + a * (4.16 - .42), [(0, .22), (.6, .17), (1, .05)], 10)
        # the knuckle: a heavy block, a framed window on each outer face, gold edges
        d = [V3(s[0], 0, 0), V3(0, s[1], 0), V3(0, 0, s[2])]
        cbox(q, "Secondary", P, d[2], d[0], d[1], -.85, .85, -.85, .85, -.85, .85, .3)
        for k in range(3):
            n, u, v = d[k], d[(k + 1) % 3], d[(k + 2) % 3]
            cbox(q, "Primary", P, n, u, v, .76, 1.0, -.76, .76, -.76, .76, .24)
            for x in (-1, 1):
                rod(q, "Accent", P + n * 1.03 + u * x * .56 - v * .56, P + n * 1.03 + u * x * .56 + v * .56, .07, 6); rod(q, "Accent", P + n * 1.03 + v * x * .56 - u * .56, P + n * 1.03 + v * x * .56 + u * .56, .07, 6)
                for y in (-1, 1): stud(q, P + n * 1.0 + u * x * .56 + v * y * .56, n, .17, "Accent")
            spun(q, "Hardware", P + n * .96, P + n * 1.09, [(0, .4), (1, .34)], 4); spun(q, "Accent", P + n * 1.06, P + n * 1.11, [(0, .28), (1, .25)], 4); spun(q, "Glow", P + n * 1.08, P + n * 1.15, [(0, .19), (1, .1)], 4)
        # towards the middle: an emitter on the diagonal that holds the fourth dimension
        di = -V3(*s).normalized(); spun(q, "Hardware", P + di * .8, P + di * 1.75, [(0, .48), (.2, .55), (.3, .32), (1, .22)], 12); spun(q, "Accent", P + di * 1.55, P + di * 1.95, [(0, .4), (.5, .46), (1, .26)], 6); spun(q, "Glow", P + di * 1.93, P + di * 2.2, [(0, .2), (1, .03)], 6)
    # twelve seals float in the middle of the edges, so the outer cube can be read
    b.spots["seals"] = []; k = 0
    for a in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                A = V3(*[1 if j == a else 0 for j in range(3)]); U = V3(*[s1 if j == (a + 1) % 3 else 0 for j in range(3)]); Vv = V3(*[s2 if j == (a + 2) % 3 else 0 for j in range(3)])
                q = b.node(f"seal{k}", (0, 0, 0), None, .0); P = (U + Vv) * C; b.spots["seals"].append(list((U + Vv).normalized())); k += 1
                nv = len(q.mesh["Hardware"].verts); start = {c: len(m.verts) for c, m in q.mesh.items()}
                cbox(q, "Hardware", P, A, U, Vv, -.75, .75, -.36, .3, -.36, .3, .12)
                for f, g in ((U, Vv), (Vv, U)):
                    q.loft("Primary", FLAT, [[tuple(P + A * l + g * x + f * h) for l, x in ((-1.05 + e, 0), (-.55, -.5 + e), (.55, -.5 + e), (1.05 - e, 0), (.55, .5 - e), (-.55, .5 - e))] for h, e in ((.28, 0), (.52, 0), (.62, .09))])
                    loop = [P + A * l + g * x + f * .63 for l, x in ((-.86, 0), (-.5, -.36), (.5, -.36), (.86, 0), (.5, .36), (-.5, .36))]
                    for n in range(6): rod(q, "Accent", loop[n], loop[(n + 1) % 6], .045, 6)
                    spun(q, "Glow", P + f * .6, P + f * .72, [(0, .2), (1, .08)], 4); [stud(q, P + A * l + f * .62, f, .09) for l in (-.45, .45)]
                for l in (-1, 1): spun(q, "Secondary", P + A * l * .7, P + A * l * 1.25, [(0, .34), (.6, .3), (1, .1)], 8)
                for c, m in q.mesh.items():
                    m.verts.ensure_lookup_table()
                    for v in m.verts[start.get(c, 0):]: v.co = P + (v.co - P) * .78
    # the core: a cube within the cube, open on all sides: thin edges of light, and behind them stairs and doors
    H = 3.3; q = b.node("core", (0, 0, 0), None, .0)
    X_, Y_, Z_ = V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1)
    def zone(lo, hi, color): ZONES.append((lo, hi, color))
    for a in range(3):
        A = V3(*[1 if j == a else 0 for j in range(3)]); U = V3(*[1 if j == (a + 1) % 3 else 0 for j in range(3)]); Vv = V3(*[1 if j == (a + 2) % 3 else 0 for j in range(3)])
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                o = U * s1 * H + Vv * s2 * H; rod(q, "Glow", o - A * H, o + A * H, .12, 6)
                for l in (-1.25, 1.25): cbox(q, "Accent", o, A, U, Vv, l - .13, l + .13, -.19, .19, -.19, .19, .05)
    for s in CORNERS:
        o = V3(*s) * H; cbox(q, "Secondary", o, Z_, X_, Y_, -.34, .34, -.34, .34, -.34, .34, .12)
    # two slanted glints in one corner of each pane, so that it reads as glass
    for a in range(3):
        for s1 in (-1, 1):
            A = V3(*[1 if j == a else 0 for j in range(3)]) * s1
            U = V3(*[1 if j == (a + 1) % 3 else 0 for j in range(3)]); Vv = V3(*[1 if j == (a + 2) % 3 else 0 for j in range(3)])
            if a == 2 and s1 < 0: continue
            o = A * H
            for d, l in ((0.0, 1.5), (.45, .9)):
                p0 = o + U * s1 * (-2.6 + d) + Vv * 1.2; rod(q, "Glow", p0, p0 + (U * s1 + Vv).normalized() * l, .045, 4)
    # the floor of the room: a grid of thin lines
    for k in (-2.2, -1.1, 0, 1.1, 2.2):
        rod(q, "Glow", V3(k, -3.2, -3.15), V3(k, 3.2, -3.15), .045, 4); rod(q, "Glow", V3(-3.2, k, -3.15), V3(3.2, k, -3.15), .045, 4)
    zone((-3.25, -3.25, -3.25), (3.25, 3.25, -3.05), DEEP)
    # the two walls behind carry the same grid, thinner, so the room has a back and can still be seen through
    for k in (-1.1, 1.1):
        rod(q, "Glow", V3(-3.18, k, -3.2), V3(-3.18, k, 3.2), .028, 4); rod(q, "Glow", V3(-3.18, -3.2, k), V3(-3.18, 3.2, k), .028, 4)
        rod(q, "Glow", V3(k, -3.18, -3.2), V3(k, -3.18, 3.2), .028, 4); rod(q, "Glow", V3(-3.2, -3.18, k), V3(3.2, -3.18, k), .028, 4)
    zone((-3.22, -3.25, -3.25), (-3.14, 3.25, 3.25), DEEP); zone((-3.25, -3.22, -3.25), (3.25, -3.14, 3.25), DEEP)
    # a second, fine line inside the edge of the front and side panes: the thickness of the glass
    for A, U, Vv in ((X_, Y_, Z_), (Y_, X_, Z_), (Z_, X_, Y_)):
        c = [A * 3.3 + U * x * 2.88 + Vv * y * 2.88 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            rod(q, "Glow", c[i], c[(i + 1) % 4], .032, 4)
        e = [v + d for v in c for d in (A * .06, -A * .06)]
        zone(tuple(min(v[j] for v in e) - (.05 if A[j] == 0 else 0) for j in range(3)), tuple(max(v[j] for v in e) + (.05 if A[j] == 0 else 0) for j in range(3)), ICE)
    def stairs(at, run, side, up, n, wide=.6):
        for i in range(n):
            c = at + run * (i * .5) + up * (i * .42)
            cbox(q, "Glow", c, up, run, side, -.08, .08, -.3, .3, -wide, wide, .02)
            cbox(q, "Secondary", c, up, run, side, -.36, -.08, .14, .3, -wide * .9, wide * .9, .02)
            e = [c + run * x + side * y + up * z for x in (-.34, .34) for y in (-wide - .04, wide + .04) for z in (-.1, .1)]
            zone(tuple(min(v[j] for v in e) for j in range(3)), tuple(max(v[j] for v in e) for j in range(3)), PALE)
    stairs(V3(-2.5, .9, -2.85), X_, Y_, Z_, 7)
    cbox(q, "Secondary", V3(1.3, .9, -.2), Z_, X_, Y_, -.2, 0, -.35, .9, -.7, .7, .04)
    stairs(V3(1.7, .1, .05), -Y_, X_, Z_, 5, .45)
    stairs(V3(2.4, -1.7, 2.7), -X_, Y_, -Z_, 6, .45)
    def door(part, mesh, at, u, up, n, w, h, color):
        """An arched door: a frame of light around a darker leaf, with a step below it."""
        arch = lambda dw, dh: [(-w - dw, -h - dh), (w + dw, -h - dh), (w + dw, h - w)] + [((w + dw) * math.cos(t), h - w + (w + dw) * math.sin(t)) for t in (.4, .8, 1.2, math.pi / 2, math.pi - 1.2, math.pi - .8, math.pi - .4)] + [(-w - dw, h - w)]
        out = [at + u * x + up * y for x, y in arch(.1, .1)]
        for i in range(len(out)): rod(part, "Glow", out[i], out[(i + 1) % len(out)], .09, 5)
        part.loft("Glow", FLAT, [[tuple(at + u * x + up * y + n * d) for x, y in arch(-.24, -.24)] for d in (-.05, .05)])
        cbox(part, mesh, at - up * (h + .22), up, u, n, -.1, .1, -w - .25, w + .25, -.25, .45, .04)
        for dw, deep, col in ((-.14, .12, color), (.3, .3, VIOLET)):
            e = [at + u * x + up * y + n * z for x in (-w - dw, w + dw) for y in (-h - dw, h + dw) for z in (-deep, deep)]
            zone(tuple(min(v[j] for v in e) for j in range(3)), tuple(max(v[j] for v in e) for j in range(3)), col)
    door(q, "Secondary", V3(-1.0, 2.7, -.3), X_, Z_, -Y_, .75, 1.3, (0.6, 0.14, 1.0))
    door(q, "Secondary", V3(2.75, -.9, -1.3), Y_, Z_, -X_, .65, 1.15, ICE)
    door(q, "Secondary", V3(-2.75, -1.2, .9), Y_, -Z_, X_, .55, .95, (0.74, 0.4, 1.0))
    # the outer cube: thin lines of light along its twelve edges, thicker at the corners
    E = 6.9
    for a in range(3):
        A = V3(*[1 if j == a else 0 for j in range(3)]); U = V3(*[1 if j == (a + 1) % 3 else 0 for j in range(3)]); Vv = V3(*[1 if j == (a + 2) % 3 else 0 for j in range(3)])
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                o = U * s1 * E + Vv * s2 * E; rod(p, "Glow", o - A * 4.4, o + A * 4.4, .065, 5)
                for l in (-1, 1): rod(p, "Glow", o + A * l * E, o + A * l * 4.6, .11, 5)
    # from the corners in to the room: the edges of the fourth dimension
    for s in CORNERS:
        rod(p, "Glow", V3(*s) * 3.55, V3(*s) * 5.3, .08, 5)
    # doors that have come out of the room
    door(p, "Hardware", V3(-3.6, -6.55, .9), X_, Z_, -Y_, .62, 1.1, (0.6, 0.14, 1.0))
    door(p, "Hardware", V3(6.55, -3.1, -1.6), Y_, Z_, X_, .55, 1.0, ICE)
    door(p, "Hardware", V3(3.3, 6.55, 1.8), -X_, Z_, Y_, .55, 1.0, (0.74, 0.4, 1.0))
    # the foot: a black plate with bolts, a projector, and four posts that reach for the lower corners and stop short
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.45), [(0, 3.5), (.6, 3.7), (1, 3.3)], 8); spun(p, "Primary", (0, 0, -6.5), (0, 0, -6.2), [(0, 2.9), (.6, 2.9), (1, 2.6)], 8); spun(p, "Accent", (0, 0, -6.55), (0, 0, -6.38), [(0, 3.45), (1, 3.45)], 8)
    for i in range(16): a = TAU * i / 16 + .2; stud(p, V3(math.cos(a) * 3.08, math.sin(a) * 3.08, -6.45), V3(0, 0, 1), .19)
    spun(p, "Secondary", (0, 0, -6.25), (0, 0, -5.4), [(0, 1.9), (.2, 1.9), (.35, 1.35), (.75, 1.25), (.85, 1.55), (1, 1.35)], 32); spun(p, "Accent", (0, 0, -5.5), (0, 0, -5.2), [(0, 1.1), (.6, 1.1), (1, .85)], 32); spun(p, "Glow", (0, 0, -5.25), (0, 0, -5.05), [(0, .75), (1, .5)], 24)
    for i in range(12): a = TAU * i / 12; e = V3(math.cos(a), math.sin(a), 0); cbox(p, "Detail", e * 1.3, V3(0, 0, 1), e, V3(-e.y, e.x, 0), -6.1, -5.6, 0, .28, -.07, .07, .03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e = V3(sx, sy, 0).normalized(); t = V3(-e.y, e.x, 0); p.horn("Secondary", [e * 2.2 + V3(0, 0, -6.3), e * 4.0 + V3(0, 0, -6.55), e * 5.1 + V3(0, 0, -6.2)], [.46, .4, .3], 6, .8)
            cbox(p, "Primary", e * 3.6, V3(0, 0, 1), e, t, -6.5, -6.0, -.6, .6, -.5, .5, .15); stud(p, e * 3.6 + V3(0, 0, -6.02), V3(0, 0, 1), .18, "Accent")
            spun(p, "Accent", e * 5.05 + V3(0, 0, -6.25), e * 5.35 + V3(0, 0, -5.95), [(0, .42), (.6, .36), (1, .2)], 10)
            p.hose([e * 1.6 + t * .7 + V3(0, 0, -5.9), e * 2.6 + t * 1.1 + V3(0, 0, -5.7), e * 3.5 + t * .4 + V3(0, 0, -6.05)], .16, "Hardware")
    b.shine = dict(Primary=(.75, .1), Secondary=(.85, .32), Accent=(.95, .24), Hardware=(.6, .4), Detail=(.9, .26))


    return b
