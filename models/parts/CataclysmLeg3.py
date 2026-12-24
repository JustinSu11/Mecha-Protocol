"""Fire Dancer: a mech leg of burnt plum and copper blades that wind around a pink fire.

The bent two-legged shape follows the legs of Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5
(https://store.steampowered.com/app/784080) and MechWarrior Online (https://store.steampowered.com/app/342200).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from types import SimpleNamespace

from kit.remake import *  # noqa: F403
from parts.CataclysmLeg import (ANKLE, HIP, KNEE, V, Xv, Yv, Zv, assemble, claw, drum, hose, panel, pin, ram, rod, stud,
                                turntable)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#5e2148",  # burnt plum
    Secondary="#b95d26",  # copper
    Accent="#e6ad55",  # bright brass
    Hardware="#19151a",
    Detail="#968a90",
    Glow="#ff86ae",
)
GLOW = "#ff86ae"
PLAIN = 9100
# The paint is the light pink of the flame tongues. Everything else that glows is shaded down to a deeper pink.
TONGUES = []  # (point, thickness) along the tongues


def flames(point, _normal):
    q = Vector(point)
    if any(abs((q - t).length - r) < 0.09 for t, r in TONGUES):  # on the skin of a tongue
        return (1, 0.82, 0.86)
    k = min(max(0.5 + 1.3 * noise.noise(q * 0.55), 0), 1)
    return (0.22 + 0.68 * k, 0.01 + 0.13 * k, 0.06 + 0.33 * k)


SHADES = {f"Glow.{cap}": flames for cap in ("Thigh", "Shin", "Foot")}


def sample(table, t):
    x = min(max(t, 0), 1) * (len(table) - 1)
    i = min(int(x), len(table) - 2)
    return [a + (b - a) * (x - i) for a, b in zip(table[i], table[i + 1])]


def ribbon(p, shape, start, turn, wide, ch, trim, t0=0.0, t1=1.0, tongues=3):
    """One blade that winds around the fire. `shape(t)` gives (z, middle y, x radius, front radius, back radius) along the leg,
    from the top (0) to the bottom (1). The blade runs from angle `start` on by `turn`, and is pointed at both ends."""

    def spot(t, shift=0.0, lift=0.0):
        z, y, rx, rf, rb = sample(shape, t)
        a = start + turn * (t - t0) / (t1 - t0) + shift
        s, c = math.sin(a), math.cos(a)
        r = rf if c > 0 else rb
        out = V((s / max(rx, 0.1), c / max(r, 0.1), 0)).normalized()
        return V((s * rx, y + c * r, z)) + out * lift, out

    def band(part, channel, n, width, inner, outer, a, b, offset=0.0, ends=0.18):
        rings = []
        for i in range(n + 1):
            k = i / n
            t = a + (b - a) * k
            swell = max(ends, math.sin(math.pi * (0.06 + 0.86 * k)) ** 0.65)
            half = width * swell / 2
            z, y, rx, rf, rb = sample(shape, t)
            d = half / max((rx + rf + rb) / 3, 1.2)  # half the width as an angle
            row = []
            for u, lift in ((-1, inner), (-0.85, outer), (0, outer + 0.3), (0.85, outer), (1, inner), (0, inner - 0.25)):
                row.append(spot(t, offset * d + u * d, lift)[0])
            rings.append(row)
        part.loft(channel, FLAT, rings)

    band(p.far, ch, 7, wide, -0.3, 0.3, t0, t1)
    # A raised vein of the other metal along the blade.
    band(p.far, trim, 3, wide * 0.3, 0.45, 0.78, t0 + (t1 - t0) * 0.12, t1 - (t1 - t0) * 0.16, 0.45, 0.3)
    # Tongues of flame on the trailing edge.
    for i in range(tongues):
        k = (i + 1) / (tongues + 1)
        t = t0 + (t1 - t0) * k
        z, y, rx, rf, rb = sample(shape, t)
        d = wide / 2 / max((rx + rf + rb) / 3, 1.2)
        a, out = spot(t, -d * 0.7, 0.05)
        b = spot(t - (t1 - t0) * 0.06, -d * 1.45, 0.35)[0]
        c = spot(t - (t1 - t0) * 0.15, -d * 1.55, 0.55)[0]
        claw(p, trim, [a, b, c], [0.7, 0.5, 0.2], 4, 2)
    # Rivets along both edges, and short seams across.
    for i in range(7):
        k = 0.12 + 0.76 * i / 6
        t = t0 + (t1 - t0) * k
        z, y, rx, rf, rb = sample(shape, t)
        d = wide * math.sin(math.pi * (0.06 + 0.86 * k)) ** 0.65 / 2 / max((rx + rf + rb) / 3, 1.2)
        for u in (-0.62, -0.1):
            q, out = spot(t, u * d, 0.42)
            stud(p, q, out, 0.23, "Accent" if u < -0.5 else "Detail")
        if i in (1, 3, 5):
            pipe(p.trim, "Hardware", [spot(t, u * d, 0.42)[0] for u in (-0.85, -0.5, -0.2, 0.1)], 0.13, 6, 3)
    return spot


def brace(p, shape, t, spots, r=1.0):
    """A collar around the fire with an arm out to every blade that passes, so that the blades are held."""
    # Only close up: from far off, ties across the fire break into scraps.
    p = SimpleNamespace(far=p.trim, trim=p.trim)
    z, y, rx, rf, rb = sample(shape, t)
    c = V((0, y, z))
    spun(p.far, "Hardware", c - Zv * 0.4, c + Zv * 0.4, [(0, r * 0.9), (0.2, r), (0.8, r), (1, r * 0.9)], 10)
    ring_ = [c + V((math.sin(TAU * i / 8) * r * 1.55, math.cos(TAU * i / 8) * r * 1.55, 0)) for i in range(9)]
    pipe(p.trim, "Accent", ring_, 0.28, 8, 3)
    for spot in spots:
        end = spot(t)[0]
        rod(p, c.lerp(end, 0.08), end, 0.34, "Detail", 1.8)
        stud(p, c.lerp(end, 0.55) + Zv * 0.4, Zv, 0.24, "Accent")


def ember(p, at, size, seed, ch):
    """A loose flame of metal that dances around the leg, curled like a lick of fire, with fire in its fork."""
    at = V(at)
    size *= 1.18
    rnd = random.Random(seed)
    side = V((-at.y, at.x, 0)).normalized() * (1 if rnd.random() < 0.5 else -1)
    lean = side * size * 0.55

    def lick(o, k, c, r):
        pts = [o - Zv * size * 1.2 * k + lean * 0.5 * k, o - Zv * size * 0.45 * k - lean * 0.35 * k, o + Zv * size * 0.4 * k + lean * 0.3 * k,
               o + Zv * size * 1.35 * k - lean * 0.15 * k]
        claw(p, c, pts, [0.12, size * r, size * r * 0.62, 0.06], 4, 1)

    lick(at, 1.0, ch, 0.42)
    lick(at - lean * 0.75 + Zv * size * 0.1 - V((at.x, at.y, 0)).normalized() * 0.17, 0.68, "Accent", 0.32)
    inward = V((-at.x, -at.y, 0)).normalized()
    spun(p.far, "Glow", at + inward * size * 0.2 - Zv * size * 0.35, at + inward * size * 0.55 + Zv * size * 0.1, [(0, size * 0.28), (1, size * 0.08)], 5)


def fire(p, pts, radii, seed, sides=9):
    """The fire inside: a body of twisting ridges, fine enough to carry its clouds of light."""
    path = curve([V(q) for q in pts], 2)
    n = len(path) - 1
    rings = []
    for i, c in enumerate(path):
        t = i / n
        r = sample(radii, t)[0]
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        w = d.cross(Xv).normalized()
        u = w.cross(d)
        row = []
        for j in range(sides):
            a = TAU * j / sides
            q = r * (1 + 0.24 * math.sin(3 * a + t * 13 + seed) + (0.08 if j % 2 else -0.06))
            row.append(tuple(c + u * math.cos(a) * q + w * math.sin(a) * q))
        rings.append(row)
    p.far.loft("Glow", FLAT, rings)


def blaze(p, pts, radii, seed, licks):
    """What makes the pink read as fire: a dark spine with ribs that hold it, and light tongues that rise between them."""
    path = curve([V(q) for q in pts], 2)
    n = len(path) - 1

    def skin(t, a, lift):
        """A point on the fire, `lift` over its skin, at a share of the way down and an angle from the front."""
        x = min(max(t, 0), 1) * n
        i = min(int(x), n - 1)
        c = path[i].lerp(path[i + 1], x - i)
        d = (path[i + 1] - path[i]).normalized()
        w = d.cross(Xv).normalized()
        w = w if w.y > 0 else -w
        u = w.cross(d)
        u = u if u.x > 0 else -u
        r = sample(radii, t)[0] * (1 + 0.24 * abs(math.sin(3 * a + t * 13 + seed))) + lift
        return c + u * math.sin(a) * r + w * math.cos(a) * r

    spine = [skin(t, 0.45, 0.12) for t in (0.1, 0.3, 0.52, 0.72, 0.9)]
    pipe(p.far, "Hardware", spine, 0.36, 4, 1)
    for t in (0.26, 0.58, 0.74) if len(licks) > 4 else (0.42, 0.74):
        rib = [skin(t + abs(a - 0.45) * 0.035, a, 0.1) for a in (-1.35, -0.3, 0.8, 1.9)]
        pipe(p.far, "Hardware", rib, 0.28, 4, 1)
        stud(p, skin(t, 0.45, 0.5), skin(t, 0.45, 1) - skin(t, 0.45, 0), 0.28, "Accent")
    for t, a, long in licks:
        tongue = [skin(t, a, -0.1), skin(t - long * 0.34, a + 0.26, 0.95), skin(t - long * 0.68, a + 0.3, 1.05), skin(t - long, a + 0.08, 1.0)]
        thick = [0.75, 0.8, 0.45, 0.08]
        # Far off it is seen as the plain shape, close up as the round one of `claw`: both get the light.
        for smooth, k in ((2, 0.96), (5, 1.02)):
            line = curve(tongue, smooth)
            for i, q in enumerate(line):
                TONGUES.append((q, sample([(x,) for x in thick], i / (len(line) - 1))[0] * k))
        claw(p, "Glow", tongue, thick, 3, 2)


THIGH = [  # z, middle y, x radius, front radius, back radius
    (22.0, 0.0, 2.4, 3.0, 2.8), (18.0, 0.6, 3.8, 3.8, 3.8), (13.0, 1.2, 4.2, 4.1, 4.1), (8.0, 1.9, 3.4, 3.7, 3.4), (3.4, 2.4, 2.3, 3.0, 2.0)]
SHIN = [
    (-1.4, 2.2, 2.4, 2.7, 2.6), (-5.0, 1.5, 3.8, 3.8, 4.2), (-9.0, 0.6, 4.1, 4.0, 4.4), (-13.0, -0.6, 3.5, 3.4, 3.8), (-16.6, -2.0, 1.9, 2.0, 2.0)]


def thigh(p):
    turntable(p)
    for s in (-1, 1):
        panel(p.far, "Hardware", [(s * 2.2, y, z) for y, z in ((-2.6, 23.0), (1.4, 23.0), (0.2, 18.2), (-2.6, 18.2))], (s, 0, 0), 0.9, 0.2)
        stud(p, (s * 3.1, -0.6, 21.8), (s, 0, 0), 0.34)
    drum(p, HIP, 2.8, 4.3)
    fire(p, [(0, 0.2, 20.0), (0, 0.6, 17.0), (0, 1.2, 13.0), (0, 1.9, 8.0), (0, 2.5, 3.0)], [(1.0,), (2.0,), (2.4,), (1.7,), (0.6,)], 1)
    blaze(p, [(0, 0.2, 20.0), (0, 0.6, 17.0), (0, 1.2, 13.0), (0, 1.9, 8.0), (0, 2.5, 3.0)], [(1.0,), (2.0,), (2.4,), (1.7,), (0.6,)], 1,
          [(0.42, -0.35, 0.22), (0.55, 1.1, 0.24), (0.72, 0.0, 0.26), (0.84, 0.95, 0.2), (0.5, -1.4, 0.2), (0.34, 1.7, 0.18)])
    spots = []
    # The long leaf in front, the longest of all, from the hip down past the thigh.
    spots.append(ribbon(p, THIGH, -0.75, 1.25, 5.6, "Primary", "Secondary", 0.0, 1.0, 2))
    spots.append(ribbon(p, THIGH, 1.15, 1.7, 4.4, "Secondary", "Primary", 0.02, 0.9, 2))
    spots.append(ribbon(p, THIGH, 2.9, 1.6, 4.8, "Primary", "Accent", 0.05, 0.96, 2))
    spots.append(ribbon(p, THIGH, 4.4, 1.3, 3.8, "Secondary", "Accent", 0.0, 0.84, 2))
    brace(p, THIGH, 0.3, spots, 1.3)
    brace(p, THIGH, 0.68, spots, 1.2)
    for s in (-1, 1):
        rod(p, (s * 1.7, 0.2, 18.6), (s * 1.5, 2.6, 1.6), 0.55, "Hardware", 2.2)
        hose(p, [(s * 1.8, -2.6, 17.6), (s * 2.6, -3.6, 11.0), (s * 2.4, -2.4, 6.0), (s * 1.8, 0.4, 2.4)], 0.36)
    pin(p, 3.0, 2.4, 3.0, 0.65)
    # The ram behind the thigh.
    pin(p, 18.0, -4.6, 2.2, 0.7)
    pin(p, 6.0, -2.6, 2.2, 0.7)
    for s in (-1, 1):
        rod(p, (s * 1.5, -1.6, 19.0), (s * 1.5, -4.6, 18.0), 0.55, "Hardware")
        rod(p, (s * 1.5, 1.2, 8.0), (s * 1.5, -2.6, 6.0), 0.55, "Hardware")
        ram(p, (s * 1.25, -4.9, 18.2), (s * 1.25, -3.0, 6.0), 0.8)
    ember(p, (-3.9, 4.8, 20.0), 1.5, 1, "Secondary")
    ember(p, (4.3, -5.0, 15.6), 1.7, 2, "Primary")
    ember(p, (-3.9, -5.8, 8.6), 1.5, 3, "Secondary")
    ember(p, (3.9, 5.8, 5.0), 1.35, 4, "Primary")


def shin(p):
    drum(p, KNEE, 2.7, 3.9)
    fire(p, [(0, 2.3, -1.0), (0, 1.6, -5.0), (0, 0.6, -9.0), (0, -0.6, -13.0), (0, -2.2, -17.2)], [(0.9,), (2.1,), (2.4,), (1.8,), (0.7,)], 3)
    blaze(p, [(0, 2.3, -1.0), (0, 1.6, -5.0), (0, 0.6, -9.0), (0, -0.6, -13.0), (0, -2.2, -17.2)], [(0.9,), (2.1,), (2.4,), (1.8,), (0.7,)], 3,
          [(0.55, -0.2, 0.24), (0.72, 0.95, 0.26), (0.88, -0.8, 0.22)])
    # The knee guard: a tongue of flame that hooks down, with two smaller ones beside it.
    for x, k, ch, inner in ((0.0, 1.0, "Secondary", "Primary"), (-2.2, 0.72, "Primary", "Secondary"), (2.2, 0.72, "Primary", "Secondary")):
        shape = [(-0.55, 1.0), (0.55, 1.0), (1.3, 0.1), (0.75, -1.0), (0.05, -2.0), (-0.75, -0.9), (-1.3, 0.1)]
        y = 6.1 if x == 0 else 5.2
        panel(p.far, ch, [(x + a * 1.9 * k, y, 0.8 + b * 2.9 * k) for a, b in shape], (0, 1, 0), 0.9, 0.3)
        panel(p.far, inner, [(x + a * 0.9 * k, y + 0.8, 1.1 + b * 1.9 * k) for a, b in shape], (0, 1, 0), 0.5, 0.18)
        for b in (0.55, -0.55):
            stud(p, (x, y + 1.3, 1.1 + b * 1.9 * k), (0, 1, 0), 0.3, "Accent")
        rod(p, (x * 0.6, 3.0, 1.6), (x * 0.95, y + 0.2, 1.8), 0.5, "Hardware")
    spots = []
    for start, ch, trim in ((-0.9, "Primary", "Secondary"), (1.2, "Secondary", "Primary"), (3.3, "Primary", "Accent")):
        spots.append(ribbon(p, SHIN, start, 2.5, 4.6, ch, trim, 0.0, 1.0, 2))
    spots.append(ribbon(p, SHIN, 5.0, 1.8, 2.9, "Secondary", "Accent", 0.18, 0.82, 2))
    brace(p, SHIN, 0.3, spots[:3], 1.3)
    brace(p, SHIN, 0.7, spots[:3], 1.2)
    for s in (-1, 1):
        rod(p, (s * 1.8, 1.8, -1.0), (s * 1.3, -2.2, -17.0), 0.55, "Hardware", 2.2)
        hose(p, [(s * 2.4, -0.6, -0.8), (s * 2.8, -3.4, -5.0), (s * 2.2, -4.4, -11.0), (s * 1.6, -3.8, -16.6)], 0.34)
    # The ram behind the shin.
    pin(p, -3.4, -3.8, 1.8, 0.7)
    pin(p, -15.8, -4.9, 1.8, 0.7)
    for s in (-1, 1):
        rod(p, (s * 1.0, 0.8, -1.8), (s * 1.0, -3.8, -3.4), 0.55, "Hardware")
        rod(p, (s * 1.0, -2.4, -16.4), (s * 1.0, -4.9, -15.8), 0.55, "Hardware")
    ram(p, (0, -3.9, -3.4), (0, -5.2, -15.8), 1.0)
    ember(p, (-3.9, 5.2, -5.6), 1.4, 5, "Primary")
    ember(p, (4.1, 5.0, -12.4), 1.55, 6, "Secondary")
    ember(p, (-3.8, -5.8, -13.6), 1.4, 7, "Primary")
    ember(p, (3.9, -6.0, -2.0), 1.25, 8, "Secondary")


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 1.8, 3.0)
    fire(p, [(0, -2.2, -20.2), (0, 0.2, -21.6), (0, 2.6, -22.6)], [(1.1,), (1.5,), (0.7,)], 5, 8)

    def blade(sections, ch):
        """A pointed shoe: (y, middle x, half width, bottom z, top z) stations."""
        rings = []
        for y, x, w, lo, hi in sections:
            m = lo + (hi - lo) * 0.55
            rings.append([(x - w * 0.7, y, lo), (x + w * 0.7, y, lo), (x + w, y, m), (x + w * 0.45, y, hi), (x - w * 0.45, y, hi), (x - w, y, m)])
        p.loft(ch, FLAT, rings)

    # The long toe of a dancer, up on its point.
    p.far.horn("Hardware", [(0, -1.8, -21.0), (0, 2.6, -23.0), (0, 7.3, -24.3)], [1.6, 1.3, 0.5], 6, 0.75)
    blade([(-1.0, 0, 1.6, -22.0, -19.6), (1.8, 0, 2.7, -23.6, -20.7), (4.6, 0, 2.1, -24.6, -22.3), (8.0, 0, 0.2, -25.0, -24.4)], "Primary")
    panel(p.far, "Secondary", [(-1.25, 0.6, -20.0), (1.25, 0.6, -20.0), (1.35, 3.4, -21.5), (0, 6.3, -23.2), (-1.35, 3.4, -21.5)], (0, 0.45, 1), 0.55, 0.16)
    for x, y, z in ((-0.7, 1.4, -19.85), (0.7, 1.4, -19.85), (0, 3.7, -21.1)):
        stud(p, (x, y, z), (0, 0.45, 1), 0.3, "Accent")
    claw(p, "Accent", [(0, 5.6, -23.2), (0, 7.2, -24.0), (0, 8.0, -24.9)], [0.55, 0.35, 0.06], 5, 1)
    # A petal on each side widens the step.
    for s in (-1, 1):
        claw(p, "Hardware", [(s * 1.2, -1.4, -21.6), (s * 3.4, 0.2, -23.0), (s * 4.6, 2.2, -24.4)], [0.9, 0.7, 0.3], 5, 1)
        blade([(-2.2, s * 2.6, 0.6, -22.6, -21.0), (0.4, s * 3.9, 1.3, -24.2, -21.6), (2.6, s * 4.6, 1.1, -25.0, -23.0), (5.0, s * 4.7, 0.15, -25.0, -24.6)], "Secondary")
        panel(p.far, "Primary", [(s * 3.2, -0.6, -21.6), (s * 4.6, 0.4, -21.85), (s * 5.1, 2.2, -22.95), (s * 3.9, 2.0, -22.75)], (s * 0.2, 0.4, 1), 0.45, 0.14)
        stud(p, (s * 4.25, 1.0, -21.55), (s * 0.2, 0.4, 1), 0.3, "Accent")
        ram(p, (s * 1.7, 2.2, -20.8), (s * 1.7, -1.4, -18.0), 0.5)
        rod(p, (s * 2.2, -1.6, -20.4), (s * 2.2, -2.6, -18.8), 0.45, "Hardware")
    # The high thin heel.
    claw(p, "Hardware", [(0, -2.6, -20.0), (0, -5.0, -21.6), (0, -6.4, -24.9)], [1.3, 0.95, 0.4], 6, 2)
    blade([(-7.4, 0, 0.3, -24.2, -23.4), (-5.6, 0, 1.4, -23.0, -21.0), (-3.4, 0, 1.7, -21.6, -19.4), (-2.2, 0, 1.0, -21.0, -19.2)], "Secondary")
    for y, z in ((-5.2, -20.9), (-3.8, -19.75)):
        stud(p, (0, y, z), (0, -0.55, 0.83), 0.3, "Accent")


def build():
    return assemble("CataclysmLeg3", PAINTS, thigh, shin, foot)
