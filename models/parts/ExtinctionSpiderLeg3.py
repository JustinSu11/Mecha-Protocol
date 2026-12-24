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


def vein(q, pts, r=0.34):
    """A thick burning crack that runs along edges of the rock."""
    pipe(q, "Glow", pts, lambda w: r * (0.55 + 0.45 * math.sin(math.pi * (0.1 + 0.8 * w))), 4, 1)


def boulder(q, t, at, sizes, t0, t1, thick, seed, plate=False, fork=False, gap=21, low=132):
    """Half a split boulder on each flank: a thick ragged shell of rock that floats off the core, with a gap on the crest where
    the fire shows and two thick burning veins along its edges. With `plate`, one slab of rusted iron crust lies on it. Without,
    a third vein splits its face from the lower one up to the top edge, with a `fork` on a wide one."""
    dice = random.Random(seed)
    humps = (0.3, 0.9, 1.25, 0.95, 0.35)
    for s in (1, -1):
        grid = []
        for i, hump in enumerate(humps):
            u = i / 4
            c, d, nn = ways(at, t0 + (t1 - t0) * u)
            a, b = sized(sizes, t0 + (t1 - t0) * u)
            lo = gap + (0, -5, 4, -4, 10)[i] + dice.uniform(-3, 3)
            hi = low * (0.72, 0.97, 1.0, 0.93, 0.72)[i] + dice.uniform(-6, 6)
            out, back = [], []
            for j in range(5):
                w = math.radians(lo + (hi - lo) * j / 4)
                way = nn * math.cos(w) + SIDE * s * math.sin(w)
                base = c + nn * math.cos(w) * (a + 0.35) + SIDE * s * math.sin(w) * (b + 0.35)
                much = thick * hump * (1.0 if 0 < j < 4 else 0.55) * dice.uniform(0.82, 1.14)
                out.append(base + way * much + d * dice.uniform(-0.35, 0.35))
                back.append(base)
            grid.append((out, back))
        rings = []
        for out, back in grid:
            ring_ = out + back[::-1]
            rings.append([tuple(p) for p in (ring_ if s > 0 else ring_[::-1])])
        q.loft("Primary", FLAT, rings)

        def out_(i, j, more, grid=grid):
            p, base = grid[i][0][j], grid[i][1][j]
            return p + (p - base).normalized() * more

        vein(q, [out_(i, 4, 0.05) for i in range(5)], 0.4)
        vein(q, [out_(3, j, 0.05) for j in range(5)], 0.36)
        if plate:  # one whole plate of rust, riveted on
            cells = [(1, 1), (2, 1), (2, 2), (2, 3), (1, 3), (1, 2)]
            mid = (out_(1, 2, 0) + out_(2, 2, 0)) / 2
            q.loft("Secondary", FLAT, [[tuple(mid.lerp(out_(i, j, h), 0.9)) for i, j in (cells if s > 0 else cells[::-1])] for h in (-0.25, 0.45)])
            for j in (1, 3):
                p = mid.lerp(out_(1, j, 0.45), 0.62)
                bolt(q, p, p - grid[1][1][j], 0.45, "Gold")
        else:
            vein(q, [out_(i, j, 0.05) for i, j in ((3, 2), (2, 2), (1, 1), (0, 1))], 0.38)
            if fork:
                vein(q, [out_(i, j, 0.05) for i, j in ((2, 2), (1, 3), (0, 3))], 0.36)
        p = at(t0 + (t1 - t0) * 0.5)[0]
        rod(q, "Detail", p, out_(2, 2, -thick * 0.7), 0.4, 5)


def rock(q, centre, way, long, high, wide, seed, veins=True, plate=False, slab=False, crest=False, belt=False):
    """One whole boulder: an uneven lump of charred rock, `long` to each side along `way`, with three burning veins along its
    edges. `crest` runs a fourth one along its top, and `belt` one around its near end. `slab` lays a second piece of rock over its near end, and the veins of both
    flanks run up around it to the crown."""
    centre, way = Vector(centre), Vector(way).normalized()
    up = way.cross(SIDE).normalized()
    if up.z < 0:
        up = -up
    dice = random.Random(seed)
    grid = []
    for x, k in ((-1.0, 0.45), (-0.68, 0.9), (0.0, 1.06), (0.64, 0.9), (1.0, 0.45)):
        ring_ = []
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            much = k * dice.uniform(0.86, 1.14)
            ring_.append(centre + way * (x * long + dice.uniform(-0.3, 0.3)) + up * math.sin(a) * high * much + SIDE * math.cos(a) * wide * much)
        grid.append(ring_)
    q.loft("Primary", FLAT, [[tuple(p) for p in r_] for r_ in grid])
    if veins:  # along the two lower flanks, and one over the top
        for k in (7, 4):
            vein(q, [grid[i][k] for i in (0, 1, 2, 3, 4)], 0.3)
        vein(q, [grid[3][i] for i in (7, 0, 1, 2, 3, 4)], 0.3)
    if crest:
        vein(q, [grid[i][k] for i, k in ((3, 2), (2, 1), (1, 2), (0, 1))], 0.3)
    if belt:
        vein(q, [grid[i][k] for i, k in ((2, 4), (1, 4), (0, 5), (0, 6), (1, 7), (2, 7))], 0.3)
    if slab:
        for k in ((4, 3, 2), (7, 0, 1)):
            vein(q, [grid[0][k[0]], grid[0][k[1]], grid[0][k[2]], grid[1][k[2]]], 0.36)
        mid, u = sum(grid[0], Vector()) / 8, SIDE
        w = way.cross(u).normalized()
        for ch, size, z0, z1 in (("Glow", 1.12, -0.6, 0.3), ("Primary", 1.0, 0.2, 1.05)):
            five = [mid + u * x * size + w * y * size for x, y in ((-1.7, -0.9), (0.2, -1.5), (1.5, -0.6), (1.2, 1.1), (-0.9, 1.4))]
            q.loft(ch, FLAT, [[tuple(mid.lerp(p, k) - way * z) for p in five[::-1]] for z, k in ((z0, 1.0), (z1, 0.8))])
    if plate:  # a slab of rusted iron crust on each upper flank
        for k in (0, 2):
            face_ = [grid[1][k], grid[2][k], grid[2][k + 1], grid[1][k + 1]]
            mid = sum(face_, Vector()) / 4
            out = (mid - centre).normalized()
            q.loft("Secondary", FLAT, [[tuple(mid.lerp(p, 0.82) + out * h) for p in (face_)] for h in (-0.3, 0.5)])
            for p in (face_[0], face_[2]):
                bolt(q, mid.lerp(p, 0.55) + out * 0.5, out, 0.45, "Gold")


def blade(q):
    """The wide burning blade between the bone and the boulders, with no gap to see through, barred with charred rock."""
    stations = []
    for i in range(7):
        u = i / 6
        stations.append((KNEE.lerp(ANKLE, 0.04 + 0.8 * u), BLADE(0.04 + 0.92 * u)[0]))
    for i in range(6):  # in short stretches, so that each cap stays flat
        q.loft("Glow", FLAT, [[tuple(p) for p in (a + SIDE * 0.92, b + SIDE * 0.92, b - SIDE * 0.92, a - SIDE * 0.92)]
                              for a, b in (stations[i], stations[i + 1])])
    for i in range(6):
        (a0, b0), (a1, b1) = stations[i], stations[i + 1]
        for s in (1, -1):
            y = SIDE * s * 1.0
            pts = [a0.lerp(a1, 0.3), a0.lerp(a1, 0.75), b0.lerp(b1, 0.5), b0.lerp(b1, 0.05)]
            q.loft("Primary", FLAT, [[tuple(p + y * k) for p in (pts if s > 0 else pts[::-1])] for k in (0.75, 1.25)])


def strap(q, t, at, sizes, tt, out=0.4):
    """An iron ring that holds the core between two boulders."""
    c, d, nn = ways(at, tt)
    a, b = sized(sizes, tt)
    collar(q, "Hardware", c, d, max(a, b) + out, 0.9, 8)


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
    # one glow line, seen in the dark gaps between three big boulders
    glow_core(q, at, [(0.9, 0.9), (1.1, 1.1), (0.9, 0.9)], 0.02, 0.98, (), ())
    for i, (u, long, high, wide) in enumerate(((0.16, 1.75, 2.0, 2.7), (0.5, 1.9, 2.45, 3.3), (0.84, 1.7, 2.1, 2.8))):
        c, d, nn = ways(at, u)
        rock(q, c + RISE * 0.5, d, long, high, wide, 40 + i, plate=i == 1, crest=i != 1)
    for u in (0.25, 0.75):
        saddle(q, t, HIP + WAY * (13.6 * u), at(u)[0], 0.7)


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
    glow_core(q, BLADE, [(b * 0.95, a * 1.0) for a, b in SIZES], 0.12, 0.99, (), ())
    blade(q)
    # Four split boulders that get smaller toward the point.
    for i, (t0, t1, thick) in enumerate(((0.22, 0.44, 2.5), (0.43, 0.63, 2.2), (0.62, 0.82, 1.9), (0.81, 1.0, 1.45))):
        boulder(q, t, BLADE, SIZES, t0, t1, thick, 7 + i * 3, plate=i % 2 == 0, fork=i == 1)
    for tt in (0.435, 0.625, 0.815):
        strap(q, t, BLADE, SIZES, tt)
    # The head is the biggest stone: it hangs over the knee.
    head = V(0.3, 0, 14.6)
    rock(q, head, V(1, 0, -0.42), 4.2, 4.3, 3.9, 5, plate=True, slab=True, crest=True)
    rock(q, V(-1.7, 0, 11.6), V(1, 0, 0.25), 2.1, 2.1, 2.7, 9, veins=False, belt=True)
    for side in (1, -1):
        crater(q, t, head + SIDE * side * 4.05 + V(0.2, 0, 0.2), SIDE * side, 1.7)
    cuff(q, t, "Secondary")
    for i, (x, y, z, size) in enumerate(((-6.4, 3.2, 14.6, 1.0), (9.8, -3.6, 12.0, 1.2), (13.2, 3.4, 4.4, 1.0))):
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
    return make("ExtinctionSpiderLeg3", PAINTS, SHINE, thigh, shin, foot, clean=True)
