"""Hammer of Heaven: one giant bore in a burning barrel, marble rings floating around it and four golden legs that hold it.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from contextlib import contextmanager

from parts.CataclysmMortar import bar, barrel, block, bolt, collar, drum, ring_of
from kit.remake import *  # noqa: F403

GRADE = "God"
COLORS = ("#f4efe2", "#d9d2c2", "#e2a41c", "#1b1e27", "#b9bec8")
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#a9a496",
    "Accent": "#dc9a14",
    "Hardware": "#1b1e27",
    "Detail": "#b9bec8",
    "Void": "#060506",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff6408"
PLAIN = 10500
V = Vector
S, C = math.sin(math.radians(28)), math.cos(math.radians(28))
# The space of the leaning pipe, with the mouth where it has always been: y = 0 at the mouth, z to the back of the mortar.
LEAN = Matrix(((1, 0, 0, 0), (0, S, -C, 3.95), (0, C, S, 6.6), (0, 0, 0, 1)))
ALONG_Y = frame((0, 0, 0), X, (0, 0, -1))  # an `arc` around the pipe


# ---------------------------------------------------------------- shapes that all three God mortars are drawn with
# k is the node the far model keeps as it is, o the ornaments that only show close up.


def at(y, z=0.0, x=0.0):
    return LEAN @ V((x, y, z))


@contextmanager
def leaning(k, o):
    with k.placed(LEAN), o.placed(LEAN):
        yield


def made(name, paints):
    b = Remake(name, (16, 20, 20), paints, MESHES)
    b.shine = dict(Primary=(0.3, 0.35), Secondary=(0.35, 0.4), Accent=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    # One small block of each color inside the foot: without it the far model would take in torn ornaments.
    b.main.bevel = 0
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        block(b.main, ch, i * 0.75 - 2.2, i * 0.75 - 1.6, -0.35, 0.35, -9.75, -9.3)
    return b, b.node("keep", soft=0), b.node("trim", soft=0, ornament=True)


def beam(k, ch, pts, wide, thick, c=0.24, side=(1, 0, 0)):
    """A limb with eight faces through points. `wide` is along `side`, `thick` across it. Both may be a list, one for each point."""
    pts = [V(p) for p in pts]
    n = len(pts)
    wide = wide if isinstance(wide, (list, tuple)) else [wide] * n
    thick = thick if isinstance(thick, (list, tuple)) else [thick] * n
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = V(side) - t * V(side).dot(t)
        u.normalize()
        v = t.cross(u)
        a, b = wide[i] / 2, thick[i] / 2
        d = min(c, a * 0.6, b * 0.6)
        outline = [(-a + d, -b), (a - d, -b), (a, -b + d), (a, b - d), (a - d, b), (-a + d, b), (-a, b - d), (-a, -b + d)]
        rings.append([tuple(p + u * x + v * y) for x, y in outline])
    k.loft(ch, FLAT, rings)


def clamp(k, o, a, b, t, wide, thick, ch="Primary", long=0.7, side=(1, 0, 0)):
    """A band around a limb, a share t of the way from a to b, with a bolt on its outer face."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    m = a.lerp(b, t)
    beam(k, ch, [m - d * long / 2, m + d * long / 2], wide, thick, 0.18, side)
    out = 1 if m.x >= 0 else -1
    bolt(o, m + V((out * wide / 2, 0, 0)), (out, 0, 0), 0.2, "Detail")


def seg(k, ch, y0, y1, r0, r1, deg, span, c=0.24, n=4):
    """A piece of a ring around the pipe, centred on `deg`. 0 is to the right, 90 is the back of the mortar."""
    a = math.radians(-deg)
    half = math.radians(span) / 2
    arc(k, ch, ALONG_Y, r0, r1, a - half, a + half, y0, y1, c, n)


def around(deg):
    a = math.radians(deg)
    return V((math.cos(a), 0, math.sin(a)))


def mouth_ring(k, o, lip, hole, long, ch, rim="Accent", sides=24):
    """The thick ring around the bore, with a raised gold lip."""
    tube(k, ch, [(-long, hole + 0.2), (-long, lip - 0.45), (-long + 0.45, lip), (-0.45, lip), (-0.1, lip - 0.45), (-0.1, hole + 0.1), (-0.3, hole)], sides)
    collar(k, rim, -0.2, 0.14, hole + 0.12, hole + 0.75, sides, 0.1)
    ring_of(o, (0, -0.12, 0), (0, 1, 0), (hole + 0.75 + lip - 0.45) / 2, 16, 0.2, "Accent", 0.2)
    for i in range(16):
        e = around(i * 22.5 + 11)
        bolt(o, e * lip + yv(-long / 2), e, 0.18, "Detail")


def under(k, o, plates, trim, sides=8, r=6.9):
    """The sole of the foot: plates, ribs and bolts. They show when the part hangs from a side."""
    for i in range(sides):
        a = TAU * (i + 0.5) / sides
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft(plates if i % 2 else trim, FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.7, -0.75), (r - 0.4, -1.65), (r - 0.4, 1.65), (2.7, 0.75))] for z in (-10.0, -9.75)])
        b = TAU * i / sides
        v, q = V((math.cos(b), math.sin(b), 0)), V((-math.sin(b), math.cos(b), 0))
        k.loft("Detail", FLAT, [[tuple(v * d + q * e + V((0, 0, z))) for d, e in ((2.4, -0.22), (r - 0.2, -0.28), (r - 0.2, 0.28), (2.4, 0.22))] for z in (-10.0, -9.72)])
        for d in (3.6, 5.6):
            bolt(o, u * d + V((0, 0, -9.73)), (0, 0, -1), 0.16, "Hardware")
    drum(k, "Accent", (0, 0, -9.85), (0, 0, -9.7), 2.1, 12, 0.02)
    drum(k, "Hardware", (0, 0, -10.0), (0, 0, -9.6), 1.0, 8, 0.05)


# ---------------------------------------------------------------- Hammer of Heaven


def foot(k, o):
    """A round marble foot on a black bed, with light between them."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.2), 6.8, 16, 0.2)
    drum(k, "Glow", (0, 0, -9.3), (0, 0, -8.9), 6.95, 16, 0.04)
    drum(k, "Primary", (0, 0, -9.0), (0, 0, -8.25), 7.35, 16, 0.2)
    drum(k, "Accent", (0, 0, -8.35), (0, 0, -7.95), 6.0, 16, 0.12)
    drum(k, "Hardware", (0, 0, -8.05), (0, 0, -7.75), 5.3, 16, 0.08)
    for i in range(12):
        a = TAU * i / 12
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Accent", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((6.85, -0.28), (7.55, -0.34), (7.55, 0.34), (6.85, 0.28))] for z in (-9.15, -8.12)])
        bolt(o, u * 6.6 + V((0, 0, -8.25)), (0, 0, 1), 0.2, "Detail")
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Primary", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((3.6, -0.65), (5.0, -0.95), (5.0, 0.95), (3.6, 0.65))] for z in (-7.85, -7.45)])
        bolt(o, u * 4.45 + V((0, 0, -7.45)), (0, 0, 1), 0.18, "Accent")
    # The saddle the breech sits in.
    low = V((0, -1.6, -8.0))
    drum(k, "Accent", low, low.lerp(at(-14.4), 0.45), 2.6, 12, 0.3)
    drum(k, "Hardware", low.lerp(at(-14.4), 0.4), at(-14.2), 2.1, 12, 0.2)


def pipe_(k, o):
    with leaning(k, o):
        barrel(k, -13.6, 4.0, 3.75, sides=20, deep=8.5)
        mouth_ring(k, o, 6.2, 3.75, 2.5, "Primary", sides=20)
        collar(k, "Accent", -1.6, -1.05, 5.9, 6.38, 16, 0.12)
        for i in range(8):
            seg(k, "Primary", -2.3, -0.35, 5.9, 6.5, i * 45 + 22.5, 13, 0.18, 1)
            bolt(o, around(i * 45 + 22.5) * 6.5 + yv(-1.33), around(i * 45 + 22.5), 0.24, "Accent")
        collar(k, "Glow", -2.75, -2.45, 3.9, 5.5, 16, 0.05)
        collar(k, "Accent", -3.15, -2.72, 3.9, 5.85, 16, 0.12)
        # The burning barrel: fire between black ribs, a gold flame on every rib.
        collar(k, "Glow", -11.2, -3.1, 3.9, 4.2, 16, 0.05)
        for i in range(8):
            e, t = across(TAU * (i + 0.5) / 8)
            k.loft("Hardware", FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in ((4.05, -0.5), (4.5, -0.34), (4.5, 0.34), (4.05, 0.5))] for y in (-11.3, -3.1)])
            f = face(e * 4.48 + yv(0), t, Y, e)
            flame = [(-0.42, -11.0), (0.42, -11.0), (0.25, -9.4), (0.55, -7.7), (0.05, -5.9), (0.3, -4.2), (-0.35, -5.4), (-0.15, -7.2), (-0.55, -8.8)]
            k.slab("Accent", f, flame, 0.3, 0.07)
            for y in (-10.4, -7.8):
                bolt(o, e * 4.75 + yv(y), e, 0.16, "Detail")
        # Two marble rings that float: eight blocks each, a gold keystone over every second gap.
        for y0, y1, r in ((-6.2, -4.55, 6.45), (-10.75, -9.2, 6.15)):
            mid = (y0 + y1) / 2
            for i in range(8):
                deg = i * 45 + 22.5
                seg(k, "Primary", y0, y1, r - 0.85, r, deg, 35, 0.3, 2)
                seg(o, "Accent", y0 - 0.12, y0 + 0.28, r - 0.75, r + 0.14, deg, 33, 0.08)
                seg(o, "Accent", y1 - 0.28, y1 + 0.12, r - 0.75, r + 0.14, deg, 33, 0.08)
                e = around(deg)
                for d in (-13, 13):
                    bolt(o, around(deg + d) * r + yv(mid), around(deg + d), 0.16, "Detail")
                bolt(o, e * r + yv(mid), e, 0.34, "Accent")
                b = i * 45
                seg(k, "Accent", mid - 0.5, mid + 0.5, r - 0.75, r - 0.2, b, 9, 0.1, 1)
                # A spark of light holds each ring off the barrel.
                bar(k, "Glow", around(b) * 4.1 + yv(mid), around(b) * (r - 0.6) + yv(mid), 0.24, 6)
                drum(k, "Hardware", around(b) * 4.05 + yv(mid), around(b) * 4.6 + yv(mid), 0.55, 8, 0.08)
        # The yoke the legs hold, between the two rings.
        collar(k, "Accent", -8.3, -7.1, 3.9, 4.9, 16, 0.22)
        collar(k, "Hardware", -7.95, -7.45, 4.75, 5.1, 16, 0.1)
        ring_of(o, (0, -7.1, 0), (0, 1, 0), 4.55, 16, 0.16, "Detail")
        # The breech: a gold drum with marble blocks and black cooling rings.
        drum(k, "Accent", (0, -13.9, 0), (0, -11.2, 0), 4.55, 16, 0.45)
        for y in (-13.35, -11.75):
            collar(k, "Hardware", y - 0.18, y + 0.18, 4.3, 4.78, 16, 0.06)
        for i in range(8):
            seg(k, "Primary", -13.1, -12.0, 4.4, 5.0, i * 45, 30, 0.2, 2)
            bolt(o, around(i * 45) * 5.0 + yv(-12.55), around(i * 45), 0.26, "Accent")
        drum(k, "Primary", (0, -14.6, 0), (0, -13.8, 0), 3.3, 16, 0.3)
        drum(k, "Glow", (0, -14.8, 0), (0, -14.55, 0), 2.2, 16, 0.05)
        drum(k, "Accent", (0, -15.05, 0), (0, -14.75, 0), 1.5, 8, 0.1)
        ring_of(o, (0, -14.6, 0), (0, -1, 0), 2.75, 10, 0.2, "Hardware")


def legs(k, o):
    pivot = at(-7.7)
    for sx in (1, -1):
        for sy in (1, -1):
            low = V((sx * 5.7, sy * 6.1, -8.0))
            knee = V((sx * 6.95, sy * 6.6, -4.5))
            top = V((sx * 6.85, pivot.y + sy * 1.2, pivot.z - 0.5))
            beam(k, "Accent", [low, knee, top], [1.5, 1.45, 1.1], [1.9, 2.0, 1.45], 0.35)
            # Marble armor on the outer face of each half.
            off = V((sx * 0.72, 0, 0))
            for a, b, w in ((low, knee, 1.25), (knee, top, 1.05)):
                beam(k, "Primary", [a.lerp(b, 0.18) + off, a.lerp(b, 0.82) + off], 0.45, [w, w * 0.85], 0.14)
                for t in (0.32, 0.68):
                    bolt(o, a.lerp(b, t) + off + V((sx * 0.22, 0, 0)), (sx, 0, 0), 0.22, "Accent")
                beam(o, "Hardware", [a.lerp(b, 0.46) + off * 1.3, a.lerp(b, 0.54) + off * 1.3], 0.35, w + 0.15, 0.08)
            clamp(k, o, knee, top, 0.62, 1.75, 1.95, "Hardware", 0.5)
            drum(k, "Hardware", knee - V((0.95, 0, 0)), knee + V((0.95, 0, 0)), 1.2, 10, 0.18)
            drum(k, "Accent", knee + V((sx * 0.85, 0, 0)), knee + V((sx * 1.05, 0, 0)), 0.75, 8, 0.06)
            ring_of(o, knee + V((sx * 0.95, 0, 0)), (sx, 0, 0), 0.95, 6, 0.14, "Detail")
            # The sole: a clawed marble pad with a gold toe.
            beam(k, "Hardware", [(low.x, low.y, -9.9), (low.x, low.y, -9.2)], 2.5, 2.7, 0.4)
            beam(k, "Primary", [(low.x, low.y, -9.25), (low.x, low.y, -8.0)], [2.8, 2.1], [3.0, 2.3], 0.5)
            beam(k, "Accent", [(low.x, low.y + sy * 1.2, -9.5), (low.x, low.y + sy * 2.2, -9.75)], [1.0, 0.35], [0.8, 0.35], 0.1)
            for dx in (-0.6, 0.6):
                bolt(o, (low.x + dx, low.y + sy * 0.7, -8.05), (0, 0, 1), 0.2, "Accent")
            # A ram from the foot plate to the knee.
            a = V((sx * 3.3, sy * 6.0, -8.3))
            b = knee - V((sx * 0.9, 0, 0))
            drum(k, "Hardware", a, a.lerp(b, 0.55), 0.55, 8, 0.1)
            bar(k, "Detail", a.lerp(b, 0.5), b, 0.34, 8)
            drum(k, "Accent", a.lerp(b, 0.5), a.lerp(b, 0.6), 0.7, 8, 0.08)
            drum(k, "Hardware", a - V((0.7, 0, 0)), a + V((0.7, 0, 0)), 0.55, 8, 0.1)
        # The pivot: a pin out of the yoke, a boss that the two legs end in, and a gold sun on its face.
        p = lambda x: V((sx * x, pivot.y, pivot.z))
        drum(k, "Hardware", p(4.1), p(6.4), 1.05, 12, 0.12)
        drum(k, "Primary", p(6.15), p(7.5), 2.0, 12, 0.25)
        drum(k, "Hardware", p(7.4), p(7.65), 1.45, 12, 0.06)
        drum(k, "Accent", p(7.55), p(7.85), 1.05, 12, 0.1)
        drum(k, "Glow", p(7.8), p(7.95), 0.55, 8, 0.04)
        ring_of(o, p(7.5), (sx, 0, 0), 1.72, 10, 0.16, "Accent")
        for i in range(8):
            a = TAU * i / 8
            d = V((0, math.cos(a), math.sin(a)))
            beam(o, "Accent", [p(7.72) + d * 0.9, p(7.72) + d * 1.75], 0.3, [0.4, 0.08], 0.05)
        # The finger that reaches up and holds the mouth.
        pts = [V((sx * 6.9, pivot.y, pivot.z + 1.4)), at(-5.4, 0, sx * 7.3), at(-2.8, 0, sx * 7.05), at(-1.2, 0, sx * 6.25)]
        beam(k, "Accent", pts, [0.95, 1.1, 1.0, 0.5], [1.7, 1.5, 1.3, 0.7], 0.25)
        clamp(k, o, pts[0], pts[1], 0.5, 1.35, 1.95, "Primary", 0.9)
        clamp(k, o, pts[1], pts[2], 0.55, 1.35, 1.75, "Hardware", 0.5)
        beam(k, "Primary", [at(-1.5, 0, sx * 6.3), at(-0.7, 0, sx * 6.25)], 0.9, 1.5, 0.2)
        # Two hoses of fire from the foot to the breech, at the back and the front.
    for sx in (1, -1):
        for start, end, out in (((sx * 2.6, -5.4, -7.9), at(-12.6, 4.6, sx * 1.4), -1.0), ((sx * 3.6, 4.0, -7.9), at(-12.6, -4.6, sx * 1.6), 1.0)):
            start = V(start)
            mid = start.lerp(end, 0.5) + V((sx * 0.3, out * 1.1, 0))
            path = pipe(k, "Hardware", [start, mid, end], 0.45, 6, 2)
            drum(k, "Accent", start - V((0, 0, 0.3)), start + V((0, 0, 0.55)), 0.8, 8, 0.1)
            for i in (2,):
                d = (path[i + 1] - path[i - 1]).normalized()
                drum(k, "Detail", path[i] - d * 0.28, path[i] + d * 0.28, 0.65, 8, 0.08)
            d = (end - path[-2]).normalized()
            drum(k, "Accent", end - d * 0.6, end + d * 0.1, 0.75, 8, 0.1)


def build():
    b, k, o = made("GodMortar", PAINTS)
    foot(k, o)
    under(k, o, "Primary", "Secondary")
    pipe_(k, o)
    legs(k, o)
    return b
