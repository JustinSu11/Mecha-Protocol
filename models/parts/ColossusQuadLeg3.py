"""Hoplite: a four-legged mech's leg with a great round bronze shield on its knee, a greave with a deep blue band down its blade and
a spear head as its point.

The round shield with its lambda, the greaves and the hanging strips follow the armor of the Greek hoplite
(https://www.britishmuseum.org/collection, Greek and Roman arms and armour). The leg follows the scorpion of the reference sheet
(photo by Paisley Scotland, CC BY) and the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ColossusQuadLeg2 import (
    ANKLE, FRONT, HIP, KNEE, RISE, SHIN, TIP, WAY, V, Xv, Yv, Zv, bar, bolt_, cuff, drum, hexcol, inside, joint, make, on, rect, root, thigh_at,
    under_thigh,
)

GRADE = "Colossus"
PAINTS = dict(
    Primary="#a9752f",  # bronze
    Secondary="#25468c",  # deep blue
    Accent="#e6c063",  # polished brass
    Hardware="#141519",
    Detail="#737b86",
    Glow="#ff8c0a",
)
GLOW = "#ff8c0a"
PLAIN = 9700
MESHES = __import__("parts.ColossusQuadLeg2", fromlist=["MESHES"]).MESHES


def fire(point):
    q = V(point)
    return STEPS, 0.6 + 0.5 * noise.noise(q * 0.55) + 0.3 * noise.noise(q * 1.4 + V((2.0, 7.1, 3.3)))


STEPS = [(0.6, 0.12, 0.0), (0.9, 0.24, 0.0), (1.0, 0.4, 0.01), (1.0, 0.62, 0.08), (1.0, 0.88, 0.4)]
SHADES = {f"Glow.{cap}": lit(GLOW, fire) for cap in ("Thigh", "Shin", "Foot")}


def lerped(table, t):
    """A row of numbers at t from a table of (t, numbers...)."""
    for a, b in zip(table, table[1:]):
        if t <= b[0]:
            break
    k = min(max((t - a[0]) / (b[0] - a[0]), 0), 1)
    return [x + (y - x) * k for x, y in zip(a[1:], b[1:])]


# ---------------------------------------------------------------- the shield


def shield(p):
    n = (FRONT - SHIN * 0.12).normalized()
    u = Yv
    w = n.cross(u).normalized()
    w = w if w.z > 0 else -w
    c = on(-2.15, 3.6)

    def at(a, r, d):
        return c + u * math.cos(a) * r + w * math.sin(a) * r + n * d

    def disc(q, ch, r, d0, d1, sides=20, cham=0.3):
        spun(q, ch, c + n * d0, c + n * d1, [(0, r - cham), (cham / (d1 - d0), r), (1 - cham / (d1 - d0), r), (1, r - cham)], sides)

    def band(q, ch, r0, r1, d0, d1, sides=20):
        spun(q, ch, c + n * d0, c + n * d1, ring(r0, r1, d1 - d0, 0.18), sides)

    def flat(a, r, d):
        """A plane on the shield: x around it, y outward."""
        out = u * math.cos(a) + w * math.sin(a)
        return face(at(a, r, d), out.cross(n), out, n)

    k = p.far
    # The arm that holds it on the knee.
    k.loft("Hardware", along(KNEE, c + n * 0.5, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.9, -2.2, 1.9, 2.2, 0.5)] for z in (0, (c + n * 0.5 - KNEE).length)])
    disc(k, "Hardware", 4.6, 0.0, 1.3)
    disc(k, "Glow", 6.8, 1.05, 1.75, cham=0.15)
    disc(k, "Primary", 7.5, 1.6, 2.5)
    band(k, "Accent", 6.55, 7.8, 2.1, 3.3)
    band(k, "Secondary", 4.3, 6.05, 2.3, 2.95)
    band(k, "Glow", 5.95, 6.65, 2.35, 2.75)
    for i in range(8):
        k.slab("Accent", flat(TAU * i / 8, 6.3, 2.6), rect(1.5, 0.95), 0.55, 0.15)
    band(k, "Accent", 3.8, 4.5, 2.35, 3.35)
    disc(k, "Primary", 4.0, 2.4, 3.2)
    # The lambda in the middle.
    lam = [(-2.7, -2.3), (-1.3, -2.3), (0.0, 0.8), (1.3, -2.3), (2.7, -2.3), (0.65, 2.8), (-0.65, 2.8)]
    k.slab("Secondary", face(c + n * 3.1, u, w, n), lam, 0.55, 0.12)
    for x, y in ((-2.0, -2.3), (2.0, -2.3), (0, 2.25)):
        spun(k, "Accent", at(0, 0, 3.4) + u * x + w * (y + 0.05), at(0, 0, 3.94) + u * x + w * (y + 0.05), [(0, 0.34), (0.6, 0.34), (1, 0.14)], 5)
    # A Greek key in brass all around the blue band.
    key = [(-1.1, -0.8), (1.0, -0.8), (1.0, 0.8), (-0.55, 0.8), (-0.55, -0.02), (0.3, -0.02), (0.3, 0.34), (-0.15, 0.34), (-0.15, 0.45), (0.6, 0.45), (0.6, -0.42), (-1.1, -0.42)]
    for i in range(12):
        k.slab("Accent", flat(TAU * i / 12, 5.15, 2.85), key, 0.3, 0.0)
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        spun(k, "Detail", at(a, 7.18, 3.05), at(a, 7.18, 3.67), [(0, 0.42), (0.6, 0.42), (1, 0.17)], 5)
    for i in range(16):
        a = TAU * i / 16
        bolt_(p.trim, at(a, 7.18, 3.25), n, 0.24, "Primary")
    # Seen from the side and from behind: clamps around the light, spokes over its back, and a hub with a ring.
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        # A tapered hook that reaches from the back over the edge of the rim: how deep, from and to which radius, half width.
        hook = ((0.45, 6.7, 7.35, 0.75), (1.15, 6.85, 7.95, 0.68), (2.15, 7.45, 8.0, 0.45), (2.7, 7.6, 7.9, 0.2))
        side = (at(a, 1, 0) - c).cross(n)
        k.loft("Detail", FLAT, [[tuple(at(a, r, d) + side * x) for r, x in ((r0, -wide), (r0, wide), (r1, wide * 0.8), (r1, -wide * 0.8))] for d, r0, r1, wide in hook])
        bolt_(p.trim, at(a, 7.95, 1.4), at(a, 1, 0) - c, 0.3)
        out = at(a, 1, 0) - c
        k.loft("Accent", FLAT, [[tuple(at(a, r, d) + out.cross(n) * x) for x, d in ((-0.45, 0.55), (0.45, 0.55), (0.45, 1.2), (-0.45, 1.2))] for r in (4.0, 7.3)])
        bolt_(p.trim, at(a, 5.6, 0.55), -n, 0.3)
    band(k, "Detail", 2.8, 3.8, -0.35, 0.3, 12)
    for i in range(6):
        bolt_(p.trim, at(TAU * i / 6, 3.3, -0.35), -n, 0.3)
        bolt_(p.trim, at(TAU * i / 6 + 0.5, 4.1, 0.0), -n, 0.25, "Accent")


# ---------------------------------------------------------------- the greave

# t, how far in front of the bone, half width, half height
GREAVE = [(6.2, 3.0, 3.5, 2.8), (10.6, 3.7, 4.3, 3.4), (15.6, 3.1, 3.6, 2.9), (21.6, 2.3, 3.0, 2.3)]
CUT = [(-1.0, -0.5), (-1.02, 0.15), (-0.78, 0.68), (-0.3, 0.86), (0, 1.0), (0.3, 0.86), (0.78, 0.68), (1.02, 0.15), (1.0, -0.5), (0.7, -0.62), (-0.7, -0.62)]


def cut(t, k=1.0, x=CUT):
    h, a, b = lerped(GREAVE, t)
    return [tuple(on(t, h + y * b * k, x_ * a * k)) for x_, y in x]


def plate(p, ch, t0, t1):
    """One plate of the greave, with a brass rim on both ends, a ridge down its front and a strap with a buckle on each flank."""
    k = p.far
    ts = [t0, t0 + 0.3, (t0 + t1) / 2, t1 - 0.3, t1]
    k.loft(ch, FLAT, [cut(t, s) for t, s in zip(ts, (0.9, 1.0, 1.03, 1.0, 0.9))])
    for t in (t0 + 0.55, t1 - 0.55):
        pipe(k, "Accent", [V(q) for q in cut(t, 1.08)[:9]], 0.32, 4, 1)
    mid = (t0 + t1) / 2
    pipe(k, "Accent", [V(cut(t, 1.03)[4]) for t in (t0 + 0.6, mid, t1 - 0.6)], 0.42, 5, 1)
    for s in (-1, 1):
        h, a, b = lerped(GREAVE, mid)
        f = face(on(mid, h - 0.3, s * a * 1.01), SHIN, FRONT, Yv * s)
        k.slab("Hardware", f, rect(t1 - t0 - 1.5, 1.1), 0.3, 0.05)
        k.slab("Detail", f @ Matrix.Translation((0.2, 0, 0.2)), rect(1.1, 1.65), 0.35, 0.08)
        k.slab("Accent", f @ Matrix.Translation((0.2, 0, 0.45)), rect(0.4, 1.2), 0.25, 0.0)
        for x in (-(t1 - t0) / 2 + 1.1, (t1 - t0) / 2 - 1.1):
            bolt_(p.trim, f @ V((x, 0, 0.3)), Yv * s, 0.33, "Accent")
        # The line of the calf muscle, beaten into the bronze above the strap.
        pts = [on(t, lerped(GREAVE, t)[0] + lerped(GREAVE, t)[2] * y, s * lerped(GREAVE, t)[1] * x) for t, x, y in ((t0 + 0.9, 0.95, 0.36), (mid, 0.86, 0.64), (t1 - 0.9, 0.95, 0.36))]
        pipe(p.trim, "Accent", pts, 0.24, 6, 4)
        for t in (t0 + 0.55, t1 - 0.55):
            for i in (1, 2, 6, 7):
                q = V(cut(t, 1.14)[i])
                bolt_(p.trim, q, q - on(t, lerped(GREAVE, t)[0]), 0.24, "Detail")


def shin(p):
    drum(p, KNEE, 2.8, 6.3)
    inside(p, plate="Primary", cap="Accent")
    k = p.far
    shield(p)
    # Behind the greave: the light, held by black clamps that show in the gaps between the plates.
    a, b = on(4.0, 2.7), on(21.4, 2.2)

    def light(t, r):
        c = a.lerp(b, (t - 4.0) / 17.4)
        u = (Yv - SHIN * SHIN.y).normalized()
        v = SHIN.cross(u)
        return [tuple(c + u * math.cos(TAU * i / 6 + TAU / 12) * r + v * math.sin(TAU * i / 6 + TAU / 12) * r) for i in range(6)]

    # Thinner toward the foot, where the greave gets narrow, so that it stays inside the lowest plate.
    k.loft("Glow", FLAT, [light(t, r) for t, r in ((4.0, 2.5), (4.4, 2.9), (13.0, 2.9), (15.8, 2.35), (21.0, 1.6), (21.4, 1.2))])
    for t in (5.2, 11.15, 16.15):
        c = a.lerp(b, (t - 4.0) / 17.4)
        hexcol(k, "Hardware", c - SHIN * 0.25, c + SHIN * 0.25, 3.2, 0.1)
        bar(p, on(t, 0.0), c, 0.8)
        for s in (-1, 1):
            h, wide, high = lerped(GREAVE, t)
            bar(p, on(t, h, s * 2.0), on(t, h - 0.2, s * wide * 0.96), 0.4, "Detail")
    for y in (-1, 1):
        for t in (11.1, 16.1):
            h, wide, high = lerped(GREAVE, t)
            spun(k, "Detail", on(t - 0.9, h + 0.6, y * wide * 0.72), on(t + 0.9, h + 0.6, y * wide * 0.72), [(0, 0.5), (1, 0.5)], 6)
    plate(p, "Primary", 6.2, 10.4)
    plate(p, "Secondary", 11.9, 15.4)
    plate(p, "Primary", 16.9, 21.6)
    # The knee cop: a small bronze plate under the shield, that closes the greave at the top.
    k.loft("Primary", FLAT, [cut(3.0, 0.62), cut(3.6, 0.78), cut(5.0, 0.86), cut(5.7, 0.7)])
    pipe(k, "Accent", [V(q) for q in cut(5.0, 0.93)[:9]], 0.3, 4, 1)
    cuff(p)


# ---------------------------------------------------------------- the thigh


def thigh(p):
    root(p)
    under_thigh(p)
    k = p.far

    def shell_(ch, t0, t1, wide, high, lift):
        def ring_(t, s):
            return [tuple(thigh_at(t, lift + y * high * s, x * wide * s)) for x, y in CUT]

        k.loft(ch, FLAT, [ring_(t0, 0.86), ring_(t0 + 0.35, 1.0), ring_(t1 - 0.35, 1.04), ring_(t1, 0.94)])
        pipe(k, "Accent", [V(q) for q in ring_(t1 - 0.65, 1.1)[:9]], 0.32, 4, 1)
        pipe(k, "Accent", [V(ring_(t, 1.04)[4]) for t in (t0 + 0.5, t1 - 0.8)], 0.4, 5, 1)
        for s in (-1, 1):
            for t in (t0 + 1.1, t1 - 1.8):
                bolt_(p.trim, thigh_at(t, lift + high * 0.7, s * wide * 0.79), RISE + Yv * s * 0.8, 0.42, "Detail")
            f = face(thigh_at((t0 + t1) / 2 - 0.3, lift + high * 0.66, s * wide * 0.8), WAY, (RISE - Yv * s * 0.9).normalized(), (RISE * 0.9 + Yv * s).normalized())
            k.slab("Secondary", f, rect(t1 - t0 - 2.4, 1.3), 0.35, 0.1)
            for x in (-1.0, 0.0, 1.0):
                bolt_(p.trim, f @ V((x, 0, 0.35)), f.to_3x3().col[2], 0.26, "Accent")

    shell_("Primary", 3.6, 9.4, 3.8, 3.4, 1.0)
    hexcol(k, "Glow", thigh_at(8.8, 1.2), thigh_at(10.8, 1.2), 2.5, 0.2)
    shell_("Primary", 10.2, 16.0, 3.5, 3.1, 1.1)
    # Hanging strips of blue leather with brass ends on a rail along each flank.
    for s in (-1, 1):
        bar(p, thigh_at(4.3, 1.2, s * 4.5), thigh_at(16.4, 1.2, s * 4.5), 0.55, "Accent")
        for t in (6.0, 13.0):
            bar(p, thigh_at(t, 0.6, 0), thigh_at(t, 1.2, s * 4.5), 0.5)
        for i in range(5):
            t = 4.8 + i * 2.6
            f = face(thigh_at(t, 1.4, s * (4.5 + 0.1 * (i % 2))), WAY, RISE, Yv * s)
            sign = 1 if f.to_3x3().col[0].dot(WAY) > 0 else -1
            long = 5.2 - i * 0.35
            k.slab("Secondary", f, [(-1.0, -long), (1.0, -long), (1.0, 0.7), (-1.0, 0.7)], 0.55, 0.14)
            tip = [(-1.1, -long - 0.3), (0.0, -long - 1.5), (1.1, -long - 0.3), (1.1, -long + 0.8), (-1.1, -long + 0.8)]
            k.slab("Accent", f @ Matrix.Translation((0, 0, -0.1)), tip, 0.8, 0.14)
            bolt_(k, f @ V((0, 0.1, 0.55)), Yv * s, 0.44, "Accent")
            for y in (-1.3, -2.7):
                bolt_(p.trim, f @ V((0, y, 0.55)), Yv * s, 0.3, "Detail")


# ---------------------------------------------------------------- the spear


def foot(p):
    drum(p, ANKLE, 2.0, 3.1)
    k = p.far
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))

    def at(t):
        return ANKLE.lerp(TIP, t)

    # The socket, bound with a blue band.
    spun(k, "Accent", at(0.14), at(0.3), [(0, 1.8), (0.15, 2.15), (0.85, 1.95), (1, 1.6)], 10)
    spun(k, "Secondary", at(0.29), at(0.38), [(0, 1.65), (1, 1.6)], 10)
    spun(k, "Accent", at(0.37), at(0.43), [(0, 1.85), (1, 1.75)], 10)
    for i in range(6):
        a = TAU * i / 6
        side = d.cross(out)
        way = out * math.cos(a) + side * math.sin(a)
        bolt_(k, at(0.22) + way * 2.0, way, 0.42, "Detail")
    # The head: one leaf of bronze with a sharp ridge down each face and bright edges.
    shape = [(0.4, 1.35, 1.6), (0.53, 2.1, 1.45), (0.7, 1.35, 1.0), (1.0, 0.08, 0.08)]
    rings = [[tuple(at(t) + out * w * x + Yv * th * y) for x, y in ((1, 0), (0.3, 0.75), (0, 1), (-0.3, 0.75), (-1, 0), (-0.3, -0.75), (0, -1), (0.3, -0.75))] for t, w, th in shape]
    k.loft("Primary", FLAT, rings)
    for s in (-1, 1):
        pipe(k, "Accent", [at(t) + out * s * w for t, w, th in shape[:3]] + [at(0.97) + out * s * 0.25], 0.25, 4, 1)
        pipe(k, "Accent", [at(t) + Yv * s * th for t, w, th in shape[:3]] + [at(0.94) + Yv * s * 0.22], 0.28, 4, 1)


def build():
    b = make("ColossusQuadLeg3", PAINTS, thigh, shin, foot)
    b.shine = dict(Primary=(0.7, 0.34), Secondary=(0.45, 0.4), Accent=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    return b
