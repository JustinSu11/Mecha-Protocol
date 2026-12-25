"""Cyclone: a four-legged mech's leg with broken sea grey bands whirling around a shaft of pale light, between turbine rotors.

References from the sheet: the scorpion (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmQuadLeg import (
    ANKLE, BLADE, HIP, KNEE, MESHES, OUT, RISE, SHIN, TIP, WAY, Xv, Yv, V,
    build_leg, cuff, drumlet, line, mount, normal, point, rod, under_shin, under_thigh,
)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#4d7482",  # sea grey
    Secondary="#c3d4d6",  # foam grey
    Accent="#2c4856",  # deep sea
    Gold="#dcab55",  # brass
    Hardware="#14171b",
    Detail="#838f9a",
    Glow="#b4f2ff",
)
GLOW = "#b4f2ff"
PLAIN = 10500


def spot(at, t, angle, r, out):
    """A point around a path, the way ahead and the way out there. The angle is 0 toward +y and a quarter turn toward `out`."""
    c, d = at(t)
    n = normal(d, out)
    way = Yv * math.cos(angle) + n * math.sin(angle)
    return c + way * r, d, way


def band(p, at, t0, t1, a0, a1, r0, r1, wide, out, ch="Primary", steps=10, seed=1):
    """One broken band of the storm: a thick strip that winds around the shaft, with a pale lip on one edge, a line of light on
    the other, plates riveted onto it and a cut brass end."""

    def place(q):
        r = r0 + (r1 - r0) * q
        return spot(at, t0 + (t1 - t0) * q, a0 + (a1 - a0) * q, r, out)

    def strip(chan, lo, hi, z0, z1, cut, q0=0.0, q1=1.0, n_=steps, taper=True):
        rings = []
        for i in range(n_ + 1):
            q = i / n_
            c, d, way = place(q0 + (q1 - q0) * q)
            k = 0.55 if taper and i in (0, n_) else 1.0
            w = wide * k
            rings.append([tuple(c + d * w * a + way * b) for a, b in cut(lo, hi, z0, z1)])
        p.far.loft(chan, FLAT, rings)

    def broad(lo, hi, z0, z1):
        return (lo, z0 + 0.15), (lo + 0.07, z1), (hi - 0.07, z1), (hi, z0 + 0.15), (hi - 0.07, z0), (lo + 0.07, z0)

    def square(lo, hi, z0, z1):
        return (lo, z0), (lo, z1), (hi, z1), (hi, z0)

    strip(ch, -0.5, 0.5, -0.4, 0.45, broad)
    strip("Secondary", -0.66, -0.36, 0.1, 0.85, square, 0.04, 0.96, steps - 1)
    strip("Glow", 0.18, 0.34, 0.3, 0.95, square, 0.1, 0.9, steps - 3)
    for i, q in enumerate((0.2, 0.5, 0.8)):
        c, d, way = place(q)
        c2, _, _ = place(q + 0.04)
        along_ = (c2 - c).normalized()
        f = face(c + way * 0.3 - d * wide * 0.05, along_, d, way)
        p.far.loft("Accent" if i != 1 else "Secondary", f, [[(x, y, z) for x, y in box(-1.1, -wide * 0.22, 1.1, wide * 0.22, 0.3)] for z in (0.0, 0.72)])
        for x in (-0.6, 0.6):
            p.trim.bolt(f, x, 0, 0.72, 0.28, "Gold")
    for q, turn in ((0.0, -1), (1.0, 1)):
        c, d, way = place(q)
        drumlet(p.far, "Gold", c - d * wide * 0.42, c + d * wide * 0.42, 0.62, 4)
        p.trim.bolt(face(c + way * 0.6, d, way.cross(d), way), 0, 0, 0, 0.3, "Detail")
    for i in range(7):  # rows of rivets and fine ribs, close up only
        c, d, way = place(0.08 + 0.14 * i)
        p.trim.bolt(face(c + way * 0.45 - d * wide * 0.17, d, way.cross(d), way), 0, 0, 0, 0.22, "Detail")
    # A spoke that carries the band on the shaft.
    for q in (0.12, 0.88):
        c, d, way = place(q)
        axis, _ = at(t0 + (t1 - t0) * q)
        rod(p.far, axis + way * 1.6, c - way * 0.2, 0.5, "Hardware", "Gold", 9.0)


def rotor(p, at, t, r, out, blades=8, turn=0.0):
    """A ring of pitched vanes on the shaft."""
    c, d = at(t)
    n = normal(d, out)
    spun(p.far, "Hardware", c - d * 0.9, c + d * 0.9, [(0, r * 0.56), (0.2, r * 0.66), (0.8, r * 0.66), (1, r * 0.56)], 8)
    spun(p.far, "Gold", c - d * 0.3, c + d * 0.3, [(0, r * 0.74), (1, r * 0.74)], 8)
    for i in range(blades):
        a = TAU * (i + 0.5) / blades + turn
        way = Yv * math.cos(a) + n * math.sin(a)
        side = d.cross(way)
        rings = []
        for k, w, z in ((0.6, 0.55, 0.0), (1.0, 0.95, 0.3), (1.32, 0.45, 0.85)):
            q = c + way * r * k + d * z
            wide = (side + d * 0.55).normalized()
            flat = wide.cross(way).normalized()
            rings.append([tuple(q + wide * w * a_ + flat * 0.22 * b_) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        p.far.loft("Accent" if i % 2 else "Secondary", FLAT, rings)
    for i in range(6):
        a = TAU * i / 6
        way = Yv * math.cos(a) + n * math.sin(a)
        p.trim.bolt(face(c + d * 0.9 + way * r * 0.42, way, d.cross(way), d), 0, 0, 0, 0.24, "Detail")


def shaft(p, at, t0, t1, r0, r1, out, collars):
    """The pale light in the eye of the storm: a shaft in a cage of black bars with clamps."""
    rings = []
    for i in range(9):
        t = t0 + (t1 - t0) * i / 8
        r = (r0 + (r1 - r0) * i / 8) * (0.7 if i in (0, 8) else 1.0)
        rings.append([tuple(spot(at, t, TAU * k / 8, r, out)[0]) for k in range(8)])
    p.far.loft("Glow", FLAT, rings)
    for k in range(4):
        pts = [spot(at, t0 + (t1 - t0) * (0.03 + 0.94 * i / 4), TAU * (k + 0.5) / 4, (r0 + (r1 - r0) * i / 4) * 1.1, out)[0] for i in range(5)]
        pipe(p.far, "Hardware", pts, 0.38, 4, 1)
    for i, t in enumerate(collars):
        c, d = at(t)
        r = r0 + (r1 - r0) * (t - t0) / (t1 - t0)
        if i % 2 == 0:
            spun(p.far, "Accent", c - d * 0.6, c + d * 0.6, [(0, r * 1.22), (1, r * 1.22)], 8)
        spun(p.far, "Gold", c - d * 0.3, c + d * 0.3, [(0, r * 1.36), (1, r * 1.36)], 8)


def shards(p, centre, axis, radius, count, seed, start=0.0, size=1.0):
    """Pieces of the bands that have torn off and circle the leg."""
    d_ = random.Random(seed)
    centre, axis = V(centre), V(axis).normalized()
    w = axis.cross(Yv).normalized()
    for i in range(count):
        a = start + TAU * i / count
        k = size * d_.uniform(0.9, 1.2)
        rings, lips = [], []
        for j in range(5):
            b = a + (j - 2) * 0.1 * k
            out = Yv * math.cos(b) + w * math.sin(b)
            c = centre + out * radius + axis * (j - 2) * 0.45
            h = (0.45, 0.9, 1.0, 0.75, 0.2)[j] * k
            rings.append([tuple(c + axis * h * u + out * v) for u, v in ((-1, -0.3), (-1, 0.3), (1, 0.3), (1, -0.3))])
            lips.append([tuple(c + axis * h * u + out * v) for u, v in ((-1.3, -0.1), (-1.3, 0.5), (-0.75, 0.5), (-0.75, -0.1))])
        p.far.loft("Primary" if i % 2 else "Accent", FLAT, rings)
        p.far.loft("Secondary", FLAT, lips)


def end_cap(p, at, t, r):
    """The upper end of the shaft: a ribbed flange, a brass ring, vanes and a hub."""
    c, d = at(t)
    u = Yv
    w = d.cross(u).normalized()
    spun(p.far, "Accent", c - d * 0.9, c + d * 0.5, [(0, r * 0.75), (0.3, r), (1, r)], 8)
    spun(p.far, "Gold", c - d * 1.15, c - d * 0.7, [(0, r * 0.72), (1, r * 0.82)], 8)
    spun(p.far, "Hardware", c - d * 1.7, c - d * 1.05, [(0, r * 0.3), (0.5, r * 0.46), (1, r * 0.46)], 8)
    spun(p.far, "Glow", c - d * 1.95, c - d * 1.6, [(0, r * 0.14), (1, r * 0.22)], 6)
    for i in range(6):
        way = u * math.cos(TAU * i / 6) + w * math.sin(TAU * i / 6)
        f = face(c - d * 0.9 + way * r * 0.66, way, d.cross(way), -d)
        p.far.loft("Secondary" if i % 2 else "Primary", f, [[(x, y, z) for x, y in box(-r * 0.2, -0.36, r * 0.42, 0.36, 0.15)] for z in (0.0, 0.55)])
        p.trim.bolt(f, r * 0.14, 0, 0.55, 0.24, "Gold")


def flag(p, at):
    """The last band of the storm: a flat tail that leaves the shaft below the knee and leans up over it."""
    root, _, way = spot(at, 0.33, 0.5, 2.4, OUT)
    pts = [root, V((0.4, 3.6, 13.8)), V((-0.2, 2.2, 17.0)), V((1.3, 0.9, 19.4)), V((4.2, 0.5, 20.6))]
    path = curve(pts, 6)
    last = len(path) - 1

    def place(q):
        x = min(max(q, 0), 1) * last
        i = min(int(x), last - 1)
        c = path[i].lerp(path[i + 1], x - i)
        ahead = (path[min(i + 1, last)] - path[max(i - 1, 0)]).normalized()
        wide = Yv.cross(ahead).normalized()
        return c, ahead, wide, ahead.cross(wide).normalized()

    def width(q):
        return 2.3 - 0.9 * q * q

    def strip(chan, lo, hi, z0, z1, q0=0.0, q1=1.0, n_=8):
        rings = []
        for i in range(n_ + 1):
            q = q0 + (q1 - q0) * i / n_
            c, ahead, wide, flat = place(q)
            w = width(q)
            rings.append([tuple(c + wide * w * a + flat * b) for a, b in ((lo, z0), (lo, z1), (hi, z1), (hi, z0))])
        p.far.loft(chan, FLAT, rings)

    strip("Primary", -1.0, 1.0, -0.42, 0.42)
    strip("Secondary", -1.22, -0.78, -0.62, 0.62, 0.02, 0.97, 7)
    strip("Secondary", 0.78, 1.22, -0.62, 0.62, 0.02, 0.97, 7)
    strip("Glow", -0.13, 0.13, -0.72, 0.72, 0.08, 0.9, 6)
    for i, q in enumerate((0.22, 0.45, 0.68)):
        c, ahead, wide, flat = place(q)
        for s_ in (-1, 1):
            f = face(c + flat * s_ * 0.3, ahead, flat.cross(ahead) * s_, flat * s_)
            p.far.loft("Accent" if i != 1 else "Secondary", f, [[(x, y, z) for x, y in box(-0.75, -width(q) * 0.72, 0.75, width(q) * 0.72, 0.3)] for z in (0.0, 0.7)])
            for y in (-0.6, 0.6):
                p.trim.bolt(f, 0, y * width(q), 0.7, 0.28, "Gold")
    c, ahead, wide, flat = place(1.0)
    drumlet(p.far, "Gold", c - wide * 1.45, c + wide * 1.45, 0.66, 6)
    rod(p.far, at(0.33)[0] + way * 1.6, root, 0.6, "Hardware", "Gold", 9.0)


def thigh(p):
    mount(p)
    under_thigh(p)
    at = line([HIP + WAY * 2.6 + RISE * 1.3, HIP + WAY * 8.5 + RISE * 2.4, HIP + WAY * 13.5 + RISE * 2.2, KNEE - WAY * 1.8 + RISE * 1.1])
    shaft(p, at, 0.02, 0.98, 2.3, 2.1, RISE, (0.04, 0.5, 0.96))
    rotor(p, at, 0.2, 2.9, RISE, 6, 0.2)
    band(p, at, 0.16, 0.52, -0.9, 3.9, 4.3, 5.6, 3.3, RISE, seed=2)
    band(p, at, 0.5, 0.92, 2.4, 7.3, 5.6, 4.5, 3.6, RISE, seed=3)
    shards(p, at(0.5)[0] + RISE * 0.3, WAY, 7.2, 1, 3, 0.45, 1.1)


def shin(p):
    under_shin(p)
    at = line(BLADE, 14)
    shaft(p, at, 0.09, 0.98, 2.5, 2.2, OUT, (0.15, 0.23, 0.31, 0.51, 0.62, 0.7, 0.85, 0.95))
    end_cap(p, at, 0.09, 2.45)
    rotor(p, at, 0.51, 3.0, OUT, 6, 0.1)
    rotor(p, at, 0.775, 2.9, OUT, 6, 0.45)
    band(p, at, 0.3, 0.45, -0.9, 3.9, 5.2, 6.4, 2.3, OUT, steps=9)
    band(p, at, 0.57, 0.72, 2.2, 7.1, 6.5, 6.1, 2.5, OUT, steps=9)
    band(p, at, 0.82, 0.93, -0.5, 4.5, 5.4, 4.0, 2.0, OUT, steps=9)
    flag(p, at)
    for t in (0.44, 0.76):
        c, d = at(t)
        a = KNEE + SHIN * (c - KNEE).dot(SHIN)
        for s in (-1, 1):
            rod(p.far, a + Yv * s * 1.0, c + Yv * s * 1.4, 0.55, "Hardware", "Gold", 9.0)
    cuff(p)
    c, d = at(0.5)
    shards(p, c + normal(d) * 0.3, d, 7.7, 3, 5, 0.3, 1.25)


def foot(p):
    point(p, "Primary", "Accent")
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    # Two curled vanes on each side of the ankle.
    for s in (-1, 1):
        for a in (-1.25, 1.25):
            way = (out * math.sin(a) + d * math.cos(a)).normalized()
            q = ANKLE + way * 1.6 + Yv * s * 2.5
            pts = [q, q + way * 1.2 + Yv * s * 0.6 - d * 0.5, q + way * 1.6 - d * 1.8, q + way * 1.0 - d * 3.0]
            pipe(p.far, "Secondary", pts, lambda t: 0.75 - 0.65 * t, 4, 1)


def build():
    return build_leg("CataclysmQuadLeg3", PAINTS, thigh, shin, foot)
