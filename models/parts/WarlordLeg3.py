"""Standard Bearer: a crimson lacquer leg with a ram's head on its knee and bone-white war streamers flying from its shin.

The streamers follow the swallow-tailed war banners of Japan (https://en.wikipedia.org/wiki/Nobori) and Europe
(https://en.wikipedia.org/wiki/Pennon), the knee's head a mouflon ram (https://en.wikipedia.org/wiki/Mouflon). The bent mech leg
follows the digitigrade legs of Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5
(https://store.steampowered.com/app/784080) and MechWarrior Online (https://store.steampowered.com/app/342200).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.WarlordLeg import (ANKLE, HIP, KNEE, MESHES, Xv, Yv, Zv, blade, collar, cords, core, disc, drum, fire, hose, make, plate,
                              inset, ram, rivet_, rod, stud, turned)

GRADE = "Warlord"
PAINTS = dict(
    Primary="#a01c38",  # crimson lacquer
    Secondary="#2a2228",  # black lacquer
    Accent="#c89a45",  # brass
    Ivory="#e8ddc2",  # bone
    Hardware="#151418",
    Detail="#6f7580",
    Glow="#ff3c8c",
)
GLOW = "#ff3c8c"
PLAIN = 10500


def rose(point):
    return [(0.25, 0.0, 0.07), (0.55, 0.01, 0.18), (0.95, 0.05, 0.34), (1.0, 0.18, 0.5), (1.0, 0.55, 0.75)], fire(point)[1]


SHADES = {f"Glow.{cap}": lit(GLOW, rose) for cap in ("Thigh", "Shin", "Foot")}
V = Vector


def streamer(p, x, pts, wides, seed):
    """A bone-white war streamer that flies back in the plane of the leg's side: it ripples, ends in two tails and has a crimson
    stripe on both faces. It hangs on a brass clasp at its front end."""
    s = 1 if x > 0 else -1
    path = curve([V((x, y, z)) for y, z in pts], 4)
    n = len(path) - 1
    edges = []
    for i, c in enumerate(path):
        t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        up = Xv.cross(t).normalized()
        if up.z < 0:
            up = -up
        at_ = i / n * (len(wides) - 1)
        k = min(int(at_), len(wides) - 2)
        w = (wides[k] + (wides[k + 1] - wides[k]) * (at_ - k)) * 1.38
        c = c + Xv * s * 0.38 * math.sin(i / n * math.pi * 2.6 + seed)
        edges.append((c, up, t, w))

    def cloth(ch, rows, thick):
        p.main.loft(ch, FLAT, [[tuple(c + u * a + Xv * s * thick), tuple(c + u * b + Xv * s * thick), tuple(c + u * b - Xv * s * thick),
                                tuple(c + u * a - Xv * s * thick)] for c, u, a, b in rows])

    body = edges[: n - 2]
    cloth("Ivory", [(c, u, -w, w) for c, u, _, w in body], 0.16)
    cloth("Primary", [(c, u, -w * 0.28, w * 0.28) for c, u, _, w in body[1:-1]], 0.31)
    c, u, t, w = body[-1]
    for k in (1, -1):  # the two tails
        tip = c + t * 2.3 + u * k * w * 0.85
        cloth("Ivory", [(c, u, min(k * w, k * w * 0.1), max(k * w, k * w * 0.1)), (tip, u, -0.04, 0.04)], 0.15)
    c, u, t, w = edges[0]
    turned(p, "Accent", c - u * (w + 0.35), c + u * (w + 0.35), [(0, 0.34), (0.08, 0.48), (0.92, 0.48), (1, 0.34)], 6, 18)
    for k in (1, -1):
        rivet_(p, c + u * k * (w + 0.45), u * k, 0.45)
    for j in (3, len(body) // 2, len(body) - 3):
        c, u, t, w = edges[j]
        for k in (-0.65, 0.65):
            rivet_(p, c + u * w * k + Xv * s * 0.14, Xv * s, 0.2)


def emblem(p, place, out, ridge):
    """A bone-white war badge on a lame, with a brass seam, a crimson stripe like the streamers', and big bolts around it."""
    inset(p, place, -0.6, 0.66, 0.46, 0.85, ridge, ch="Ivory", keel="Primary", studs=None, shape=(0.16, 1.0, 0.86, 0.42))
    for s in (-1, 1):
        for v in (-0.46, 0.5):
            stud(p, place(s * 0.76, v, 0.82), out, 0.3)


def thigh(p):
    drum(p, HIP, 2.5, 3.3)
    core(p, [(0, 0.0, 17.6), (0, 1.3, 13.2), (0, 2.2, 8.6), (0, 2.6, 4.2)], [1.7, 2.5, 2.4, 1.3], 7)
    for s in (-1, 1):
        a, b = HIP + V((s * 2.9, 0, -0.8)), KNEE + V((s * 2.9, -0.4, 1.0))
        spun(p.far, "Hardware", a, b, [(0, 0.85), (1, 0.85)], 6)
        for t in (0.25, 0.5, 0.75):
            collar(p, a.lerp(b, t), b - a, 1.15)
        hose(p, [(s * 2.0, -2.8, 18.0), (s * 2.6, -2.8, 13.4), (s * 2.3, -2.0, 8.2), (s * 1.9, -0.2, 3.4)])

    # The front: a broad crimson chest of four lames, each with a brass keel.
    for i, (at, up, w, h, shape) in enumerate((
        ((0, 2.7, 20.0), (0, -0.45, 1), 5.6, 4.6, [0.85, 1.0, 0.95, 0.65]),
        ((0, 4.0, 15.9), (0, -0.22, 1), 7.0, 4.6, [0.85, 1.0, 1.0, 0.85]),
        ((0, 4.6, 11.6), (0, -0.08, 1), 6.6, 4.6, [0.8, 1.0, 1.0, 0.95]),
        ((0, 4.6, 7.9), (0, 0.08, 1), 5.4, 3.0, [0.35, 0.8, 1.0, 0.95]),
    )):
        out = V((0, up[2], -up[1]))
        place = plate(p, "Primary", at, up, out, w, h, shape, 0.4, 0.85, rivets=False, ridge=0.6)
        emblem(p, place, out, 0.6)
    for z, y in ((18.0, 1.7), (13.8, 2.7), (9.8, 3.1)):
        turned(p, "Hardware", (-2.7, y, z), (2.7, y, z), [(0, 0.45), (0.04, 0.6), (0.96, 0.6), (1, 0.45)], 6, 16)

    # The cape: on each flank three layers of crimson leaves that fall to the back, each with a bone hem.
    for s in (-1, 1):
        out = Xv * s
        for k, (at, up, w, h) in enumerate((
            ((s * 4.3, -1.2, 18.3), (0, 0.42, 1), 5.6, 5.6),
            ((s * 4.0, -1.5, 14.0), (0, 0.55, 1), 5.0, 6.0),
            ((s * 3.7, -1.3, 9.8), (0, 0.7, 1), 4.2, 6.0),
        )):
            leaf = plate(p, "Secondary" if k == 1 else "Primary", at, up, out, w, h, [0.08, 0.6, 1.0, 0.85], 0.1, 0.7, "Ivory", True, 0.35, 0.35)
            cords(p, leaf, 0.1, 0.7, (-0.45, 0.45), 0.7)
            if k:
                pipe(p.far, "Accent", [leaf(0.1, -0.85, 1.05), leaf(0, 0, 1.2), leaf(0, 0.8, 1.1)], 0.24, 3, 1)
            for u, v in ((-0.66, 0.6), (0.66, 0.6), (0, -0.55)):
                stud(p, leaf(u, v, 0.68), out, 0.34)
        disc(p, (s * 4.95, HIP.y, HIP.z), out, 1.5, bolts=8)
        rod(p, (s * 2.8, -0.4, 15.0), (s * 4.0, -1.4, 14.6), 0.45, clamps=False)
        rod(p, (s * 2.8, 0.2, 10.4), (s * 3.7, -1.2, 10.2), 0.45, clamps=False)

    # The back: two black lames and the ram.
    for at, up, w, h in (((0, -3.7, 17.4), (0, 0.2, 1), 5.0, 5.0), ((0, -3.9, 12.4), (0, -0.16, 1), 4.4, 4.4)):
        out = V((0, -up[2], up[1]))
        place = plate(p, "Secondary", at, up, out, w, h, [0.45, 1.0, 1.0, 0.7], 0.4, 0.75, ridge=0.5)
        cords(p, place, -0.85, -0.35, (-0.45, 0.45), 0.75)
        plate(p, "Primary", V(at) + out.normalized() * 1.0, up, out, w * 0.36, h * 0.66, [0.3, 1.0, 0.7], 0.2, 0.45, None, False, 0.25)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 1.3, 2.5, 0)), place(s * 0.4, 0, 0.1), 0.35, clamps=False)
    turned(p, "Detail", (-2.1, -3.9, 9.4), (2.1, -3.9, 9.4), [(0, 0.55), (0.08, 0.8), (0.92, 0.8), (1, 0.55)], 8, 18)
    for s in (-1, 1):
        ram(p, (s * 1.2, -3.9, 9.4), (s * 1.2, -0.7, 3.3), 0.68)
    turned(p, "Detail", (-2.4, -0.7, 3.3), (2.4, -0.7, 3.3), [(0, 0.5), (0.08, 0.7), (0.92, 0.7), (1, 0.5)], 8, 18)
    rod(p, (0, -3.8, 10.0), (0, -1.4, 12.0), 0.6, clamps=False)


def rows_z(q, ch, rows):
    """A head's rings: (z, half width, front y, back y)."""
    rings = []
    for z, w, f, b in rows:
        h = f - b
        rings.append([(-w * 0.85, b, z), (-w, b + h * 0.45, z), (-w * 0.6, b + h * 0.85, z), (0, f, z), (w * 0.6, b + h * 0.85, z),
                      (w, b + h * 0.45, z), (w * 0.85, b, z), (0, b - 0.15, z)])
    q.loft(ch, FLAT, rings)


def ram_head(p):
    # A bone face: broad brow, long nose that hangs over the shin.
    rows_z(p.main, "Ivory", [(5.2, 1.4, 5.2, 3.8), (4.2, 2.4, 6.1, 3.6), (2.6, 2.5, 6.6, 3.8), (0.4, 1.6, 7.0, 4.6),
                             (-2.0, 1.15, 7.4, 5.3), (-3.6, 1.05, 7.3, 5.6), (-4.5, 0.6, 6.7, 5.7)])
    pipe(p.far, "Primary", [(0, 5.3, 5.3), (0, 6.75, 3.6), (0, 6.95, 1.6), (0, 7.45, -1.8)], 0.42, 4, 1)  # the war paint
    for s in (-1, 1):
        out = V((s * 0.8, 0.6, 0.05)).normalized()
        e = V((s * 1.95, 5.85, 2.2))
        turned(p, "Accent", e - out * 0.5, e + out * 0.35, [(0, 0.9), (1, 0.8)], 10, 24)
        turned(p, "Hardware", e, e + out * 0.45, [(0, 0.64), (1, 0.6)], 8, 24)
        turned(p, "Glow", e + out * 0.3, e + out * 0.7, [(0, 0.46), (0.6, 0.38), (1, 0.14)], 8, 18)
        blade(p, "Accent", [(s * 0.6, 6.7, 3.0), (s * 1.9, 6.2, 3.4), (s * 2.9, 4.8, 3.1)], [0.2, 0.4, 0.15], 0.4, (s * 0.3, 1, 0.3), None)
        spun(p.far, "Hardware", (s * 0.6, 7.0, -3.2), (s * 0.95, 7.55, -3.3), [(0, 0.42), (1, 0.3)], 6)  # the nostril
        pipe(p.far, "Hardware", [(s * 1.15, 6.6, -3.7), (s * 0.7, 7.3, -4.0), (0, 7.3, -4.1)], 0.16, 3, 1)  # the mouth
        # The great curled horn: up from the brow, back, down and forward again.
        horn = [(s * 1.6, 5.0, 4.8), (s * 2.9, 3.6, 7.0), (s * 4.1, 1.0, 6.3), (s * 4.5, 0.0, 3.0), (s * 4.6, 1.8, -0.2),
                (s * 4.4, 4.6, -0.3), (s * 4.5, 5.6, 2.0)]
        path = pipe(p.main, "Ivory", horn, lambda t: 1.4 - 1.15 * t, 8, 2)
        for i in range(1, len(path) - 2, 2):  # the rings of the horn
            t = i / (len(path) - 1)
            d = (path[i + 1] - path[i - 1]).normalized()
            r = (1.4 - 1.15 * t) * 1.16
            spun(p.far, "Secondary", path[i] - d * 0.16, path[i] + d * 0.16, [(0, r), (1, r)], 8)
        rod(p, KNEE + V((s * 1.5, 0, 1.0)), (s * 1.5, 4.4, 2.6), 0.45, clamps=False)
    disc(p, (0, 6.35, 4.3), (0, 1, 0.35), 0.8, bolts=6)


def shin(p):
    drum(p, KNEE, 2.3, 3.4)
    ram_head(p)
    core(p, [(0, 1.8, -3.2), (0, 1.2, -7.0), (0, -0.3, -11.6), (0, -1.9, -15.6)], [1.5, 2.3, 1.9, 1.0], 23)

    for i, (at, up, w, h, shape) in enumerate((
        ((0, 4.4, -6.2), (0, 0.14, 1), 5.8, 4.4, [0.75, 1.0, 0.95, 0.75]),
        ((0, 3.0, -10.4), (0, 0.4, 1), 5.6, 4.6, [0.7, 1.0, 1.0, 0.85]),
        ((0, 1.0, -14.4), (0, 0.55, 1), 4.4, 4.6, [0.45, 0.8, 1.0, 0.9]),
    )):
        out = V((0, up[2], -up[1]))
        place = plate(p, "Primary", at, up, out, w, h, shape, 0.42, 0.85, rivets=False, ridge=0.55)
        emblem(p, place, out, 0.55)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 0.55, -2.4, 0.4)), place(s * 0.22, 0, 0.1), 0.3, clamps=False)  # inside the ember

    for s in (-1, 1):
        a, b = KNEE + V((s * 2.5, -0.8, -1.4)), ANKLE + V((s * 2.2, 0.2, 1.4))
        spun(p.far, "Hardware", a, b, [(0, 0.7), (1, 0.7)], 6)
        for t in (0.22, 0.5, 0.78):
            collar(p, a.lerp(b, t), b - a, 1.0)
        hose(p, [(s * 1.6, 0.0, -0.4), (s * 2.0, -2.0, -5.4), (s * 1.8, -3.0, -11.0), (s * 1.4, -3.0, -16.4)], 0.32)

    # The banner poles: three axles through the shin, and on each end a streamer.
    for i, (root, pts, wides) in enumerate((
        ((1.2, -4.2), [(1.2, -4.2), (-1.8, -3.4), (-4.6, -3.0), (-6.6, -0.6)], [1.25, 1.35, 1.15, 0.9]),
        ((0.2, -8.3), [(0.2, -8.3), (-2.8, -8.0), (-5.0, -8.4), (-6.6, -6.4)], [1.15, 1.25, 1.05, 0.85]),
        ((-1.0, -12.2), [(-1.0, -12.2), (-3.4, -12.4), (-5.2, -13.4), (-6.5, -12.0)], [1.0, 1.1, 0.9, 0.7]),
    )):
        y, z = root
        turned(p, "Hardware", (-4.4, y, z), (4.4, y, z), [(0, 0.6), (0.03, 0.75), (0.97, 0.75), (1, 0.6)], 8, 20)
        for s in (-1, 1):
            disc(p, (s * 4.55, y, z), (s, 0, 0), 0.85, bolts=6)
            streamer(p, s * (3.9 - i * 0.1), pts, wides, i * 1.7 + s)

    # The calf: two black lames with a brass edge.
    for at, up, w, h, shape in (
        ((0, -2.9, -5.6), (0, 0.3, 1), 4.8, 5.4, [0.7, 1.0, 0.9, 0.55]),
        ((0, -3.6, -10.8), (0, -0.05, 1), 4.2, 4.8, [0.35, 0.75, 1.0, 0.95]),
    ):
        out = V((0, -up[2], up[1]))
        place = plate(p, "Secondary", at, up, out, w, h, shape, 0.45, 0.75)
        cords(p, place, -0.9, -0.45, (-0.45, 0.45), 0.75)
        plate(p, "Primary", V(at) + out.normalized() * 0.9, up, out, w * 0.36, h * 0.66, [0.3, 1.0, 0.7], 0.2, 0.45, None, False, 0.25)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 1.3, 2.4, 0)), place(s * 0.4, 0, 0.1), 0.35, clamps=False)

    turned(p, "Detail", (-1.9, -3.8, -12.8), (1.9, -3.8, -12.8), [(0, 0.55), (0.08, 0.8), (0.92, 0.8), (1, 0.55)], 8, 18)
    for s in (-1, 1):
        ram(p, (s * 1.05, -3.8, -12.8), (s * 1.05, -4.2, -17.8), 0.58)
    turned(p, "Detail", (-1.7, -4.2, -17.8), (1.7, -4.2, -17.8), [(0, 0.5), (0.08, 0.68), (0.92, 0.68), (1, 0.5)], 8, 18)
    spun(p.far, "Hardware", (0, -4.2, -17.8), (0, -2.6, -18.5), [(0, 0.7), (1, 0.7)], 6)
    spun(p.far, "Hardware", (0, -1.2, -12.0), (0, -3.8, -12.8), [(0, 0.6), (1, 0.6)], 6)


def foot(p):
    drum(p, ANKLE, 2.0, 3.3)
    core(p, [(0, -2.0, -20.0), (0, -0.4, -21.4), (0, 1.4, -22.4)], [1.4, 1.9, 1.1], 29)
    p.far.slab("Hardware", face((0, -1.0, -23.6), X, Y, Z), box(-2.6, -2.3, 2.6, 2.2, 0.7), 0.8, 0.15)
    plate(p, "Primary", (0, 0.75, -20.6), (0, -0.85, 0.55), (0, 0.55, 0.85), 4.8, 3.4, [0.7, 1.0, 0.75], 0.45, 0.65, "Accent", True, 0.35, 0.3)
    # Two broad toes and a heel, each with a plate on it and shod with a split brass hoof.
    for x0, y0, x1, y1, w in ((1.3, -0.4, 2.7, 7.3, 2.0), (-1.3, -0.4, -2.7, 7.3, 2.0), (0, -1.8, 0, -7.2, 2.0)):
        a, b = V((x0, y0, -23.0)), V((x1, y1, -24.1))
        way = V((b.x - a.x, b.y - a.y, 0)).normalized()
        side = way.cross(Zv)

        def top(t, high):
            return high * (1.15 - 0.45 * t)

        def slab(node, ch, spots, lo=0.0, hi=1.0):
            """Rings along the toe: (t, inner u, outer u, height of the top, bottom)."""
            rings = []
            for t, u0, u1, z1, z0 in spots:
                q = a.lerp(b, t)
                m = u1 - (u1 - u0) * 0.22
                rings.append([tuple(q + side * w * u + Zv * v) for u, v in ((u0, z0), (u0, z1 * 0.94), (u0 + (u1 - u0) * 0.3, z1), (m, z1 * 0.82), (u1, z1 * 0.5), (u1, z0))])
            node.loft(ch, FLAT, rings)

        rings = []
        for t, k in ((0.0, 0.85), (0.34, 1.0), (0.66, 0.8)):
            q = a.lerp(b, t)
            rings.append([tuple(q + side * w * k * u + Zv * v) for u, v in ((-1, -0.6), (-0.8, top(t, 1.9) * 0.7), (0, top(t, 1.9)), (0.8, top(t, 1.9) * 0.7), (1, -0.6))])
        p.main.loft("Primary", FLAT, rings)
        # The plate on the toe: brass under crimson, a bone stripe down it, four bolts.
        for ch, half, lift in (("Accent", 0.66, 0.2), ("Primary", 0.52, 0.42)):
            p.far.loft(ch, FLAT, [[tuple(a.lerp(b, t) + side * w * half * k * u + Zv * v) for u, v in
                                   ((-1, top(t, 1.9) - 0.75), (-1, top(t, 1.9) * 0.86 + lift), (0, top(t, 1.9) + lift), (1, top(t, 1.9) * 0.86 + lift), (1, top(t, 1.9) - 0.75))]
                                  for t, k in ((0.1 + lift * 0.02, 0.8), (0.34, 1.0), (0.6 - lift * 0.03, 0.82))])
        pipe(p.far, "Ivory", [a.lerp(b, t) + Zv * (top(t, 1.9) + 0.47) for t in (0.16, 0.34, 0.53)], 0.24, 3, 1)
        for s in (-1, 1):
            for t in (0.2, 0.48):
                stud(p, a.lerp(b, t) + side * s * w * 0.4 + Zv * (top(t, 1.9) + 0.34), Zv, 0.27)
            stud(p, a.lerp(b, 0.34) + side * s * w * 0.9 + Zv * 0.55, side * s + Zv * 0.6, 0.3, "Detail")
        # The hoof: two claws of brass with a dark cleft, each sloping to its own point.
        for s in (-1, 1):
            u0, u1 = s * 0.09, s * 0.9
            spots = [(0.69, u0, u1, top(0.69, 1.35), -0.9), (0.84, u0, u1 * 0.92, top(0.84, 1.25), -0.9), (1.04, s * 0.2, s * 0.6, 0.0, -0.9)]
            slab(p.main, "Accent", spots)
            for t in (0.74, 0.86):
                stud(p, a.lerp(b, t) + side * s * w * 0.46 + Zv * (top(t, 1.3) - 0.04), Zv + side * s * 0.25, 0.24, "Detail")
        # The dark rim where the hoof starts, and the sole inside the cleft.
        slab(p.far, "Secondary", [(t, -0.98, 0.98, top(t, 1.62), -0.75) for t in (0.64, 0.725)])
        slab(p.far, "Hardware", [(0.7, -0.14, 0.14, top(0.7, 0.8), -0.8), (0.95, -0.14, 0.14, 0.0, -0.8)])
    for s in (-1, 1):
        f = face((s * 2.5, -1.6, -21.6), (0, -s, 0), Z, (s, 0, 0))
        p.main.slab("Secondary", f, [(-2.3, -1.2), (-0.6, -2.0), (1.9, -1.2), (1.3, 1.5), (-0.9, 1.7)], 0.7, 0.18)
        disc(p, (s * 3.15, -1.4, -21.7), Xv * s, 0.9, bolts=6)


def build():
    return make("WarlordLeg3", (thigh, shin, foot), PAINTS, "Accent")
