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
GLOW = "#ffd0ff"


def neon(point, _facing):
    """The room glows magenta on two sides and cyan on the others, like the two sheens of the black glass."""
    deep = max(abs(point.x), abs(point.y), abs(point.z))
    cyan = abs(point.x) > 0.97 * deep and point.x > 0 or abs(point.y) > 0.97 * deep and point.y < 0
    if deep < 2.84:
        return (0.02, 0.16, 0.26) if cyan else (0.2, 0.015, 0.24)
    return (0.15, 0.85, 1.0) if cyan else (1.0, 0.2, 0.85)


SHADES = {"Glow": neon}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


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
    # the core: a small cube with a rail on every edge. Its six faces are the windows into the room
    H = 3.3; q = b.node("core", (0, 0, 0), None, .0)
    for a in range(3):
        A = V3(*[1 if j == a else 0 for j in range(3)]); U = V3(*[1 if j == (a + 1) % 3 else 0 for j in range(3)]); Vv = V3(*[1 if j == (a + 2) % 3 else 0 for j in range(3)])
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                o = U * s1 * H + Vv * s2 * H; cbox(q, "Secondary", o, A, U, Vv, -H + .2, H - .2, -.2, .2, -.2, .2, .07)
                rod(q, "Accent", o + U * s1 * .23 - A * (H - .5), o + U * s1 * .23 + A * (H - .5), .045, 6); rod(q, "Accent", o + Vv * s2 * .23 - A * (H - .5), o + Vv * s2 * .23 + A * (H - .5), .045, 6)
                for l in (-1.2, 1.2): cbox(q, "Hardware", o, A, U, Vv, l - .2, l + .2, -.3, .3, -.3, .3, .08)
    for s in CORNERS:
        o = V3(*s) * H; cbox(q, "Primary", o, V3(0, 0, 1), V3(1, 0, 0), V3(0, 1, 0), -.42, .42, -.42, .42, -.42, .42, .14)
        for k in range(3): n = V3(*[s[j] if j == k else 0 for j in range(3)]); stud(q, o + n * .4, n, .2, "Accent")
    # the room behind each window: a dark floor of light and squares that get smaller, drawn with rods of light
    for a in range(3):
        for s1 in (-1, 1):
            A = V3(*[1 if j == a else 0 for j in range(3)]) * s1
            U = V3(*[1 if j == (a + 1) % 3 else 0 for j in range(3)])
            Vv = V3(*[1 if j == (a + 2) % 3 else 0 for j in range(3)])
            back = A * 2.9
            cbox(q, "Glow", back - A * .1, A, U, Vv, 0, .1, -2.75, 2.75, -2.75, 2.75, .02)
            for n_, half in enumerate((2.65, 1.85, 1.2, .7, .32)):
                o = [back + A * .08 + U * x * half + Vv * y * half for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for k in range(4):
                    rod(q, "Glow", o[k], o[(k + 1) % 4], .11 - .013 * n_, 4)
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                rod(q, "Glow", back + A * .08 + (U * x + Vv * y) * .32, back + A * .08 + (U * x + Vv * y) * 2.65, .07, 4)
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
