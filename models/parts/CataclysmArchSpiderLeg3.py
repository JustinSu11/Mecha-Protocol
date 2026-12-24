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


def band(k, m, w, t0, t1, s0, turn, wide, ch, thick=0.5, rows=7, edge="Accent"):
    """A thick strip that winds `turn` degrees around a way from t0 to t1, thinner at both ends, with a bright lip."""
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
    for i in range(rows - 1):
        for j in range(2):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
        bm.faces.new((bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]))
        bm.faces.new((bot[i + 1][2], bot[i][2], top[i][2], top[i + 1][2]))
    for j in range(2):
        bm.faces.new((bot[0][j + 1], bot[0][j], top[0][j], top[0][j + 1]))
        bm.faces.new((bot[-1][j], bot[-1][j + 1], top[-1][j + 1], top[-1][j]))
    pipe(k, edge, [line[2][0] for line in mids], 0.2, 4, 1)
    pipe(m, "Hardware", [line[0][0] for line in mids], 0.16, 5, 2)
    for i in range(1, rows - 1, 2):
        for j in (0, 2):
            p, out = mids[i][j]
            q = p.lerp(mids[i][1][0], 0.22)
            rivet_(m, q, out, 0.17)
    # thin streaks of wind along the cloud, close up
    for o in (-0.22, 0.3):
        pts = [mids[i][1][0].lerp(mids[i][2 if o > 0 else 0][0], abs(o) * 2) + mids[i][1][1] * 0.16 for i in range(1, rows - 1)]
        pipe(m, "Secondary" if ch == "Primary" else "Primary", pts, 0.11, 6, 3)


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
        band(k, m, w, 0.0, 1.0, s, turn, 82, "Secondary" if i == 1 else "Primary", 0.55)
        # a cage bar in the gap, against the turn
        pipe(k, "Hardware", [w.surf(t, s + 60 - turn * t * 0.3, 0, 0.66)[0] for t in (0.02, 0.35, 0.68, 0.98)], 0.26, 4, 2)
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
        for n in range(5):
            p = at(-0.15 - n * 0.09, r + (n % 2) * 0.3)
            lathe(m, "Secondary", p - d * 0.2, p + d * 0.3, [(0, 0.05), (0.4, 0.22 - n * 0.025), (1, 0.03)], 7)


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
            band(k, m, SPIRE, t0, t1, n * 50 + i * 120, 130, 96, "Secondary" if (i + n) % 3 == 1 else "Primary", 0.45, 5)
        ring_(k, m, SPIRE.at(t0 - 0.015), SPIRE.way(t0), max(SPIRE.size(t0)) * 0.82, "Hardware", 0.45)
    ring_(k, m, SPIRE.at(0.99), SPIRE.way(0.99), 1.6, "Hardware", 0.5)
    # The point of the spire: a twisted horn of cloud with a straw collar.
    for i in range(3):
        band(k, m, SPIRE, 0.005, 0.17, i * 120, 100, 112, "Secondary", 0.3, 5)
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
        band(k, m, funnel, 0.0, 1.0, i * 120, 250, 86, "Secondary" if i == 1 else "Primary", 0.3, 7)
    for s in (-1, 1):
        pipe(k, "Primary", [ANKLE + V((0.2, s * 2.3, 0.4)), ANKLE + V((-1.6, s * 2.8, 0.0)), ANKLE + V((-2.4, s * 2.3, -1.8)), ANKLE + V((-1.4, s * 1.8, -3.0))], lambda u: max(0.05, 0.55 * (1 - u)), 4, 2)


def build():
    return make("CataclysmArchSpiderLeg3", PAINTS, thigh, shin, foot)
