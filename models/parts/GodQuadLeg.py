"""Floating Temple: a four-legged mech's leg whose blade is a row of white temple roofs that hang in the air around a bar of light,
with a golden saber along each side.

The hanging roof tiers follow the walker plates of Generation Zero (https://store.steampowered.com/app/704270) and the leg follows
the scorpion of the reference sheet (photo by Paisley Scotland, CC BY).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ColossusQuadLeg2 import (
    ANKLE, FRONT, HIP, KNEE, RISE, SHIN, TIP, WAY, V, Xv, Yv, Zv, bar, bolt_, drum, hexcol, inside, make, on, rect, root, thigh_at, under_thigh,
)

GRADE = "God"
PAINTS = dict(
    Primary="#f2eee2",  # temple white
    Secondary="#1f4fb4",  # deep blue
    Accent="#e2a526",  # gold
    Hardware="#171a22",
    Detail="#aab2bf",
    Glow="#38c8ff",
)
GLOW = "#38c8ff"
PLAIN = 10300
MESHES = __import__("parts.ColossusQuadLeg2", fromlist=["MESHES"]).MESHES


def shades(glow):
    """A light that is white at its heart and deep in its patches."""
    def fire(point):
        q = V(point)
        return steps, 0.6 + 0.45 * noise.noise(q * 0.5) + 0.3 * noise.noise(q * 1.3 + V((2.0, 7.1, 3.3)))

    base = [int(glow[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    steps = [tuple(c * k + (1 - k) * w for c in base) for k, w in ((0.7, 0.0), (0.9, 0.0), (1.0, 0.0), (0.7, 1.0), (0.35, 1.0))]
    return {f"Glow.{cap}": lit(glow, fire) for cap in ("Thigh", "Shin", "Foot")}


SHADES = shades("#38c8ff")


def beam(p, a, b, r=0.34):
    """What holds a floating piece: a ray of light between two golden sockets."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(p.far, "Glow", a, b, [(0, r), (1, r)], 6)
    for e, s in ((a, 1), (b, -1)):
        spun(p.far, "Accent", e - d * s * 0.3, e + d * s * 0.45, [(0, r * 2.4), (1, r * 1.6)], 6)
        spun(p.trim, "Detail", e + d * s * 0.3, e + d * s * 0.7, [(0, r * 1.7), (1, r * 1.5)], 8)


def poly_loft(q, ch, at, stations, shape):
    """A loft along a bone: `stations` are (t, scale) and `shape` is [(h, y)] of the cross section."""
    q.loft(ch, FLAT, [[tuple(at(t, *f(s))) for f in shape] for t, s in stations])


def roof(p, at, along_, t0, t1, wide, h, finial=False):
    """One roof of the temple, open in the middle of its flanks: a gabled white front with golden eaves and a golden ridge, a blue
    tablet on each slope and a hanging white wing on each flank. `at(t, h, y)` places it, `t0` is the end toward the knee."""
    k = p.far
    mid = (t0 + t1) / 2
    cross = [(h - 1.5, -wide), (h - 0.55, -wide), (h + 0.95, 0), (h - 0.55, wide), (h - 1.5, wide), (h - 0.25, 0)]
    # The two slopes of the gable, each a thick plate, a little wider at the lower end like a roof that flares.
    for s in (-1, 1):
        q = [(h - 1.55, s * wide), (h - 0.6, s * wide), (h + 0.95, 0), (h - 0.05, 0)]
        k.loft("Primary", FLAT, [[tuple(at(t, a, y * f)) for a, y in q] for t, f in ((t0, 0.82), (t0 + 0.4, 0.88), (t1 - 0.4, 1.0), (t1, 0.95))])
        # The blue tablet on the slope in a golden frame.
        up = lambda t, v, lift: at(t, h + 0.95 - 1.55 * v + lift, s * wide * v)
        for ch, a, b, c, d, lift in (("Accent", t0 + 0.7, t1 - 1.0, 0.2, 0.74, 0.12), ("Secondary", t0 + 1.1, t1 - 1.4, 0.29, 0.65, 0.34)):
            k.loft(ch, FLAT, [[tuple(up(t, v, l)) for t, v in ((a, c), (b, c), (b, d), (a, d))] for l in (-0.2, lift)])
        for i in range(3):
            t = t0 + 1.7 + (t1 - t0 - 3.4) * i / 2
            pipe(p.trim, "Accent", [up(t, 0.33, 0.45), up(t + 0.45, 0.47, 0.45), up(t, 0.61, 0.45)], 0.13, 4, 1)
        # Golden eaves along the lower edge of the slope, with drops.
        pipe(k, "Accent", [at(t, h - 1.1, s * wide * f) for t, f in ((t0, 0.84), (t1 - 0.4, 1.02), (t1 + 0.1, 1.02))], 0.42, 4, 1)
        spun(k, "Accent", at(t1 - 0.3, h - 1.15, s * wide), at(t1 + 1.1, h - 0.9, s * wide * 1.08), [(0, 0.55), (0.3, 0.45), (1, 0.08)], 6)
        # The wing that hangs beside the light.
        wing = [(t0 + 0.6, h - 2.1), (t1 - 1.0, h - 2.1), (t1 + 0.5, h - 3.2), (t1 - 1.8, h - 3.8), (t0 + 1.4, h - 3.5)]
        y0, y1 = s * (wide - 1.0), s * (wide - 0.25)
        k.loft("Primary", FLAT, [[tuple(at(t, a, y)) for t, a in wing] for y in (y0, y1)])
        pipe(k, "Accent", [at(t, a, y1) for t, a in wing[1:] + wing[:1]], 0.24, 4, 1)
        c = ((t0 + t1) / 2 - 0.2, h - 3.05)
        k.loft("Secondary", FLAT, [[tuple(at(c[0] + dt, c[1] + dh, y)) for dt, dh in ((-1.3, 0), (0, 0.55), (1.3, 0), (0, -0.55))] for y in (y1 - s * 0.1, y1 + s * 0.2)])
        spun(k, "Accent", at(c[0], c[1], y1), at(c[0], c[1], y1 + s * 0.5), [(0, 0.42), (1, 0.24)], 6)
        # The wing hangs from its eave on two golden pins.
        for t in (t0 + 1.2, t1 - 1.5):
            bar_ = (at(t, h - 2.3, s * (wide - 0.6)), at(t, h - 1.1, s * (wide - 0.5)))
            spun(k, "Accent", bar_[0], bar_[1], [(0, 0.24), (1, 0.24)], 4)
        for t in (t0 + 1.0, t1 - 0.9):
            bolt_(p.trim, at(t, h - 0.55 + 0.25, s * wide * 0.86), at(0, 1, s * 0.3) - at(0, 0, 0), 0.26, "Detail")
    # The ridge, with a knob on each end.
    pipe(k, "Accent", [at(t, h + 1.05, 0) for t in (t0 - 0.2, t1 + 0.2)], 0.45, 6, 1)
    for t in (t0 - 0.2, t1 + 0.2):
        spun(k, "Accent", at(t - 0.35, h + 1.05, 0), at(t + 0.35, h + 1.05, 0), [(0, 0.5), (0.5, 0.78), (1, 0.5)], 6)
    if finial:
        a = at(mid, h + 1.0, 0)
        out = (at(mid, 1, 0) - at(mid, 0, 0))
        spun(k, "Accent", a, a + out * 1.7, [(0, 0.55), (0.25, 0.25), (0.45, 0.75), (0.65, 0.2), (1, 0.06)], 8)


def saber(p, at, y, line, ch="Accent"):
    """A long golden blade that stands on edge beside the light. `line` is [(t, inner h, outer h)] from its tail to its point."""
    k = p.far
    s = 1 if y > 0 else -1
    k.loft(ch, FLAT, [[tuple(at(t, h, y + s * dy)) for h, dy in ((a, 0), ((a + b) / 2, -0.5), (b, 0), ((a + b) / 2, 0.55))] for t, a, b in line])
    pipe(k, "Secondary", [at(t, (a + b) / 2, y + s * 0.55) for t, a, b in line[1:-2]], 0.3, 4, 1)
    pipe(k, "Primary", [at(t, b, y) for t, a, b in line[:-1]], 0.24, 4, 1)
    for t, a, b in line[2:-2:2]:
        e = at(t, (a + b) / 2, y + s * 0.4)
        spun(k, "Primary", e, e + Yv * s * 0.6, [(0, 0.62), (0.6, 0.55), (1, 0.3)], 6)
        spun(p.trim, "Glow", e + Yv * s * 0.5, e + Yv * s * 0.75, [(0, 0.3), (1, 0.15)], 6)


def core(p, at, t0, t1, h, r):
    """The bar of light: a six-sided crystal, half covered by golden cage rings and four golden rails."""
    k = p.far
    d = (at(t1, h, 0) - at(t0, h, 0)).normalized()
    a, b = at(t0, h, 0), at(t1, h, 0)
    long = t1 - t0
    spun(k, "Glow", a, b, [(0, r * 0.45), (1.6 / long, r), (1 - 2.6 / long, r * 0.92), (1, r * 0.4)], 6)
    spun(k, "Accent", a - d * 0.7, a + d * 0.5, [(0, r * 0.3), (0.35, r * 0.95), (0.7, r * 0.95), (1, r * 0.7)], 6)
    spun(k, "Secondary", a - d * 1.0, a - d * 0.5, [(0, r * 0.18), (1, r * 0.5)], 6)
    n = max(round(long / 5.0), 2)
    for i in range(n + 1):
        t = t0 + 1.2 + (long - 2.4) * i / n
        c = at(t, h, 0)
        spun(k, "Accent", c - d * 0.45, c + d * 0.45, [(0, r * 1.08), (0.5, r * 1.2), (1, r * 1.08)], 6)
        spun(k, "Hardware", c - d * 0.75, c - d * 0.4, [(0, r * 1.1), (1, r * 1.1)], 6)
        # Its post on the bone.
        spun(k, "Hardware", at(t, -0.2, 0), at(t, h - r * 0.8, 0), [(0, 0.75), (1, 0.6)], 6)
        for j in range(4):
            an = TAU * j / 4 + TAU / 8
            out = (at(t, h + math.cos(an), math.sin(an)) - c)
            bolt_(p.trim, c + out * r * 1.15, out, 0.28)
    for y in (-1, 1):
        for up in (-1, 1):
            pipe(k, "Detail", [at(t, h + up * r * 0.78, y * r * 0.78) for t in (t0 + 1.2, t1 - 1.4)], 0.22, 4, 1)


def shin(p):
    drum(p, KNEE, 2.8, 6.3)
    inside(p, plate="Primary", cap="Accent")
    k = p.far
    core(p, on, -9.6, 22.4, 2.9, 2.3)
    # The roofs, from the knee down: each one smaller, hung on a ray of light.
    for t0, t1, wide, h, finial in ((-9.6, -5.0, 4.6, 6.8, False), (-3.0, 3.8, 6.5, 9.4, True), (6.4, 12.4, 5.8, 8.9, False), (14.8, 19.8, 4.5, 7.6, False), (21.8, 25.2, 3.0, 5.9, False)):
        roof(p, on, SHIN, t0, t1, wide, h, finial)
        m = (t0 + t1) / 2
        beam(p, on(m, 2.9 + 1.9 if m < 21.5 else 2.6), on(m, h - 0.3))
    # A golden saber along each side, on two axles through the cage.
    line = [(-11.0, 3.2, 3.8), (-7.6, 1.4, 4.4), (0.0, 0.6, 3.7), (9.0, 0.6, 3.5), (17.0, 0.4, 3.1), (22.6, 0.0, 2.2), (25.6, -0.2, 0.3)]
    for s in (-1, 1):
        saber(p, on, s * 7.75, line)
    for t in (-4.4, 13.4):
        c = on(t, 2.6)
        bar(p, c - Yv * 7.6, c + Yv * 7.6, 0.55, "Detail")
        for s in (-1, 1):
            spun(k, "Accent", c + Yv * s * 5.6, c + Yv * s * 6.3, [(0, 0.9), (1, 0.9)], 8)
    # The cuff that ends the light above the ankle.
    spun(k, "Accent", on(21.8, 1.4), on(23.6, 1.3), [(0, 1.7), (0.3, 2.2), (0.75, 2.2), (1, 1.6)], 8)
    bar(p, on(22.6, 0.0), on(22.6, 1.6), 1.0)


def thigh(p):
    root(p)
    under_thigh(p)
    k = p.far

    def at(t, h, y=0.0):
        return thigh_at(t, h, y)

    core(p, at, 3.4, 17.6, 1.5, 1.9)
    # Two roofs that hang over the thigh, their eaves toward the knee.
    for t0, t1, wide, h in ((3.8, 9.6, 5.0, 5.6), (11.2, 16.8, 4.5, 5.2)):
        roof(p, at, WAY, t0, t1, wide, h)
        beam(p, at((t0 + t1) / 2, 2.8), at((t0 + t1) / 2, h - 0.3))
    for s in (-1, 1):
        saber(p, at, s * 6.1, [(2.8, 0.4, 1.0), (5.4, -0.6, 1.8), (10.5, -0.4, 2.0), (15.0, 0.0, 1.9), (19.0, 0.8, 1.4), (21.2, 1.0, 1.0)])
    for t in (6.8, 14.2):
        c = at(t, 0.8)
        bar(p, c - Yv * 6.0, c + Yv * 6.0, 0.5, "Detail")


def point(p, core_ch="Glow", body="Primary", edge="Accent", inlay="Secondary"):
    """One sharp point: a socket in gold, then a white spearhead with golden edges and a ray of light down each face."""
    drum(p, ANKLE, 2.0, 3.1)
    k = p.far
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))

    def at(t):
        return ANKLE.lerp(TIP, t)

    spun(k, edge, at(0.14), at(0.3), [(0, 1.8), (0.15, 2.2), (0.85, 2.0), (1, 1.6)], 10)
    spun(k, inlay, at(0.29), at(0.37), [(0, 1.65), (1, 1.6)], 10)
    spun(k, edge, at(0.36), at(0.43), [(0, 1.9), (1, 1.75)], 10)
    for i in range(6):
        a = TAU * i / 6
        way = out * math.cos(a) + d.cross(out) * math.sin(a)
        bolt_(k, at(0.22) + way * 2.0, way, 0.42, "Detail")
    shape = [(0.4, 1.3, 1.6), (0.52, 1.8, 1.4), (0.72, 1.05, 0.9), (1.0, 0.08, 0.08)]
    rings = [[tuple(at(t) + out * w * x + Yv * th * y) for x, y in ((1, 0), (0.35, 0.75), (0, 1), (-0.35, 0.75), (-1, 0), (-0.35, -0.75), (0, -1), (0.35, -0.75))] for t, w, th in shape]
    k.loft(body, FLAT, rings)
    for s in (-1, 1):
        pipe(k, edge, [at(t) + out * s * w for t, w, th in shape[:3]] + [at(0.97) + out * s * 0.2], 0.3, 4, 1)
        pipe(k, core_ch, [at(t) + Yv * s * (th + 0.02) for t, w, th in shape[:3]] + [at(0.92) + Yv * s * 0.28], 0.26, 4, 1)


def foot(p):
    point(p)


def finish(name, paints, thigh_, shin_, foot_):
    b = make(name, paints, thigh_, shin_, foot_)
    b.shine = dict(Primary=(0.25, 0.32), Secondary=(0.5, 0.3), Accent=(0.85, 0.26), Hardware=(0.5, 0.35), Detail=(0.85, 0.3))
    return b


def build():
    return finish("GodQuadLeg", PAINTS, thigh, shin, foot)
