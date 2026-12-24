"""Drain Lobber: a square concrete drain pipe in a rusty sled, pushed up by one jack in front, the next shell hanging behind it.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, junk_look, rust, strap
from kit.tier_junk import torn as sheet
from parts.JunkMortar2 import M, PAINTS, S, band, collar, disc_points, flat_ring, rod, stud, weld, wire

GRADE = "Junk"
MESHES = {c: [("*", (c, "Red") if c == "Primary" else (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9000


def square(y, h, cut):
    """One ring round the square pipe: a square with its corners off."""
    c = h - cut
    return [(h, y, -c), (h, y, c), (c, y, h), (-c, y, h), (-h, y, c), (-h, y, -c), (-c, y, -h), (c, y, -h)]


def sleeve(q, ch, y0, y1, h, inner, cut=1.0):
    q.loft(ch, FLAT, [square(y0, inner, cut * inner / h), square(y0, h, cut), square(y1, h, cut), square(y1, inner, cut * inner / h), square(y0, inner, cut * inner / h)], False)


def crack(q, pts, r=0.13):
    pipe(q, "Hardware", pts, r, 4, 1)


def build():
    b = Remake("JunkMortar3", (16, 20, 20), PAINTS, MESHES)
    p = b.node("keep", soft=0)
    foot(p)
    with p.placed(M):
        drain(p)
    sled(p)
    jack(p)
    loader(p)
    spares(p)
    chips(p, 14, 3, "Primary", 1.0)
    chips(p, 8, 5, "Secondary", 0.9)
    junk_look(b)
    return b


def foot(p):
    """A round foot of old planks and plates, nailed to a black rim."""
    p.slab("Hardware", frame((0, 0, -10), (1, 0, 0), (0, 1, 0)), disc_points(7.3, 20), 1.1, 0.3)
    boards = (("Secondary", -6.7, -4.0), ("Red", -3.8, -1.2), ("Detail", -1.0, 1.7), ("Accent", 1.9, 4.2), ("Primary", 4.4, 6.7))
    disc = disc_points(6.9, 20)
    for i, (ch, a, c) in enumerate(boards):
        cut = clip(clip(disc, 0, 1, -a), 0, -1, c)
        p.slab(ch, frame((0, 0, -9.0 + 0.04 * (i % 2)), (1, 0, 0), (0, 1, 0)), cut, 0.45, 0.1)
        x = math.sqrt(max(0, 6.3**2 - ((a + c) / 2) ** 2))
        for s in (1, -1):
            stud(p, (s * x, (a + c) / 2, -8.5), (0, 0, 1), 0.36)
    for x0 in (-4.6, 4.3):
        p.bent("Hardware", [(x0, -5.3, -8.45), (x0 + 0.3, 0, -8.35), (x0 - 0.2, 5.2, -8.45)], [0.9] * 3, 0.3, (1, 0, 0))


def drain(p):
    """The pipe, drawn lying flat. The mouth is at y = 0, +z is to the back."""
    sleeve(p, "Detail", -14.6, -2.2, 3.15, 2.75)
    spun(p, "Hardware", (0, -10.0, 0), (0, -9.5, 0), [(0, 3.2), (1, 3.2)], 8)
    # steel hoops where the pipe lengths meet
    for y, ch in ((-12.2, "Hardware"), (-7.9, "Secondary"), (-4.3, "Hardware")):
        sleeve(p, ch, y - 0.45, y + 0.45, 3.55, 3.0, 1.1)
        for x, z in ((3.55, 1.6), (3.55, -1.6), (-3.55, 0), (1.6, 3.55), (-1.6, -3.55), (1.6, -3.55)):
            n = V((x, 0, z)).normalized() if abs(x) == abs(z) else V((math.copysign(1, x), 0, 0)) if abs(x) > abs(z) else V((0, 0, math.copysign(1, z)))
            stud(p, (x, y, z), n, 0.3)
    # the socket of the drain pipe is its mouth: thick, with one corner broken off
    inner, mid = 2.75, 4.25
    rings = [square(-2.5, inner, 0.8), square(-2.5, 3.5, 1.1), square(-1.9, mid, 1.3), square(0.0, mid, 1.3), square(0.0, inner, 0.8), square(-2.5, inner, 0.8)]
    for ring_ in rings[2:4]:  # the broken corner: front left
        for i, drop in ((5, 1.35), (6, 0.85)):
            x, y, z = ring_[i]
            ring_[i] = (x * 0.93, y - (drop if y > -1 else 0.0), z * 0.93)
    p.loft("Accent", FLAT, rings, False)
    sleeve(p, "Hardware", -0.45, 0.06, 3.05, 2.65, 0.9)
    tube(p, "Hardware", [(-9.5, 2.72), (-0.45, 2.72), (-0.45, 2.66), (-9.5, 2.66)], 8, Matrix.Rotation(math.pi / 8, 4, "Y"))
    # rebar that sticks out of the broken corner
    for a, m_, c in (((-3.5, -1.0, -2.6), (-4.3, 0.0, -3.0), (-4.9, -0.1, -2.5)), ((-2.6, -1.0, -3.5), (-2.8, 0.1, -4.2), (-2.3, 0.5, -4.6)), ((-3.2, -1.2, -3.1), (-3.9, -0.4, -3.9), (-3.8, 0.4, -4.4))):
        pipe(p, "Red", [a, m_, c], 0.2, 5, 1)
    for x, z in ((0, 4.25), (4.25, 0), (-4.25, 0), (2.0, 4.25), (-2.0, 4.25)):
        n = (math.copysign(1, x), 0, 0) if abs(x) > abs(z) else (0, 0, math.copysign(1, z))
        stud(p, (x, -1.0, z), n, 0.42)
    # a bent strap clamps a crack in the socket
    p.bent("Secondary", [(-1.0, -3.2, 3.3), (-1.0, -2.0, 4.45), (-1.0, 0.2, 4.45), (-1.0, 0.15, 3.3)], [1.1] * 4, 0.34, (1, 0, 0))
    stud(p, (-1.0, -1.1, 4.6), (0, 0, 1), 0.34)
    # cracks in the concrete, patches and a hole on the back
    crack(p, [(1.9, -2.3, 3.2), (1.3, -3.5, 3.22), (1.7, -5.0, 3.22), (0.9, -6.4, 3.22), (1.2, -7.4, 3.2)])
    crack(p, [(1.3, -3.5, 3.22), (0.4, -4.1, 3.22)], 0.1)
    crack(p, [(-2.0, -8.6, -3.22), (-1.1, -9.8, -3.22), (-1.6, -11.6, -3.22)])
    crack(p, [(1.6, -5.0, -3.22), (0.6, -5.8, -3.22), (1.0, -7.2, -3.22)])

    def back(u, v, y0=-11.6, y1=-8.6):
        return (2.0 - 4.0 * u, y0 + (y1 - y0) * v, 3.34)

    sheet(p, "Primary", back, 7, 5, 0.26, holes=[(0.5, 0.5, 0.18)], jag=0.32, seed=4)
    for x in (-0.45, 0.45):
        rod(p, "Red", (x, -11.3, 3.25), (x, -8.9, 3.25), 0.22)
    for u, v in ((0.12, 0.15), (0.88, 0.15), (0.88, 0.85)):
        stud(p, V(back(u, v)) + V((0, 0, 0.12)), (0, 0, 1), 0.3)
    sheet(p, "Secondary", lambda u, v: (-1.8 + 3.6 * u, -7.2 + 2.2 * v, -3.34), 5, 4, 0.26, jag=0.32, seed=8)
    for x in (-1.3, 1.3):
        stud(p, (x, -6.1, -3.5), (0, 0, -1), 0.3)
    wire(p, (0, -6.85, 0), (0, -6.0, 0), 4.05, 2.0, 0.17)
    # the socket is bolted round its face and patched on three sides with other people's sheet metal
    for i in range(8):
        a = TAU * i / 8 + 0.02
        if i != 5:  # the broken corner has none
            stud(p, (math.cos(a) * 3.62, 0.0, math.sin(a) * 3.62), (0, 1, 0), 0.36, "Hardware" if i % 3 else "Detail")
    sheet(p, "Primary", lambda u, v: (4.36, -1.9 + 1.75 * v, -2.4 + 3.6 * u), 6, 3, 0.22, holes=[(0.6, 0.5, 0.2)], jag=0.32, seed=31)
    sheet(p, "Secondary", lambda u, v: (-4.36, -1.8 + 1.6 * v, 2.3 - 3.2 * u), 6, 3, 0.22, jag=0.35, seed=33)
    sheet(p, "Red", lambda u, v: (2.6 - 2.4 * u, -1.85 + 1.7 * v, 4.36), 5, 3, 0.22, jag=0.35, seed=35)
    for x, z, y in ((4.5, -1.9, -0.6), (4.5, 0.8, -1.5), (-4.5, 1.8, -0.6), (-4.5, -0.6, -1.4)):
        stud(p, (x, y, z), (x, 0, 0), 0.3)
    weld(p, [(x * 3.72, -2.15, z * 3.72) for x, z in ((0.95, -0.5), (1.0, 0.45), (0.5, 0.98), (-0.45, 1.0), (-0.98, 0.5), (-1.0, -0.4))], 0.24)
    # a second sheet on the back, held by a bent strap, and rust where water runs off
    sheet(p, "Accent", lambda u, v: (-0.4 - 2.2 * u - 0.3 * v, -7.0 + 1.9 * v + 0.3 * u, 3.38), 4, 3, 0.24, jag=0.32, seed=37)
    p.bent("Hardware", [(3.3, -6.4, 2.3), (2.3, -6.2, 3.42), (-2.3, -5.6, 3.42), (-3.3, -5.4, 2.3)], [0.7] * 4, 0.28, (0, 1, 0))
    for x in (-1.7, 1.7):
        stud(p, (x, -5.9, 3.6), (0, 0, 1), 0.3)
    for u, v, at, seed in ((-2.0, -3.2, 3.2, 2), (1.8, -9.9, 3.2, 3), (-1.2, -13.2, 3.2, 5), (1.4, -10.6, -3.2, 7), (-1.4, -3.0, -3.2, 9), (1.6, -13.2, -3.2, 11)):
        z = at
        side = 1 if z > 0 else -1
        rust(p, lambda a, c, u=u, v=v, z=z, side=side: (u + (a - 0.5) * 2.0 * side, v + (c - 0.5) * 2.0, z), 0.5, 0.5, 0.45, 0.38, seed, lift=0.1)
    for side, seed in ((1, 13), (-1, 14)):
        rust(p, lambda a, c, side=side: (side * (2.0 + (a - 0.5) * 2.0), -1.1 + (c - 0.5) * 1.8, side * 4.27), 0.5, 0.5, 0.4, 0.36, seed, lift=0.08)
    # the closed end: a bolted iron cap
    sleeve(p, "Hardware", -15.4, -14.3, 3.55, 1.0, 1.1)
    spun(p, "Secondary", (0, -15.1, 0), (0, -16.0, 0), [(0, 2.4), (0.6, 2.2), (1, 1.2)], 10)
    for x, z in ((2.7, 0), (-2.7, 0), (0, 2.7), (0, -2.7)):
        stud(p, (x, -15.4, z), (0, -1, 0), 0.42)


def sled(p):
    """Two rusty side plates with runners, tied by three square bars. Drawn along the pipe."""
    outline = [(-15.4, -4.1), (-3.8, -3.7), (-3.0, -1.4), (-5.2, 0.5), (-8.0, 0.7), (-9.0, 2.2), (-14.2, 2.4), (-15.7, 0.5)]
    with p.placed(M):
        for s, ch, other, door in ((1, "Primary", "Secondary", "Accent"), (-1, "Primary", "Accent", "Detail")):
            f = frame((s * 3.65, 0, 0), (0, s, 0), (0, 0, 1))
            pts = [(y * s, z) for y, z in outline]
            p.slab(ch, f, pts if s > 0 else pts[::-1], 0.6, 0.16)
            x = s * 4.35
            for i in (0, 3, 5, 6):  # flanges welded along the edges
                (y0, z0), (y1, z1) = outline[i], outline[(i + 1) % len(outline)]
                inset = 0.35 if i == 0 else -0.35
                strap(p, [(x, y0 + 0.3, z0 + inset), (x, y1 - 0.3, z1 + inset)], 0.75, (0, -(z1 - z0), y1 - y0), "Hardware", 0.4)
            # a window cut into the plate, with ribs across it
            p.slab("Hardware", frame((s * 4.25, -11.6, -1.0), (0, s, 0), (0, 0, 1)), box(-2.1, -1.3, 2.1, 1.3, 0.5), 0.16, 0.0)
            for dy in (-1.0, 0.1, 1.2):
                rod(p, "Detail", (s * 4.5, -11.6 + dy - 0.35, -2.4), (s * 4.5, -11.6 + dy + 0.35, 0.4), 0.22)
            # a crooked patch and a bolted plate
            sheet(p, other, lambda u, v, s=s: (s * 4.42, -8.6 + 3.6 * u + 0.3 * v, -2.7 + 2.5 * v - 0.2 * u), 5, 4, 0.22, jag=0.3, seed=12 + s)
            p.slab(door, frame((s * 4.25, -12.4, 1.45), (0, s, 0), (0, 0, 1)), box(-1.5, -0.6, 1.5, 0.6, 0.3), 0.35, 0.1)
            for y, z in ((-13.5, 1.45), (-11.3, 1.45), (-14.6, -2.9), (-8.1, -2.3), (-5.2, -0.3), (-4.6, -2.8), (-14.6, 0.2)):
                stud(p, (s * 4.45, y, z), (s, 0, 0), 0.34)
            weld(p, [(s * 4.3, -8.9 + 0.35 * i, 1.9 - 0.5 * i) for i in range(5)], 0.2)
            # the pivot near the end, where the rear strut holds the sled
            rod(p, "Hardware", (s * 4.0, -13.9, 0), (s * 5.2, -13.9, 0), 1.25, 10)
            rod(p, "Accent", (s * 5.1, -13.9, 0), (s * 5.7, -13.9, 0), 0.62, 6)
        for y in (-13.6, -9.9, -5.4):
            p.slab("Hardware", frame((0, y, -4.1), (1, 0, 0), (0, 1, 0)), box(-4.25, -0.55, 4.25, 0.55, 0.2), 0.6, 0.12)
            for x in (-2.3, 2.3):
                stud(p, (x, y, -4.15), (0, 0, -1), 0.32)
    # two short struts from the foot to the pivots
    for s in (1, -1):
        low, top = V((s * 4.75, -3.6, -8.5)), S(13.9, s * 4.75)
        rod(p, "Secondary", low, top, 0.62, 8)
        collar(p, "Hardware", low.lerp(top, 0.4), top - low, 0.88, 0.6)
        collar(p, "Detail", low.lerp(top, 0.68), top - low, 0.82, 0.5)
        p.slab("Hardware", frame((s * 4.75, -3.6, -8.65), (1, 0, 0), (0, 1, 0)), box(-0.95, -1.2, 0.95, 1.2, 0.45), 0.55, 0.12)
        for y in (-4.4, -2.8):
            stud(p, (s * 4.75, y, -8.1), (0, 0, 1), 0.3)
    # a rope of wire holds the sled down on the left
    pipe(p, "Detail", [(-4.4, -0.9, -3.0), (-5.3, 0.4, -5.6), (-5.0, 1.6, -8.5)], 0.18, 5, 3)
    collar(p, "Hardware", (-5.0, 1.55, -8.2), (0, 0, 1), 0.55, 0.6)


def jack(p):
    low, top = V((0, 6.9, -7.9)), S(5.2, 0, -3.9)
    u = (top - low).normalized()
    mid = low.lerp(top, 0.56)
    rod(p, "Secondary", low, mid, 1.25, 12, 0.3)
    rod(p, "Detail", mid - u * 0.3, top, 0.66, 10)
    for t, r, ch in ((0.1, 1.5, "Hardware"), (0.32, 1.42, "Accent"), (0.55, 1.65, "Hardware")):
        collar(p, ch, low.lerp(top, t), u, r, 0.6, 12)
    collar(p, "Accent", low.lerp(top, 0.8), u, 0.98, 0.5)
    # the yoke under the pipe and the two pins
    for e, r in ((low, 0.75), (top, 0.85)):
        rod(p, "Hardware", e - V((1.45, 0, 0)), e + V((1.45, 0, 0)), r, 10)
        for s in (1, -1):
            stud(p, e + V((s * 1.45, 0, 0)), (s, 0, 0), 0.45, "Accent")
    for x in (-1.05, 1.05):
        p.bent("Primary", [S(3.9, x, -3.3), top + V((x, 0, 0)), S(6.6, x, -3.3)], [0.9, 1.0, 0.9], 0.36, (0, 1, 0))
    p.slab("Hardware", frame((0, 0, -0.0) , (1, 0, 0), (0, 1, 0)) @ Matrix.Translation((0, 7.0, -8.75)), box(-2.5, -1.7, 2.5, 1.6, 0.8), 0.55, 0.15)
    p.slab("Primary", frame((0, 0, -8.2), (1, 0, 0), (0, 1, 0)) @ Matrix.Translation((0, 7.0, 0)), box(-2.1, -1.35, 2.1, 1.25, 0.6), 0.3, 0.08)
    for x in (-1.55, 1.55):
        for y in (6.1, 7.85):
            stud(p, (x, y, -7.9), (0, 0, 1), 0.34)
        p.slab("Secondary", frame((x, 6.9, -8.0), (0, 1, 0), (0, 0, 1)), [(-0.9, 0), (0.9, 0), (0.35, 0.9), (-0.35, 0.9)], 0.3, 0.06)
    # a hand pump beside it with its hose
    rod(p, "Accent", (2.9, 4.9, -8.6), (2.9, 4.9, -6.6), 0.75, 10)
    collar(p, "Hardware", (2.9, 4.9, -7.0), (0, 0, 1), 0.95, 0.5)
    rod(p, "Detail", (2.9, 4.9, -6.7), (4.3, 3.4, -5.2), 0.22)
    rod(p, "Red", (4.05, 3.67, -5.47), (4.65, 3.03, -4.83), 0.45, 8)
    pipe(p, "Hardware", [(2.9, 5.5, -7.8), (2.7, 7.4, -6.6), low.lerp(top, 0.2) + V((1.2, 0.2, 0))], 0.32, 6, 3)
    collar(p, "Detail", (2.78, 6.9, -6.95), (-0.15, 0.85, 0.5), 0.5, 0.6)


def shell(p, a, b, r, body, band_ch):
    """A finned shell with its nose at b."""
    a, b = V(a), V(b)
    n = (b - a).length
    spun(p, "Hardware", a, a.lerp(b, 0.36), [(0, r * 0.42), (0.85, r * 0.36), (1, r * 0.75)], 8)
    spun(p, body, a.lerp(b, 0.3), b, [(0, r * 0.5), (0.2, r), (0.6, r), (0.85, r * 0.62), (1, r * 0.18)], 14)
    spun(p, band_ch, a.lerp(b, 0.57), a.lerp(b, 0.68), [(0, r * 1.07), (1, r * 1.07)], 14)
    spun(p, "Detail", a.lerp(b, 0.93), a.lerp(b, 1.04), [(0, r * 0.34), (1, r * 0.1)], 8)
    place = along(a, b)
    for i in range(4):
        m = place @ Matrix.Rotation(math.pi * (i + 0.5) / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
        p.slab("Detail", m @ Matrix.Translation((0, 0, -0.13)), [(r * 0.25, 0.02 * n), (r * 1.0, 0.0), (r * 1.0, 0.16 * n), (r * 0.25, 0.3 * n)], 0.26, 0.0)


def loader(p):
    """A bent arm of angle iron behind the pipe holds the next shell in a claw."""
    base, elbow, hand = V((0, -6.0, -8.6)), V((0, -8.5, -1.2)), V((0, -6.6, 5.0))
    p.slab("Hardware", frame((0, -6.0, -8.75), (1, 0, 0), (0, 1, 0)), box(-2.2, -1.2, 2.2, 1.2, 0.5), 0.6, 0.15)
    for x in (-0.75, 0.75):
        o = V((x, 0, 0))
        p.bent("Secondary", [base + o, elbow + o], [1.1, 0.95], 0.5, (0, 1, 0.3))
        p.bent("Secondary", [elbow + o, hand + o + V((0, -1.6, -0.4))], [0.95, 0.8], 0.45, (0, 1, -0.3))
        stud(p, (x * 2.4, -5.3, -8.15), (0, 0, 1), 0.34)
        stud(p, (x * 2.4, -6.7, -8.15), (0, 0, 1), 0.34)
    for a, c, t in ((base, elbow, 0.25), (base, elbow, 0.55), (base, elbow, 0.82), (elbow, hand + V((0, -1.6, -0.4)), 0.35), (elbow, hand + V((0, -1.6, -0.4)), 0.7)):
        q = a.lerp(c, t)
        rod(p, "Detail", q - V((1.1, 0, 0)), q + V((1.1, 0, 0)), 0.3)
    rod(p, "Hardware", elbow - V((1.45, 0, 0)), elbow + V((1.45, 0, 0)), 1.3, 12)
    for s in (1, -1):
        rod(p, "Accent", elbow + V((s * 1.4, 0, 0)), elbow + V((s * 1.9, 0, 0)), 0.6, 6)
    d = V((0, math.sin(math.radians(28)), math.cos(math.radians(28))))
    a, c = hand - d * 3.3, hand + d * 4.3
    shell(p, a, c, 1.55, "Primary", "Accent")
    for x in (-0.75, 0.75):
        q = base.lerp(elbow, 0.68) + V((x, 0, 0))
        wire(p, q - (elbow - base) * 0.07, q + (elbow - base) * 0.07, 0.68, 2.5, 0.17)
    # the claw: two clamps round the shell on one spine
    for t in (0.42, 0.56):
        collar(p, "Hardware", a.lerp(c, t), d, 1.82, 0.45, 12)
    back = V((0, -d.z, d.y))
    p.bent("Accent", [a.lerp(c, 0.36) + back * 1.9, a.lerp(c, 0.62) + back * 1.9], [0.8, 0.8], 0.45, (1, 0, 0))
    rod(p, "Hardware", hand + V((0, -1.6, -0.4)) - V((1.1, 0, 0)), hand + V((0, -1.6, -0.4)) + V((1.1, 0, 0)), 0.55, 8)
    wire(p, hand + V((0, -1.6, -0.9)), hand + V((0, -1.5, -0.2)), 1.05, 2.0, 0.16)


def spares(p):
    """One shell stands ready on each side, in a ring of bent strap on two posts."""
    for s, body, band_ch, high in ((1, "Secondary", "Accent", 6.8), (-1, "Accent", "Hardware", 6.2)):
        x, y = s * 6.15, 1.8
        shell(p, (x, y, -8.5), (x, y, -8.5 + high), 1.3, body, band_ch)
        flat_ring(p, "Hardware", (x, y), -5.0, -4.45, 1.25, 1.75, 12, 0.0)
        for dy in (-1.6, 1.6):
            rod(p, "Detail", (s * 6.0, y + dy * 1.15, -8.6), (s * 6.1, y + dy, -4.7), 0.3)
            collar(p, "Primary", (s * 6.04, y + dy * 1.08, -7.9), (0, 0, 1), 0.55, 0.6, 6)
        p.bent("Hardware", [(s * 6.1, y - 1.7, -4.75), (s * 4.3, y - 2.4, -4.6)], [0.5, 0.5], 0.35, (0, 0, 1))
