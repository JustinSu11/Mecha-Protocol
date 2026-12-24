"""Last Ember: a burnt out leg of black slabs that float off a heart of glowing coal, with heat in every crack and at every edge.

The broken crust with fire at its seams follows cooling lava (https://volcanoes.usgs.gov/volcanic-hazards/lava-flows). The leg
follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionQuadLeg import (
    ANKLE, FRONT, HIP, KNEE, RISE, SHIN, WAY, Xv, Yv, Zv, V, bar, core, cuff, frame_shin, frame_thigh, line, make,
    meshes, on, point, rivet_, rod, shades, taper, up,
)  # fmt: skip

GRADE = "Extinction"
PAINTS = dict(
    Primary="#2e2826",  # charred black
    Secondary="#80705f",  # ash
    Accent="#b4653a",  # scorched copper
    Hardware="#141519",
    Detail="#686c73",
    Glow="#ff7a22",
)
GLOW = "#ff7a22"
PLAIN = 8600
MESHES = meshes()
SHADES = shades([(0.22, 0.02, 0.0), (0.6, 0.09, 0.0), (0.95, 0.3, 0.0), (1.0, 0.55, 0.05), (1.0, 0.85, 0.35)], GLOW, 0.5)


def slab_(p, a, b, out, wide, thick=1.6, ch="Primary", plate=True, crack=1, strap=False, back=False, second=False, seam=False):
    """A crooked burnt slab from a to b that looks `out`: a glowing underside that shows as a hot rim around it, broken edges,
    an ash plate riveted on, a crack with fire in it and two copper claws that hold it."""
    a, b, out = V(a), V(b), V(out).normalized()
    d = (b - a).normalized()
    out = (out - d * out.dot(d)).normalized()
    side = d.cross(out)
    long = (b - a).length
    #  (how far along, how wide to the left, how wide to the right)
    shape = ((0.0, 0.55, 0.35), (0.12, 0.92, 0.8), (0.36, 0.8, 1.0), (0.76, 1.12, 0.9), (0.9, 0.9, 1.04), (1.0, 0.5, 0.64))

    def ring_(u, lo, hi, k, low, high):
        c = a + d * long * u
        swell = 1.0 + 0.3 * u * u
        high *= swell if high > 0.5 else 1
        return [tuple(c + side * wide * x * k + out * z) for x, z in (
            (-lo, low), (-lo, high * 0.45), (-lo * 0.62, high * 0.9), (0, high), (hi * 0.6, high * 0.86), (hi, high * 0.4), (hi, low))]

    p.far.loft(ch, FLAT, [ring_(u, lo, hi, 1.0, 0.0, thick) for u, lo, hi in shape])
    p.far.loft("Glow", FLAT, [ring_(u * 0.94 + 0.03, lo, hi, 1.035, -0.4, 0.25) for u, lo, hi in shape])

    # The back of the slab: a dark iron liner with two ribs, so the fire only shows as a rim.
    if crack:
        p.far.loft("Hardware", FLAT, [ring_(u, lo, hi, 0.82, -0.75, -0.2) for u, lo, hi in (shape[1], shape[4])])
        for u in (0.3, 0.66):
            spun(p.trim, "Detail", a + d * long * u - side * wide * 0.7 - out * 0.7, a + d * long * u + side * wide * 0.7 - out * 0.7, [(0, 0.36), (1, 0.36)], 6)

    if back:  # seen from behind above the knee: an ash hatch and two copper bands close the back
        rings = []
        for u, w in ((0.24, 0.4), (0.4, 0.62), (0.66, 0.66), (0.8, 0.46)):
            c = a + d * long * u
            rings.append([tuple(c + side * wide * x * w - out * h) for x, h in ((-1, 0.7), (-0.8, 1.25), (0.8, 1.25), (1, 0.7))])
        p.far.loft("Secondary", FLAT, rings)
        for u in (0.3, 0.74):
            c = a + d * long * u - out * 0.95
            rod(p, "Accent", c - side * wide * 0.9, c + side * wide * 0.9, 0.42, 4)

    def top(u, x, lift=0.0):
        return a + d * long * u + side * wide * x + out * (thick * (1.0 + 0.3 * u * u) * (1.0 - 0.14 * abs(x) * 1.6) + lift)

    if plate:
        rings = []
        for u, x0, x1 in ((0.16, -0.6, -0.02), (0.3, -0.68, 0.14), (0.5, -0.56, 0.04), (0.62, -0.42, -0.04)):
            pts = [top(u, x0, 0.42), top(u, (x0 + x1) / 2, 0.52), top(u, x1, 0.42)]
            rings.append([tuple(q) for q in pts] + [tuple(q - out * 0.75) for q in reversed(pts)])
        p.far.loft("Secondary", FLAT, rings)
        for u, x in ((0.22, -0.4), (0.52, -0.34), (0.34, -0.02)):
            rivet_(p, top(u, x, 0.48), out, 0.4, "Detail")
    if second:  # a smaller ash plate on the other half
        rings = []
        for u, x0, x1 in ((0.34, 0.48, 0.8), (0.46, 0.4, 0.94), (0.8, 0.46, 0.82)):
            pts = [top(u, x0, 0.42), top(u, (x0 + x1) / 2, 0.52), top(u, x1, 0.42)]
            rings.append([tuple(q) for q in pts] + [tuple(q - out * 0.75) for q in reversed(pts)])
        p.far.loft("Secondary", FLAT, rings)
        rivet_(p, top(0.56, 0.66, 0.48), out, 0.42, "Detail")
    for u in (0.24,) if second else (0.24, 0.62):  # old bolts along both flanks
        for x in (-0.82,) if second else (-0.82, 0.82):
            rivet_(p, top(u, x, 0.02), out + side * x, 0.32, "Detail")
    if seam:  # fire in a crack down the middle
        pipe(p.far, "Glow", [top(u, x, 0.04) for u, x in ((0.08, 0.1), (0.5, -0.2), (0.94, 0.08))], 0.24, 3, 1)
    if crack:
        if second and crack > 0:  # it runs between the two plates
            crack = 0.45
        pts = [top(u, x * crack, 0.04) for u, x in ((0.04, 0.3), (0.3, 0.44), (0.44, 0.2), (0.66, 0.4), (0.8, 0.05), (0.97, 0.12))]
        pipe(p.far, "Glow", pts[::2] + pts[-1:], 0.24, 3, 1)
    if strap:
        # One wide copper clamp lies across the lower end of the slab and folds down over both edges.
        rings = []
        for u in (0.72, 0.84):
            for (u0, l0, h0), (u1, l1, h1) in zip(shape, shape[1:]):  # as wide as the slab is here, so it never sinks into it
                if u0 <= u <= u1:
                    k = (u - u0) / (u1 - u0)
                    lo, hi = l0 + (l1 - l0) * k, h0 + (h1 - h0) * k
            lo, hi = lo * 1.03, hi * 1.03
            pts = [top(u, x, 0.5) for x in (-lo * 0.6, 0.0, hi * 0.58)]
            edge = lambda x, z, u=u: a + d * long * u + side * wide * x + out * z
            rings.append([tuple(edge(-lo - 0.12, 0.25)), tuple(edge(-lo, thick * 0.6))] + [tuple(q) for q in pts] + [tuple(edge(hi, thick * 0.6)), tuple(edge(hi + 0.12, 0.25))]
                         + [tuple(q - out * 0.9) for q in reversed(pts)])
        p.far.loft("Accent", FLAT, rings)
        for x in (-0.42, 0.36):
            rivet_(p, top(0.78, x, 0.36), out, 0.42, "Detail")


def plates(p, a, b, out, wide, thick, count=3):
    """A long flank cover: hard edged plates that step down toward its end, fire in the cracks between them and an ash plate
    bolted on each."""
    a, b, out = V(a), V(b), V(out).normalized()
    d = (b - a).normalized()
    out = (out - d * out.dot(d)).normalized()
    side = d.cross(out)
    long = (b - a).length
    gap = 0.6
    each = (long - gap * (count - 1)) / count

    def ring_(u, w, low, high, bev=0.3):
        c = a + d * u
        return [tuple(c + side * x + out * z) for x, z in ((-w, low), (-w, high - bev), (-w + bev, high), (w - bev, high), (w, high - bev), (w, low))]

    p.far.loft("Glow", FLAT, [ring_(u, wide * 0.72, -0.4, 0.35, 0.15) for u in (0.6, long - 0.6)])
    for i in range(count):
        u = i * (each + gap)
        h, w = thick * (1.25 - 0.22 * i), wide * (0.98 if i == 0 else 1.1 - 0.16 * i)
        p.far.loft("Primary", FLAT, [ring_(u + v, w * k, 0.0, h * g) for v, k, g in ((0, 0.78, 0.8), (0.4, 1.0, 1.0), (each - 0.4, 1.0, 1.0), (each, 0.78, 0.8))])
        p.far.loft("Secondary", FLAT, [ring_(u + each * v, w * k, h - 0.2, h + 0.45, 0.2) for v, k in ((0.2, 0.3), (0.38, 0.55), (0.72, 0.55), (0.82, 0.3))])
        for v, x in ((0.36, -0.26), (0.68, 0.26)):
            rivet_(p, a + d * (u + each * v) + side * w * x + out * (h + 0.45), out, 0.4, "Detail")
        for x in (-0.76, 0.76):
            rivet_(p, a + d * (u + each * 0.5) + side * w * x + out * h, out, 0.37, "Detail")


def stack(p, root, way, long, r):
    """A short exhaust that still breathes fire."""
    root, way = V(root), V(way).normalized()
    end = root + way * long
    spun(p.far, "Hardware", root, end, [(0, r * 0.8), (1, r * 0.8)], 7)
    spun(p.far, "Accent", root + way * long * 0.3, root + way * long * 0.52, [(0, r), (1, r)], 7)
    spun(p.far, "Secondary", end - way * 0.7, end + way * 0.25, [(0, r * 0.85), (0.3, r * 1.15), (1, r * 1.05)], 7)
    spun(p.far, "Glow", end + way * 0.05, end + way * 0.55, [(0, r * 0.72), (1, r * 0.35)], 6)


def cage(p, at, sizes, out, ts):
    """Dark iron hoops around the coal, joined by two bars on each flank."""
    spots = []
    for t in ts:
        c, d = at(t)
        n = d.cross(Yv).normalized()
        n = n if n.dot(out) > 0 else -n
        x = t * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        wide, high = [u + (v - u) * (x - i) for u, v in zip(sizes[i], sizes[i + 1])]
        ring = [c + Yv * math.cos(TAU * k / 8) * wide * 1.08 + n * math.sin(TAU * k / 8) * high * 1.08 for k in range(9)]
        pipe(p.far, "Hardware", ring, 0.45, 3, 1)
        for side in (-1, 1):  # a copper clamp closes the strap and the ends of the bars on each flank
            q, reach = c + Yv * side * wide * 1.12, n * (high * 0.45 + 0.7)
            spun(p.far, "Accent", q - reach, q + reach, [(0, 0.6), (0.12, 0.85), (0.88, 0.85), (1, 0.6)], 6)
        spots.append([c + Yv * s * wide * 1.14 + n * h for s in (-1, 1) for h in (high * 0.45, -high * 0.45)])
    for k in range(4):
        path = [spots[0][k], spots[-1][k]] if k % 2 else [row[k] for row in spots]
        pipe(p.far, "Detail", path, 0.3, 3, 1)
        for a, b in zip(path, path[1:]):  # a copper collar half way, so no bar runs bare
            d = (b - a).normalized()
            spun(p.far, "Accent", a.lerp(b, 0.5) - d * 0.4, a.lerp(b, 0.5) + d * 0.4, [(0, 0.55), (1, 0.55)], 4)


def thigh(p):
    frame_thigh(p)
    at = line([up(3.2, 0.8), up(8.0, 1.8), up(13.0, 1.8), up(17.8, 0.8)])
    core(p, at, [(2.2, 2.0), (3.4, 2.8), (3.3, 2.7), (2.1, 1.9)], RISE, 0.05, 0.95, 5, 7, 6)
    cage(p, at, [(2.2, 2.0), (3.4, 2.8), (3.3, 2.7), (2.1, 1.9)], RISE, (0.3, 0.7))
    # Three slabs over each other on top, each one crooked in its own way.
    for i, (t0, t1, h0, h1, y, wide, turn) in enumerate(((2.6, 8.8, 3.0, 4.3, -0.5, 3.6, -0.18), (7.8, 13.6, 4.2, 5.0, 0.8, 4.0, 0.22), (12.8, 18.2, 4.2, 3.0, -0.4, 3.4, -0.12))):
        out = RISE + Yv * turn
        slab_(p, up(t0, h0 - 0.4, y), up(t1, h1 - 0.4, y - turn * 3), out, wide, 1.5, plate=True, crack=1 if i != 1 else -1, second=True)
        rod(p, "Hardware", up((t0 + t1) / 2, 1.0), up((t0 + t1) / 2, (h0 + h1) / 2 - 0.3, y), 0.7)
    for s in (-1, 1):
        plates(p, up(4.0 + s, -0.6, s * 4.7), up(13.4 + s, 0.6, s * 5.0), Yv * s + RISE * 0.12, 2.75, 1.1)
        for t in (6.0, 11.0):
            rod(p, "Hardware", up(t, 0.1, s * 1.0), up(t, 0.1, s * 4.8), 0.6)
        stack(p, up(3.2, 2.0, s * 2.8), RISE - WAY * 0.6 + Yv * s * 0.35, 4.2, 0.95)


def shin(p):
    frame_shin(p, "Secondary")
    lamp = line([on(-5.0, 2.8), on(-1.0, 2.6), on(7.0, 2.4), on(15.0, 1.6), on(23.0, 0.8)])
    core(p, lamp, [(1.6, 1.6), (3.3, 2.8), (3.4, 2.8), (2.8, 2.4), (1.8, 1.7)], FRONT, 0.02, 0.99, 13, 7, 8)
    cage(p, lamp, [(1.6, 1.6), (3.5, 3.0), (3.6, 3.0), (3.0, 2.6), (1.8, 1.7)], FRONT, (0.22, 0.52, 0.8))
    bar(p, KNEE, on(-6.6, 1.8), 1.0)  # the top slab stands on the knee
    end, d = on(-6.6, 1.8), (KNEE - on(-6.6, 1.8)).normalized()
    spun(p.far, "Accent", end + d * 0.3, end + d * 2.1, [(0, 1.62), (1, 1.62)], 6)  # inside the close up collar; both pipes sit on it
    bar(p, on(-6.6, 1.8), on(-3.0, 2.8), 0.7)
    # The front: six big crooked slabs.
    data = ((-10.8, 8.3, 0.2, 5.4, 3.7, 0.0, 0.6), (-1.3, 7.8, 3.1, 4.8, 2.5, 0.5, -0.7), (-0.6, 7.0, -3.1, 5.5, 2.5, -0.55, 0.6),
            (8.3, 6.8, -2.7, 4.9, 2.8, -0.4, 0.8), (8.9, 6.4, 3.0, 4.2, 2.5, 0.65, -0.6), (16.8, 6.0, 0.5, 4.0, 3.5, 0.14, -0.5))
    for i, (t, long, y, h, wide, turn, lean) in enumerate(data):
        out = FRONT + Yv * turn
        a, b = on(t, h * 0.9 - 0.7, y - lean), on(t + long, h * 0.84 - 0.7, y + lean)
        slab_(p, a, b, out, wide, 1.5 + 0.15 * (i % 2), plate=True, crack=1 if i % 2 else -1, strap=i in (0, 3, 5), back=i == 0)
        rod(p, "Hardware", on(t + long / 2, 1.6), a.lerp(b, 0.5) + out.normalized() * 0.2, 0.8)
    for s in (-1, 1):
        # A slab on each flank, low over the frame.
        plates(p, on(0.6, 0.6, s * 4.8), on(10.8, -0.4, s * 5.6), Yv * s + FRONT * 0.15, 2.75, 1.1)
        plates(p, on(11.8, 0.9, s * 4.3), on(20.6, 0.4, s * 3.8), Yv * s + FRONT * 0.2, 2.1, 1.0, 2)
        for t, y in ((3.0, 4.9), (8.0, 5.4), (16.0, 4.0)):
            rod(p, "Hardware", on(t, 0.4, s * 1.2), on(t, 0.4, s * y), 0.6)
        stack(p, on(-4.6, 1.4, s * 2.6), -SHIN * 0.8 - FRONT * 0.45 + Yv * s * 0.5, 4.6, 1.0)
    cuff(p, 3.4)


def foot(p):
    point(p, "Primary", "Secondary", "Accent")
    d = (V((14.9, 0, -21.5)) - ANKLE).normalized()
    for s in (-1, 1):  # a shard of crust on each side of the ankle
        slab_(p, ANKLE + Yv * s * 3.4 - d * 1.6, ANKLE + Yv * s * 3.0 + d * 4.6, Yv * s, 1.5, 0.7, plate=False, crack=0, seam=True)


def build():
    return make("ExtinctionQuadLeg3", (thigh, shin, foot), PAINTS)
