"""The Gavel: a square white mortar cut into blocks that float around a core of light, resting on four gold corners.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from parts.CataclysmMortar import bar, block, bolt, drum, plate, rim, ring_of
from parts.GodMortar import at, beam, leaning, made
from kit.remake import *  # noqa: F403

GRADE = "God"
COLORS = ("#f4efe2", "#1d5fc4", "#e2a41c", "#1b1e27", "#b9bec8")
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#1d5fc4",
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
GLOW = "#2ed8ff"
PLAIN = 10500
V = Vector
# The four faces of the square barrel: the way out and the way along the face, as (x, z) in the space of the pipe.
FACES = [(V((0, 0, 1)), V((1, 0, 0))), (V((1, 0, 0)), V((0, 0, -1))), (V((0, 0, -1)), V((-1, 0, 0))), (V((-1, 0, 0)), V((0, 0, 1)))]


def outline(h, cut):
    return box(-h, -h, h, h, cut)


def hollow(k, ch, y0, y1, outer, inner, c=0.25, cut=1.2, cut_in=0.9):
    """A square tube with cut corners around the pipe."""
    steps = [(y0, inner, cut_in), (y0, outer - c, cut), (y0 + c, outer, cut), (y1 - c, outer, cut), (y1, outer - c, cut), (y1, inner, cut_in)]
    k.loft(ch, FLAT, [[(x, y, z) for x, z in outline(h, q)] for y, h, q in steps + steps[:1]], False)


def square(k, ch, z0, z1, h0, cut, h1=None, x=0.0, y=0.0):
    """A square slab that lies flat, such as a layer of the foot."""
    h1 = h0 if h1 is None else h1
    k.loft(ch, FLAT, [[(x + u, y + v, z) for u, v in outline(h, cut * h / h0)] for z, h in ((z0, h0), (z1, h1))])


def panel(k, ch, out, along_, y0, y1, r0, r1, w0, w1, c=0.22):
    """A thick plate on one face of the barrel: from r0 out to r1, w0 wide to each side below and w1 above."""
    rings = []
    for y, grow in ((y0, -c), (y0 + c, 0), (y1 - c, 0), (y1, -c)):
        rings.append([tuple(out * r + along_ * w + yv(y)) for r, w in ((r0, -w0), (r1 + grow, -w1), (r1 + grow, w1), (r0, w0))])
    k.loft(ch, FLAT, rings)


def foot(k, o):
    """A square plinth with light in its seam, and four heavy gold corners."""
    square(k, "Hardware", -9.7, -9.2, 6.2, 1.2)
    square(k, "Glow", -9.3, -8.9, 6.4, 1.2)
    square(k, "Primary", -9.0, -8.25, 6.8, 1.4, 6.55)
    square(k, "Secondary", -8.35, -8.0, 4.8, 1.2)
    square(k, "Accent", -8.1, -7.75, 3.0, 1.0)
    for turn_ in range(4):
        m = Matrix.Rotation(TAU * turn_ / 4, 4, "Z")
        p = lambda x, y, z: tuple(m @ V((x, y, z)))
        # Gold bars over the seam on each side, and a gold ray on the blue field.
        for u in (-2.6, 0.0, 2.6):
            k.loft("Accent", FLAT, [[p(u + e, d, z) for e, d in ((-0.35, 6.3), (0.35, 6.3), (0.35, 7.0), (-0.35, 7.0))] for z in (-9.15, -8.1)])
            bolt(o, p(u, 6.0, -8.25), (0, 0, 1), 0.22, "Detail")
        k.loft("Accent", FLAT, [[p(e, d, z) for e, d in ((-0.6, 2.8), (0.6, 2.8), (0.12, 4.7), (-0.12, 4.7))] for z in (-8.1, -7.82)])
        for u in (-3.6, -1.8, 1.8, 3.6):
            bolt(o, p(u, 4.2, -8.0), (0, 0, 1), 0.2, "Primary")
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * 5.6, sy * 5.95
            square(k, "Hardware", -9.85, -9.35, 1.7, 0.4, x=x, y=y)
            square(k, "Accent", -10.0, -9.8, 1.0, 0.35, x=x, y=y)
            for dx, dy in ((1.25, 0), (-1.25, 0), (0, 1.25), (0, -1.25)):
                bolt(o, (x + dx, y + dy, -9.85), (0, 0, -1), 0.2, "Detail")
            square(k, "Accent", -9.45, -7.7, 1.9, 0.55, x=x, y=y)
            square(k, "Primary", -7.8, -7.25, 1.55, 0.45, x=x, y=y)
            square(k, "Accent", -7.35, -5.9, 1.3, 0.4, 0.85, x=x, y=y)
            square(k, "Secondary", -6.0, -5.55, 0.7, 0.25, x=x, y=y)
            for way, at_ in (((sx, 0, 0), (x + sx * 1.9, y, -8.55)), ((0, sy, 0), (x, y + sy * 1.9, -8.55))):
                w, t = V(way), V((way[1], way[0], 0))
                a = V(at_)
                k.loft("Hardware", FLAT, [[tuple(a + t * e + V((0, 0, z)) + w * d) for e, z in ((-0.95, -0.5), (0.95, -0.5), (0.95, 0.5), (-0.95, 0.5))] for d in (-0.05, 0.14)])
                k.loft("Primary", FLAT, [[tuple(a + t * e + V((0, 0, z)) + w * d) for e, z in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3))] for d in (0.1, 0.3)])
                for e in (-0.6, 0.6):
                    bolt(o, a + t * e + w * 0.14, w, 0.2, "Detail")
                bolt(o, a + w * 0.3, w, 0.2, "Accent")
            for dx, dy in ((0.9, 0.9), (-0.9, 0.9), (0.9, -0.9), (-0.9, -0.9)):
                bolt(o, (x + dx, y + dy, -7.25), (0, 0, 1), 0.17, "Accent")


def under(k, o):
    """The sole: plates, ribs and bolts, seen when the part hangs from a side."""
    for turn_ in range(4):
        m = Matrix.Rotation(TAU * turn_ / 4, 4, "Z")
        p = lambda x, y, z: tuple(m @ V((x, y, z)))
        for ch, pts in (("Primary", ((-1.1, 2.0), (1.1, 2.0), (2.9, 5.7), (-2.9, 5.7))), ("Detail", ((2.0, 2.0), (2.5, 1.7), (4.5, 4.0), (4.0, 4.4)))):
            k.loft(ch, FLAT, [[p(u, d, z) for u, d in pts] for z in (-9.85, -9.65)])
        for u, d in ((-1.6, 4.8), (1.6, 4.8), (0, 2.8)):
            bolt(o, p(u, d, -9.85), (0, 0, -1), 0.18, "Hardware")
        for ch, pts in (("Secondary", ((-2.2, 4.0), (2.2, 4.0), (2.7, 5.0), (-2.7, 5.0))), ("Accent", ((-3.0, 5.9), (3.0, 5.9), (3.0, 6.4), (-3.0, 6.4)))):
            k.loft(ch, FLAT, [[p(u, d, z) for u, d in pts] for z in (-10.0, -9.65)])
    square(k, "Accent", -9.95, -9.7, 1.6, 0.5)


def barrel_(k, o):
    with leaning(k, o):
        # The core of light, hollow, with a black bore inside and black rails on its corners.
        hollow(k, "Void", -10.5, -0.05, 3.75, 3.55, 0.05)
        k.loft("Void", FLAT, [[(x, y, z) for x, z in outline(3.7, 0.9)] for y in (-10.9, -10.4)])
        hollow(k, "Glow", -12.2, -3.3, 4.15, 3.72, 0.1)
        for sx in (1, -1):
            for sz in (1, -1):
                e = V((sx, 0, sz)).normalized()
                t = V((-e.z, 0, e.x))
                k.loft("Hardware", FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in ((4.6, -0.42), (5.25, -0.28), (5.25, 0.28), (4.6, 0.42))] for y in (-12.0, -3.4)])
                for y in (-11.6, -9.2, -7.2, -4.2):
                    drum(k, "Accent", e * 5.0 + yv(y - 0.25), e * 5.0 + yv(y + 0.25), 0.55, 6, 0.08)
        # The head of the gavel.
        hollow(k, "Primary", -3.6, -0.1, 5.65, 3.8, 0.5, 1.5)
        hollow(k, "Accent", -0.25, 0.14, 4.7, 4.05, 0.1, 1.2)
        for y in (-3.15, -0.95):
            hollow(k, "Accent", y - 0.32, y + 0.32, 5.95, 5.3, 0.12, 1.6, 1.4)
        for out, t in FACES:
            panel(k, "Secondary", out, t, -2.7, -1.4, 5.5, 5.95, 2.6, 2.4, 0.12)
            drum(k, "Accent", out * 5.85 + yv(-2.05), out * 6.2 + yv(-2.05), 0.95, 8, 0.12)
            drum(k, "Glow", out * 6.15 + yv(-2.05), out * 6.32 + yv(-2.05), 0.45, 8, 0.04)
            for w in (-2.0, 2.0):
                bolt(o, out * 5.95 + t * w + yv(-2.05), out, 0.24, "Detail")
            for w in (-3.2, -1.6, 0.0, 1.6, 3.2):
                bolt(o, out * 4.95 + t * w + yv(0.0), yv(1), 0.2, "Accent")
                for y in (-3.15, -0.95):
                    bolt(o, out * 5.95 + t * w + yv(y), out, 0.15, "Detail")
        # Two rows of floating blocks, one on each face.
        for y0, y1, h in ((-6.9, -4.4, 5.3), (-11.6, -9.5, 5.0)):
            mid = (y0 + y1) / 2
            for out, t in FACES:
                panel(k, "Primary", out, t, y0, y1, h - 0.9, h, h - 2.35, h - 1.95)
                panel(k, "Secondary", out, t, y0 + 0.45, y1 - 0.45, h - 0.1, h + 0.28, 1.35, 1.2, 0.1)
                for s in (-1, 1):
                    a = out * (h + 0.02) + t * s * (h - 2.45)
                    bar(k, "Accent", a + yv(y0 + 0.2), a + yv(y1 - 0.2), 0.24, 4)
                    bolt(o, out * h + t * s * (h - 3.0) + yv(mid), out, 0.24, "Detail")
                bolt(o, out * (h + 0.28) + yv(mid), out, 0.36, "Accent")
                # A spark that holds the block off the core.
                bar(k, "Glow", out * 4.0 + yv(mid), out * (h - 0.8) + yv(mid), 0.35, 6)
        # The yoke between the rows.
        hollow(k, "Accent", -8.85, -7.55, 4.75, 3.72, 0.25, 1.4)
        hollow(k, "Hardware", -8.45, -7.95, 5.0, 4.6, 0.1, 1.45, 1.3)
        for out, t in FACES:
            for w in (-2.4, 0.0, 2.4):
                bolt(o, out * 5.0 + t * w + yv(-8.2), out, 0.2, "Detail")
        # The breech: a square block with gold straps and a blue pommel.
        k.loft("Primary", FLAT, [[(x, y, z) for x, z in outline(h, 1.2)] for y, h in ((-14.5, 3.5), (-13.8, 4.3), (-12.0, 4.4))])
        hollow(k, "Accent", -13.45, -12.75, 4.65, 4.0, 0.12, 1.4, 1.2)
        for out, t in FACES:
            panel(k, "Accent", out, t, -14.2, -12.1, 4.2, 4.75, 0.6, 0.45, 0.1)
            for w in (-2.2, 2.2):
                bolt(o, out * 4.65 + t * w + yv(-13.1), out, 0.24, "Detail")
        k.loft("Hardware", FLAT, [[(x, y, z) for x, z in outline(h, 0.7)] for y, h in ((-15.0, 1.9), (-14.4, 2.5))])
        k.loft("Secondary", FLAT, [[(x, y, z) for x, z in outline(h, 0.4)] for y, h in ((-15.5, 1.0), (-14.9, 1.4))])
        for x in (-1, 1):
            for z in (-1, 1):
                bolt(o, (x * 1.7, -15.0, z * 1.7), (0, -1, 0), 0.22, "Accent")


def cheeks(k, o):
    """A white side frame on each flank, standing on two gold corners, with the trunnion on top."""
    pivot = at(-8.2)
    y, z = pivot.y, pivot.z
    for s in (1, -1):
        shape = [(-6.6, -7.6), (-3.6, -7.6), (-2.2, -5.6), (2.4, -5.6), (3.8, -7.6), (6.6, -7.6), (5.8, -6.2), (y + 1.8, z + 0.4), (y + 0.8, z + 1.5), (y - 1.2, z + 1.5), (y - 2.2, z + 0.2), (-5.8, -6.2)]
        plate(k, "Primary", shape, s * 6.15, s * 6.9, 0.18)
        # Gold edges up both legs of the frame.
        for foot_, top in (((-6.2, -7.3), (y - 1.6, z + 0.2)), ((6.2, -7.3), (y + 1.35, z + 0.2))):
            a, b = V((s * 7.0, *foot_)), V((s * 7.0, *top))
            beam(k, "Accent", [a, b], 0.45, 0.85, 0.12)
            for t in (0.25, 0.55, 0.8):
                bolt(o, a.lerp(b, t) + V((s * 0.22, 0, 0)), (s, 0, 0), 0.2, "Detail")
        inlay = [(-2.5, -4.9), (2.7, -4.9), (y + 0.4, z - 1.9), (y - 0.3, z - 1.9)]
        plate(k, "Secondary", inlay, s * 6.85, s * 7.2, 0.1)
        block(k, "Hardware", s * 7.1, s * 7.35, -1.2, 1.5, -4.55, -3.45, 0.12)
        for u in (-0.7, 0.15, 1.0):
            block(k, "Glow", s * 7.3, s * 7.45, u - 0.22, u + 0.22, -4.3, -3.7)
        # The trunnion: a square gold hub on a black pin.
        p = lambda x: V((s * x, y, z))
        drum(k, "Hardware", p(4.4), p(7.2), 1.15, 12, 0.12)
        drum(k, "Accent", p(6.85), p(7.5), 1.9, 8, 0.2)
        drum(k, "Secondary", p(7.4), p(7.7), 1.3, 8, 0.1)
        drum(k, "Accent", p(7.65), p(7.95), 0.65, 8, 0.1)
        ring_of(o, p(7.5), (s, 0, 0), 1.6, 8, 0.17, "Detail")
    # A tie across the back, and a ram that holds the breech down.
    drum(k, "Detail", (-6.3, -5.4, -6.7), (6.3, -5.4, -6.7), 0.42, 8, 0.08)
    for x in (-3.4, 3.4):
        drum(k, "Accent", (x - 0.35, -5.4, -6.7), (x + 0.35, -5.4, -6.7), 0.72, 8, 0.1)
    for s in (1, -1):
        a, b = V((s * 2.4, -5.2, -8.0)), at(-12.8, 4.2, s * 2.4)
        block(k, "Accent", s * 1.5, s * 3.3, -6.0, -4.4, -8.2, -7.4, 0.25)
        drum(k, "Hardware", a, a.lerp(b, 0.56), 0.62, 8, 0.12)
        bar(k, "Detail", a.lerp(b, 0.5), b, 0.4, 8)
        drum(k, "Accent", a.lerp(b, 0.5), a.lerp(b, 0.62), 0.82, 8, 0.1)
        for c in (a, b):
            drum(k, "Primary", c - V((0.7, 0, 0)), c + V((0.7, 0, 0)), 0.68, 8, 0.1)


def next_shell(k, o):
    """The next shell lies ready across the front, in two forks."""
    y, z = 7.0, -5.7
    p = lambda x: V((x, y, z))
    drum(k, "Primary", p(-3.2), p(2.2), 1.45, 10, 0.2)
    spun(k, "Accent", p(2.1), p(4.6), [(0, 1.5), (0.15, 1.42), (0.6, 0.95), (1, 0.12)], 10)
    drum(k, "Accent", p(-3.9), p(-3.1), 1.55, 10, 0.15)
    drum(k, "Hardware", p(-4.5), p(-3.8), 0.75, 8, 0.1)
    drum(k, "Glow", p(1.55), p(1.95), 1.55, 10, 0.05)
    drum(k, "Secondary", p(-0.9), p(0.3), 1.56, 10, 0.1)
    for i in range(10):
        a = TAU * i / 10
        e = V((0, math.cos(a), math.sin(a)))
        bolt(o, p(-3.5) + e * 1.55, e, 0.15, "Detail")
    for x in (-2.1, 1.0):
        # A fork: a post from the plinth and a saddle with two prongs.
        block(k, "Hardware", x - 0.4, x + 0.4, y - 0.7, y + 0.5, -8.6, z - 1.2, 0.15)
        block(k, "Accent", x - 0.5, x + 0.5, y - 1.8, y + 1.8, z - 1.75, z - 1.15, 0.2)
        for s in (-1, 1):
            beam(k, "Accent", [(x, y + s * 1.55, z - 1.4), (x, y + s * 1.8, z - 0.1), (x, y + s * 1.4, z + 0.8)], 1.0, [0.6, 0.5, 0.3], 0.12)
            bolt(o, (x, y + s * 2.05, z - 0.2), (0, s, 0), 0.22, "Detail")


def build():
    b, k, o = made("GodMortar3", PAINTS)
    foot(k, o)
    under(k, o)
    barrel_(k, o)
    cheeks(k, o)
    next_shell(k, o)
    return b
