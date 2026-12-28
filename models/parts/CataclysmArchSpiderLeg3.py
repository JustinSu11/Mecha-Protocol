"""Twister: an arched spider leg wound in storm grey bands that spiral around a cold light, like funnel clouds on the bone.

References from the sheet: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); and the spider legs
Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20). The frame of the leg comes from the first Cataclysm arched leg."""

from kit.remake import *  # noqa: F403
from parts.CataclysmArchSpiderLeg import (
    ANKLE, CLIMB, CROWN, KNEE, MESHES, SIDE, TIP, TOE, P, Way, beam, bolt, foot_frame, lathe, make, rivet_, sh, shin_frame,
    th, thigh_frame,
)  # fmt: skip

__all__ = ["MESHES", "GRADE", "PLAIN", "PAINTS", "GLOW", "build"]

GRADE = "Cataclysm"
PLAIN = 10400
PAINTS = dict(
    Primary="#56687a",  # storm grey
    Secondary="#b4c2c8",  # cloud
    Accent="#d8c47e",  # dry straw
    Gold="#d8c47e",
    Hardware="#15171c",
    Detail="#8d959c",
    Glow="#28c8ff",
)
GLOW = "#28c8ff"
V = Vector


class Round(Way):
    """A way with a round section, for things that wind."""

    def surf(self, t, s, lift=0.0, grow=1.0):
        a, b = self.size(t)
        n = self.up(t)
        c, si = math.cos(math.radians(s)), math.sin(math.radians(s))
        out = (n * (c / max(b, 0.1)) + SIDE * (si / max(a, 0.1))).normalized()
        return self.at(t) + SIDE * (si * a * grow) + n * (c * b * grow) + out * lift, out


def spot(v):
    return tuple(round(x, 3) for x in v)


def curved(part):
    """The kit keeps every edge over 32 degrees hard, which breaks a twisted band into light and dark triangles. The edges
    inside a band's two faces are one curved plate, so they are shaded smooth. Its rims stay hard."""
    part.plates = set()
    finish = part.finish

    def shaded():
        made, removed = finish()
        for o in made:
            points = o.data.vertices
            for e in o.data.edges:
                if frozenset(spot(points[i].co) for i in e.vertices) in part.plates:
                    e.use_edge_sharp = False
        return made, removed

    part.finish = shaded


def band(k, m, w, t0, t1, s0, turn, wide, ch, thick=0.6, rows=8, edge="Accent", clamp=True):
    """A thick strip that winds `turn` degrees around a way from t0 to t1, thinner at both ends, with a bright lip, a black
    clamp plate near its end and bolts along it."""
    bm = k.mesh[ch]
    top, bot, mids = [], [], []
    for i in range(rows):
        f = i / (rows - 1)
        t = t0 + (t1 - t0) * f
        half = wide / 2 * (0.3 + 0.7 * math.sin(math.pi * (0.12 + 0.76 * f)))
        a, b, line = [], [], []
        for j in (-1, 0, 1):
            p, out = w.surf(t, s0 + turn * f + half * j)
            a.append(bm.verts.new(p + out * thick * (1.25 if j == 0 else 1.0)))
            b.append(bm.verts.new(p))
            line.append((p + out * (thick + 0.06), out))
        top.append(a)
        bot.append(b)
        mids.append(line)
    for sheet in (top, bot):  # the edges inside a face: along the middle, and across from row to row
        for i in range(rows - 1):
            k.plates.add(frozenset((spot(sheet[i][1].co), spot(sheet[i + 1][1].co))))
            for j in range(2):
                for a, b in ((sheet[i][j], sheet[i][j + 1]), (sheet[i][j], sheet[i + 1][j + 1]), (sheet[i + 1][j], sheet[i][j + 1])):
                    if i or a is not sheet[0][j]:
                        k.plates.add(frozenset((spot(a.co), spot(b.co))))
    for i in range(rows - 1):
        for j in range(2):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
        bm.faces.new((bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]))
        bm.faces.new((bot[i + 1][2], bot[i][2], top[i][2], top[i + 1][2]))
    for j in range(2):
        bm.faces.new((bot[0][j + 1], bot[0][j], top[0][j], top[0][j + 1]))
        bm.faces.new((bot[-1][j], bot[-1][j + 1], top[-1][j + 1], top[-1][j]))
    pipe(k, edge, [line[2][0] for line in mids], 0.23, 3, 1)

    def on(f, j, lift):
        half = wide / 2 * (0.3 + 0.7 * math.sin(math.pi * (0.12 + 0.76 * f)))
        p, out = w.surf(t0 + (t1 - t0) * f, s0 + turn * f + half * j)
        return p + out * (thick * (1.25 - 0.25 * abs(j)) + lift), out

    if clamp:
        rings = [[tuple(on(f, j, lift)[0]) for f, lift in ((0.79, -0.1), (0.89, -0.1), (0.89, 0.26), (0.79, 0.26))] for j in (-0.9, 0.0, 0.8)]
        k.loft("Accent", FLAT, rings)
        for f, j, up, paint, r in ((0.84, -0.5, 0.26, "Hardware", 0.34), (0.84, 0.4, 0.26, "Hardware", 0.34), (0.3, 0.0, 0.0, "Detail", 0.32), (0.56, 0.0, 0.0, "Detail", 0.32)):
            p, out = on(f, j, up)
            bolt(m, p, out, r, paint)


def ring_(k, m, at, d, r, ch="Hardware", wide=0.5, studs_=6):
    """A clamp ring around something that runs along d."""
    d = V(d).normalized()
    lathe(k, ch, at - d * wide / 2, at + d * wide / 2, [(0, r - 0.15), (0.2, r), (0.8, r), (1, r - 0.15)], 8)
    u = V((-d.z, 0, d.x)).normalized()
    for i in range(studs_):
        a = TAU * i / studs_ + 0.3
        o = u * math.cos(a) + SIDE * math.sin(a)
        rivet_(m, at + o * r * 0.96, o, 0.17)


def cyclone(k, m, w, turn, first):
    """A funnel cloud on the bone: a cold light, black cage bars, and three bands that wind around them."""
    pipe(k, "Glow", [w.surf(t, 0, 0, 0.0)[0] for t in (0.04, 0.5, 0.96)], lambda u: 1.3 + 0.55 * u, 8, 3)
    for i in range(3):
        s = first + i * 120
        band(k, m, w, 0.0, 1.0, s, turn, 92, "Secondary" if i == 1 else "Primary", 0.55)
    for t in (0.0, 0.5, 1.0):
        p = w.at(t)
        ring_(k, m, p, w.way(t), 1.6 + 0.6 * t, "Detail" if t == 0.5 else "Hardware", 0.55, 6)
    for i in range(3):  # spokes that hold the top of the funnel
        a = first + turn + i * 120
        p, out = w.surf(0.95, a, 0.1)
        pipe(k, "Hardware", [w.at(0.95), p], 0.3, 4, 1)
        lathe(k, "Accent", p - out * 0.1, p + out * 0.75, [(0, 0.5), (0.6, 0.45), (1, 0.2)], 6)


def gusts(k, m, spots):
    """Loose torn pieces of cloud that orbit the leg: curved slivers with a bright lip. `spots` are (center, radius, from, to, axis)."""
    for i, (c, r, a0, a1, d) in enumerate(spots):
        d = V(d).normalized()
        u = V((-d.z, 0, d.x)).normalized()

        def at(f, rr):
            a = math.radians(a0 + (a1 - a0) * f)
            return V(c) + (u * math.cos(a) + SIDE * math.sin(a)) * rr + d * (f - 0.5) * 1.6

        rings = []
        for f, h, th_ in ((0, 0.06, 0.05), (0.35, 0.55, 0.3), (0.7, 0.45, 0.25), (1, 0.05, 0.04)):
            rings.append([tuple(at(f, r + th_)), tuple(at(f, r) + d * h), tuple(at(f, r - th_)), tuple(at(f, r) - d * h)])
        k.loft("Secondary" if i % 2 else "Primary", FLAT, rings)
        pipe(k, "Accent" if i % 3 else "Glow", [at(f, r) - d * (0.75 if 0.2 < f < 0.9 else 0.2) for f in (0.05, 0.35, 0.7, 0.95)], 0.13, 4, 1)
        span = 1.5 / (r * math.radians(abs(a1 - a0)))  # a torn-off piece of band, 1.5 studs long, trails behind
        piece = []
        for f, h, t_ in ((-0.12 - span, 0.05, 0.04), (-0.12 - span * 0.6, 0.42, 0.22), (-0.12 - span * 0.25, 0.3, 0.18), (-0.12, 0.05, 0.04)):
            piece.append([tuple(at(f, r + t_)), tuple(at(f, r) + d * h), tuple(at(f, r - t_)), tuple(at(f, r) - d * h)])
        k.loft("Primary" if i % 2 else "Secondary", FLAT, piece)


CYCLONE1 = Round([th(3.9), th(7.4), th(10.8)], [(1.7, 1.7), (2.3, 2.2), (3.1, 2.9)], CROWN)
CYCLONE2 = Round([th(12.9), th(16.1), th(19.2)], [(1.7, 1.7), (2.3, 2.2), (3.1, 2.8)], CROWN)
# The long blade of the shin, as it is today: from high over the knee to the ankle.
SPIRE = Round([P(3.9, 17.8), P(6.0, 11.2), P(9.2, 3.6), P(11.0, -2.4), P(11.7, -7.2)], [(0.2, 0.2), (1.3, 0.9), (2.4, 1.55), (2.1, 1.35), (1.5, 1.05)], (1, 0, 0.35))


def thigh(k, m):
    thigh_frame(k, m, "Primary", "Accent", None, False)
    cyclone(k, m, CYCLONE1, 220, 20)
    cyclone(k, m, CYCLONE2, 220, 80)
    gusts(k, m, [
        (th(5.4), 3.3, 20, 110, CLIMB), (th(10.0), 4.4, 195, 275, CLIMB), (th(12.6), 4.2, -60, 30, CLIMB),
        (th(16.6), 4.4, 130, 215, CLIMB), (th(6.4), 4.2, 280, 345, CLIMB),
    ])  # fmt: skip


def shin(k, m):
    shin_frame(k, m, "Primary", "Accent", None, False)
    pipe(k, "Glow", [SPIRE.at(t) for t in (0.1, 0.35, 0.55, 0.75, 0.96)], lambda u: 0.35 + 1.0 * math.sin(math.pi * min(1, 0.12 + 0.8 * u)), 8, 3)
    for n, (t0, t1) in enumerate(((0.19, 0.42), (0.46, 0.71), (0.75, 0.99))):
        for i in range(3):
            band(k, m, SPIRE, t0, t1, n * 50 + i * 120, 260, 92, "Secondary" if (i + n) % 3 == 1 else "Primary", 0.55)
        ring_(k, m, SPIRE.at(t0 - 0.015), SPIRE.way(t0), max(SPIRE.size(t0)) * 0.82, "Hardware", 0.45)
    ring_(k, m, SPIRE.at(0.99), SPIRE.way(0.99), 1.6, "Hardware", 0.5)
    # The point of the spire: a twisted horn of cloud with a straw collar.
    horn = [SPIRE.at(t) for t in (0.2, 0.13, 0.065, 0.0)]
    pipe(k, "Primary", horn, lambda u: 1.3 * (1 - u) ** 0.8 + 0.04, 8, 3)
    wind = [SPIRE.surf(0.19 * (1 - f), 40 + 300 * f, 0.0)[0].lerp(SPIRE.at(0.19 * (1 - f)), 0.02 + f * 0.6) for f in (i / 8 for i in range(9))]
    pipe(k, "Accent", wind, lambda u: 0.34 * (1 - u * 0.9), 4, 2)
    lathe(k, "Accent", SPIRE.at(0.17), SPIRE.at(0.195), [(0, 1.35), (1, 1.45)], 8)
    for t, s_t in ((0.3, 5.0), (0.585, 11.4), (0.87, 18.0)):
        p, _ = SPIRE.surf(t, 180, 0.0, 0.4)
        beam(k, m, sh(s_t), p, 0.55, 0.5)
        c = sh(s_t).lerp(p, 0.3)
        ring_(k, m, c, p - sh(s_t), 0.95, "Accent", 0.6, 6)
    # A whirl on both faces of the knee: the eye of the storm.
    for s in (-1, 1):
        e = KNEE + SIDE * s * 3.65
        for i in range(3):
            a0 = TAU * i / 3
            pts = [e + V((math.cos(a0 + f * 2.6), 0, math.sin(a0 + f * 2.6))) * (0.5 + 2.3 * f) + SIDE * s * (0.35 - f * 0.45) for f in (0, 0.25, 0.5, 0.75, 1)]
            pipe(k, "Secondary" if i else "Accent", pts, lambda u: 0.42 * (1 - u * 0.75), 4, 2)
    gusts(k, m, [
        (SPIRE.at(0.36), 3.4, 30, 120, SPIRE.way(0.36)), (SPIRE.at(0.62), 4.2, 190, 270, SPIRE.way(0.62)),
        (SPIRE.at(0.86), 3.4, -50, 40, SPIRE.way(0.86)), (sh(9.0), 3.3, 230, 300, sh(10) - sh(9)),
    ])  # fmt: skip


def foot(k, m):
    foot_frame(k, m, "Primary", "Accent")
    funnel = Round([ANKLE + (TOE - ANKLE) * 0.3, TOE, TOE.lerp(TIP, 0.55)], [(1.9, 1.7), (1.35, 1.2), (0.55, 0.5)], (1, 0, 0.2))
    pipe(k, "Glow", [funnel.at(t) for t in (0.0, 0.4, 0.75)], lambda u: 1.25 - 0.8 * u, 8, 3)
    for i in range(3):
        band(k, m, funnel, 0.0, 1.0, i * 120, 250, 86, "Secondary" if i == 1 else "Primary", 0.3, 8, clamp=False)
    for s in (-1, 1):
        pipe(k, "Primary", [ANKLE + V((0.2, s * 2.3, 0.4)), ANKLE + V((-1.6, s * 2.8, 0.0)), ANKLE + V((-2.4, s * 2.3, -1.8)), ANKLE + V((-1.4, s * 1.8, -3.0))], lambda u: max(0.05, 0.55 * (1 - u)), 4, 2)


def build():
    def plated(piece):
        def made(k, m):
            curved(k)
            piece(k, m)

        return made

    return make("CataclysmArchSpiderLeg3", PAINTS, plated(thigh), plated(shin), plated(foot), sparse=True)
