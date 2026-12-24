"""Impact Crawler: a spider leg whose blade is a row of split meteor boulders, charred iron rock that floats off a burning orange core, with a great crater head over the knee and a ribbed iron stake for a foot.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmSpiderLeg import bone, frame_
from parts.ExtinctionSpiderLeg import cloudy, glow_core, inside, ways
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, bolt, collar, cuff, drum, lathe,
    line, make, rod, saddle, shin_rams, sized)

GRADE = "Extinction"
PAINTS = dict(
    Primary="#453c39",  # charred rock
    Secondary="#7c432c",  # rusted iron crust
    Gold="#b07c46",  # heat bronze
    Ivory="#dcb78a",  # ash pale
    Hardware="#141212",
    Detail="#737478",
    Glow="#ff7416",
)
GLOW = "#ff7416"
PLAIN = 9000
SHINE = dict(Primary=(0.5, 0.55), Secondary=(0.6, 0.45), Gold=(0.9, 0.32), Ivory=(0.1, 0.55), Hardware=(0.55, 0.38), Detail=(0.85, 0.34))
SHADES = cloudy(GLOW, [(0.22, 0.02, 0.0), (0.55, 0.08, 0.0), (0.95, 0.22, 0.0), (1.0, 0.48, 0.02), (1.0, 0.8, 0.25)])

BLADE = line([(-1.0, 14.4), (2.6, 12.2), (5.9, 7.0), (8.5, 0.8), (10.3, -5.0), (11.4, -9.6)], 8)
# Half sizes of the hot core: in the side view, across the leg.
SIZES = [(1.4, 1.5), (1.9, 2.1), (1.9, 2.2), (1.7, 2.0), (1.4, 1.7), (1.0, 1.3)]


def boulder(q, t, at, sizes, t0, t1, thick, seed, ch="Primary", crust="Secondary", gap=13, low=132, grow=1.0):
    """Half a split boulder on each flank: a thick ragged shell of rock that floats off the core, with a gap on the crest where
    the fire shows, a raised iron crust plate, a burning crack with iron staples across it and a few studs."""
    dice = random.Random(seed)
    humps = (0.2, 0.9, 1.28, 0.95, 0.25)
    for s in (1, -1):
        grid = []
        for i, hump in enumerate(humps):
            u = i / 4
            c, d, nn = ways(at, t0 + (t1 - t0) * u)
            a, b = sized(sizes, t0 + (t1 - t0) * u)
            lo = gap + (0, -5, 4, -4, 10)[i] + dice.uniform(-3, 3)
            hi = low * (0.7, 0.97, 1.0, 0.93, 0.68)[i] + dice.uniform(-6, 6)
            out, back = [], []
            for j in range(5):
                w = math.radians(lo + (hi - lo) * j / 4)
                way = nn * math.cos(w) + SIDE * s * math.sin(w)
                base = c + nn * math.cos(w) * (a + 0.35) + SIDE * s * math.sin(w) * (b + 0.35)
                much = thick * grow * hump * (1.0 if 0 < j < 4 else 0.55) * dice.uniform(0.82, 1.14)
                out.append(base + way * much + d * dice.uniform(-0.35, 0.35))
                back.append(base)
            grid.append((out, back))
        rings = []
        for out, back in grid:
            ring_ = out + back[::-1]
            rings.append([tuple(p) for p in (ring_ if s > 0 else ring_[::-1])])
        q.loft(ch, FLAT, rings)

        def on(i, j, more=0.0, grid=grid):
            """A point on the outer face: station i and step j, both from 0 to 4."""
            a_, b_ = min(int(i), 3), min(int(j), 3)
            x, y = i - a_, j - b_
            p = grid[a_][0][b_].lerp(grid[a_ + 1][0][b_], x).lerp(grid[a_][0][b_ + 1].lerp(grid[a_ + 1][0][b_ + 1], x), y)
            base = grid[a_][1][b_].lerp(grid[a_ + 1][1][b_], x).lerp(grid[a_][1][b_ + 1].lerp(grid[a_ + 1][1][b_ + 1], x), y)
            way = (p - base).normalized()
            return p + way * more, way

        # the crust plate, riveted on
        corners = [(0.8, 1.2), (2.2, 0.8), (3.3, 1.5), (2.7, 2.7), (1.3, 2.5)]
        q.loft(crust, FLAT, [[tuple(on(i, j, h)[0]) for i, j in (corners if s > 0 else corners[::-1])] for h in (-0.3, 0.42)])
        for i, j in ((1.3, 1.6), (2.8, 1.7)):
            p, way = on(i, j, 0.4)
            bolt(q if i < 2 else t, p, way, 0.4, "Gold")
        # the crack under the plate, and two staples across it
        pts = [on(i, j, 0.04)[0] for i, j in ((0.2, 3.3), (1.1, 3.05), (1.9, 3.6), (2.7, 3.15), (3.7, 3.45))]
        pipe(q, "Glow", pts, lambda w: 0.18 + 0.36 * math.sin(math.pi * (0.1 + 0.8 * w)), 3, 1)
        for i in (1.45, 2.4):
            a_, b_ = on(i, 2.75, 0.2)[0], on(i, 3.95, 0.2)[0]
            pipe(q if i < 2 else t, "Detail", [a_, on(i, 3.35, 0.55)[0], b_], 0.24, 4, 1)
        pipe(q, "Glow", [on(i, j, 0.03)[0] for i, j in ((2.0, 0.0), (2.7, 0.8), (3.5, 0.55))], lambda w: 0.4 - 0.28 * w, 3, 1)
        p = at(t0 + (t1 - t0) * 0.5)[0]
        rod(q, "Detail", p, on(2, 2, -thick * grow * 0.7)[0], 0.4, 5)


def strap(q, t, at, sizes, tt, out=0.4):
    """An iron ring that holds the core between two boulders."""
    c, d, nn = ways(at, tt)
    a, b = sized(sizes, tt)
    collar(q, "Hardware", c, d, max(a, b) + out, 0.9, 8)
    collar(q, "Gold", c, d, max(a, b) + out + 0.22, 0.3, 8)
    for s in (1, -1):
        bolt(t, c + SIDE * s * (b + out + 0.2), SIDE * s, 0.42, "Detail")


def crater(q, t, at, out, r):
    """An impact crater: a ring of broken rock around a molten eye."""
    at, out = Vector(at), Vector(out).normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    lathe(q, "Hardware", at - out * 0.5, at + out * 0.3, [(0, r * 1.05), (1, r * 0.95)], 8)
    lathe(q, "Glow", at + out * 0.2, at + out * 0.55, [(0, r * 0.62), (1, r * 0.34)], 8)
    for i in range(7):
        a = TAU * i / 7 + 0.3
        way = u * math.cos(a) + v * math.sin(a)
        side = out.cross(way)
        h = (1.0, 0.6, 0.85)[i % 3]
        q.loft("Secondary" if i % 2 else "Primary", FLAT, [
            [tuple(at + way * r * k + side * r * w * wide + out * z * tall) for w, z in ((-0.38, -0.2), (0.38, -0.2), (0.14, h), (-0.14, h))]
            for k, wide, tall in ((0.7, 0.9, 1.0), (1.0, 1.0, 1.15), (1.55, 0.2, 0.3))])


def meteor(q, at, way, size, seed):
    """A small stone that circles the leg, burning on the side it comes from."""
    at, way = Vector(at), Vector(way).normalized()
    dice = random.Random(seed)
    u = way.orthogonal().normalized()
    v = way.cross(u)
    q.loft("Primary", FLAT, [[tuple(at + way * h * size + (u * math.cos(TAU * i / 5) + v * math.sin(TAU * i / 5)) * r * size * dice.uniform(0.8, 1.2))
                              for i in range(5)] for h, r in ((-0.8, 0.35), (-0.1, 0.9), (0.75, 0.55))])
    lathe(q, "Glow", at - way * size * 0.7, at - way * size * 2.1, [(0, size * 0.42), (1, 0.04)], 5)
    q.loft("Secondary", FLAT, [[tuple(at + way * h * size + (u * math.cos(TAU * i / 4) + v * math.sin(TAU * i / 4)) * r * size) for i in range(4)]
                               for h, r in ((0.6, 0.62), (1.05, 0.2))])


def thigh(q, t):
    frame_(q, t)
    at = line([HIP + WAY * 2.2 + RISE * 0.9, HIP + WAY * 6.8 + RISE * 1.6, HIP + WAY * 12.0 + RISE * 0.9])
    sizes = [(1.0, 1.4), (1.6, 2.2), (1.0, 1.4)]
    glow_core(q, at, [(b * 0.95, a * 1.0) for a, b in sizes], 0.04, 0.96, (), ())
    for i, (t0, t1) in enumerate(((0.0, 0.33), (0.33, 0.67), (0.66, 1.0))):
        boulder(q, t, at, sizes, t0, t1, 1.5, 40 + i, "Primary", "Secondary", 16, 124,
                1.12 if i == 1 else 1.0)
    for tt in (0.335, 0.665):
        strap(q, t, at, sizes, tt, 0.35)
    for u in (0.25, 0.75):
        saddle(q, t, HIP + WAY * (13.6 * u), at(u)[0], 0.7)
    for u in (0.12, 0.34, 0.56, 0.78):  # burnt iron ribs under the thigh
        c, d, nn = ways(at, u)
        a = sized(sizes, u)[0]
        beam(q, "Hardware", c - nn * a - d * 0.4, c - nn * a + d * 0.4, 2.0, 0.4, 0.15)
        for s in (1, -1):
            bolt(t, c - nn * a + SIDE * s * 2.0, SIDE * s, 0.34, "Gold")


def knee(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Secondary")
    for s in (1, -1):
        crater(q, t, KNEE + SIDE * s * 4.5, SIDE * s, 2.2)


def shin(q, t):
    knee(q, t)
    bone(q, t)
    shin_rams(q)
    for a, tt in ((KNEE + V(0.2, 0, 0.8), 0.12), (KNEE + SHIN * 6.5, 0.42), (KNEE + SHIN * 13.0, 0.64), (KNEE + SHIN * 19.5, 0.9)):
        saddle(q, t, a, BLADE(tt)[0], 0.8)
    glow_core(q, BLADE, [(b * 0.95, a * 1.0) for a, b in SIZES], 0.01, 0.99, (), ())
    # The head over the knee is the biggest stone, then they get smaller toward the point.
    for i, (t0, t1, thick, low) in enumerate(((0.0, 0.29, 2.5, 140), (0.28, 0.48, 2.0, 132), (0.48, 0.67, 1.85, 132), (0.67, 0.84, 1.65, 130),
                                              (0.84, 1.0, 1.35, 128))):
        boulder(q, t, BLADE, SIZES, t0, t1, thick, 7 + i * 3, "Primary", "Secondary", 21, low)
    for tt in (0.285, 0.48, 0.67, 0.84):
        strap(q, t, BLADE, SIZES, tt)
    for tt in (0.15, 0.385, 0.575, 0.755):  # thin hoops that cross the fire between two straps
        c, d, nn = ways(BLADE, tt)
        collar(q, "Hardware", c, d, max(sized(SIZES, tt)) + 0.3, 0.5, 8)
    c, d, nn = ways(BLADE, 0.14)
    for s in (1, -1):
        crater(q, t, c + SIDE * s * 4.45 + nn * 0.4, SIDE * s + nn * 0.12, 1.5)
    # the two great horns of the head, burnt pale
    for u, long, lean in ((0.03, 4.4, 0.1), (0.17, 3.6, 0.75)):
        c, d, nn = ways(BLADE, u)
        way = (-d * math.cos(lean) + nn * math.sin(lean)).normalized()
        root = c + nn * (sized(SIZES, u)[0] + 1.3)
        pipe(q, "Ivory", [root - way * 0.4, root + way * long * 0.55 + nn * 0.25, root + way * long], lambda x: (0.95, 0.6, 0.06)[round(x * 2)], 5, 1)
        collar(q, "Hardware", root + way * 0.5, way, 1.15, 0.8, 7)
    cuff(q, t, "Secondary")
    for i, (x, y, z, size) in enumerate(((-6.4, 3.2, 14.6, 1.0), (9.8, -3.6, 12.0, 1.2), (13.2, 3.4, 4.4, 1.0), (-4.6, -3.8, 17.0, 0.75), (13.6, -3.0, -3.4, 0.8))):
        meteor(q, V(x, y, z), V(0.35, 0, -1), size, 11 + i)
    inside(q, t)


def foot(q, t):
    """The ankle drum, and a ribbed iron stake with molten grooves down to the point, braced by three rock fins."""
    drum(q, t, ANKLE, 1.85, 3.0, "Secondary")
    d = (TIP - ANKLE).normalized()
    out = V(-d.z, 0, d.x)
    long = (TIP - ANKLE).length

    def on(u):
        return ANKLE + d * u

    pipe(q, "Hardware", [on(0.6), on(2.6), on(4.6), on(long - 0.3)], lambda u: (1.5, 1.35, 1.0, 0.1)[round(u * 3)], 8, 1)
    for u, r, ch in ((2.1, 2.3, "Detail"), (3.45, 1.95, "Gold"), (4.65, 1.5, "Detail")):
        collar(q, ch, on(u), d, r, 0.55, 10)
        collar(q, "Glow", on(u + 0.55), d, r * 0.72, 0.5, 8)
    lathe(q, "Gold", on(long - 1.6), on(long), [(0, 0.8), (1, 0.05)], 8)
    for way, size in ((out, 1.0), (SIDE, 0.9), (-SIDE, 0.9)):
        side = d.cross(way).normalized()
        rings = []
        for u, off, w, th in ((0.9, 1.7, 0.6, 0.35), (2.3, 2.55, 0.95, 0.6), (4.0, 2.2, 0.6, 0.45), (5.6, 0.9, 0.08, 0.08)):
            p = on(u) + way * off * size
            rings.append([tuple(p + side * w * x + way * th * y) for x, y in ((-1, 0), (-0.5, 0.8), (0.4, 1.0), (1, 0), (0, -0.8))])
        q.loft("Primary", FLAT, rings)
        pipe(q, "Glow", [on(1.6) + way * 2.6 * size, on(2.6) + way * 3.05 * size, on(3.6) + way * 2.75 * size], 0.18, 3, 1)
        bolt(q, on(2.3) + way * 3.0 * size + side * 0.4, way, 0.36, "Gold")
    inside(q, t)


def build():
    return make("ExtinctionSpiderLeg3", PAINTS, SHINE, thigh, shin, foot)
