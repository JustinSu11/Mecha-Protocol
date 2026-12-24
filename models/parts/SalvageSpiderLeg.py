"""Rake Crawler: a crab's hooked leg bolted together from the plates of three machines, with rams inside the bend.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000
COLS = {"Primary": ("Primary",), "Secondary": ("Secondary",), "Accent": ("Accent",), "Hardware": ("Hardware", "Gold"), "Detail": ("Detail", "Ivory")}
MESHES = {
    f"{m}.{p}": [(p.lower(), cs), ("keep" + p.lower(), cs)] for p in ("Thigh", "Shin", "Foot") for m, cs in COLS.items()
}

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))


def P(x, z, y=0.0):
    return Vector((x, y, z))


HIP, KNEE, ANKLE, TIP = P(-12.8, 0), P(-1.0, 6.6), P(12.0, -13.2), P(13.9, -19.9)
WAY = (KNEE - HIP).normalized()
RISE = Vector((-WAY.z, 0, WAY.x))


def on(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone, how far to the side."""
    return HIP + WAY * t + RISE * h + YY * y


def plate(q, ch, pts, y0, y1, c=0.18):
    """A plate seen from the side: an (x, z) outline from y0 to y1, chamfered on the y1 face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if y1 > y0 else -1
    q.loft(ch, I4, [[(p.x, y0, p.y) for p in e], [(p.x, y1 - d * c, p.y) for p in e], [(p.x, y1, p.y) for p in t]])


def cyl(q, ch, a, b, r, sides=10, ends=0.12):
    spun(q, ch, a, b, [(0, r * 0.78), (ends, r), (1 - ends, r), (1, r * 0.78)], sides)


def hexb(q, at, n, r=0.36, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.1, at + n * r * 0.95, [(0, r), (1, r * 0.82)], 6)


def bolts(q, pts, y, r=0.36):
    for x, z in pts:
        hexb(q, (x, y, z), (0, 1 if y > 0 else -1, 0), r)


def bar(q, ch, a, b, w, d=None):
    """A strut with cut edges from a to b: w across (y), d in the side view."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    n = u.cross(YY).normalized()
    d = d or w
    c = min(w, d) * 0.28
    o = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
    q.loft(ch, I4, [[p + YY * y + n * h for y, h in o] for p in (a, b)])


def drum(q, at, half, r, cap, n=6):
    """A joint across the leg: a ribbed dark drum, a bare steel flange and a painted cap on both sides."""
    spun(q, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.8), (0.05, r), (0.27, r), (0.3, r * 0.8), (0.7, r * 0.8), (0.73, r), (0.95, r), (1, r * 0.8)], 18)
    for s in (-1, 1):
        cyl(q, "Ivory", at + YY * s * (half - 0.15), at + YY * s * (half + 0.3), r * 0.86, 16)
        cyl(q, cap, at + YY * s * (half + 0.2), at + YY * s * (half + 0.72), r * 0.46, 14)
        hexb(q, at + YY * s * (half + 0.7), (0, s, 0), r * 0.22)
        for i in range(n):
            t = TAU * i / n + 0.3
            hexb(q, at + Vector((math.cos(t) * r * 0.66, s * (half + 0.28), math.sin(t) * r * 0.66)), (0, s, 0), 0.34)


def ram(q, a, b, r, body):
    """A hydraulic ram: eyes, a painted barrel with a gland, a bright rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.58)
    spun(q, body, a, m, [(0, r * 0.75), (0.07, r), (0.86, r), (1, r * 0.8)], 14)
    cyl(q, "Hardware", m - u * 0.5, m + u * 0.35, r * 1.3, 14)
    cyl(q, "Hardware", a.lerp(b, 0.12), a.lerp(b, 0.2), r * 1.2, 14)
    spun(q, "Detail", m, b, [(0, r * 0.55), (1, r * 0.55)], 10)
    for e in (a, b):
        cyl(q, "Ivory", e - YY * r * 1.4, e + YY * r * 1.4, r * 0.95, 8)
        for s in (-1, 1):
            hexb(q, e + YY * s * r * 1.35, (0, s, 0), r * 0.55)


def bands(k, a, b, r, at=(0.39, 0.8)):
    """A dark ring round a ram barrel and a steel one round its rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    for t, ch, rr in ((at[0], "Hardware", r * 1.28), (at[1], "Ivory", r * 0.88)):
        p = a.lerp(b, t)
        cyl(k, ch, p - u * 0.4, p + u * 0.4, rr, 10)


def cable(q, k, pts, r=0.36, ch="Hardware"):
    path = pipe(q, ch, [Vector(p) for p in pts], r, 8, 3)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(q, "Ivory", e, e + d * r * 2.6, r * 1.55, 8)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(steps)
    n = max(1, math.ceil(total / 3.0) - 1)
    for i in range(n):
        left = total * (i + 1) / (n + 1)
        for a, b, d in zip(path, path[1:], steps):
            if left <= d:
                break
            left -= d
        at, u = a.lerp(b, left / d), (b - a).normalized()
        cyl(k, "Accent" if i % 2 == 0 else "Ivory", at - u * 0.36, at + u * 0.36, r * 1.65, 8)

def strap(q, ring_pts, across, w=0.55):
    """Ratchet strap webbing round a closed outline."""
    pts = [Vector(p) for p in ring_pts]
    pts += pts[:2]
    q.bent("Gold", pts, [w * 2] * len(pts), 0.28, Vector(across), 0.05)


def buckle(q, at, along_, out):
    at, a, o = Vector(at), Vector(along_).normalized(), Vector(out).normalized()
    s = a.cross(o).normalized()
    bar(q, "Ivory", at - a * 0.8 + o * 0.1, at + a * 0.8 + o * 0.1, 0.8, 0.3)
    cyl(q, "Hardware", at - s * 1.0 + o * 0.4, at + s * 1.0 + o * 0.4, 0.38, 8)
    bar(q, "Primary", at + o * 0.5, at + a * 1.3 + o * 0.45, 0.45, 0.18)


def digits(k, at, right, up, text, h, ch):
    """A stencil number from the donor machine, with the foot of one stroke scraped off."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()
    w, t = h * 0.6, h * 0.2
    x = -(len(text) * (w + t * 1.6) - t * 1.6) / 2
    n = 0
    for c in text:
        seg = dict(a=(0, h / 2 - t, w, h / 2), g=(0, -t / 2, w, t / 2), d=(0, -h / 2, w, -h / 2 + t), f=(0, 0, t, h / 2), b=(w - t, 0, w, h / 2), e=(0, -h / 2, t, 0), c=(w - t, -h / 2, w, 0))
        for key in SEG[c]:
            x0, y0, x1, y1 = seg[key]
            if c == "7" and key == "c":
                y0 = y0 * 0.75  # the scraped stroke
            top = 0.14 + (n % 4) * 0.012
            n += 1
            quad = [(x + x0, y0), (x + x1, y0), (x + x1, y1), (x + x0, y1)]
            k.loft(ch, I4, [[at + r * a + u * b + out * z for a, b in quad] for z in (-0.05, top)])
        x += w + t * 1.6


def along_line(line, t):
    """A point on a polyline, t from 0 to 1 over its points."""
    f = t * (len(line) - 1)
    i = min(int(f), len(line) - 2)
    return Vector(line[i]).lerp(Vector(line[i + 1]), f - i)


# The blade's side view: its outer and inner edge from the knee down, and its half width.
OUTER = [(-1.0, 12.7), (3.0, 11.6), (6.2, 8.4), (9.4, 3.2), (12.1, -3.6), (13.8, -10.2)]
INNER = [(-0.8, 9.0), (1.4, 7.4), (3.2, 4.5), (5.4, -0.2), (7.3, -5.8), (10.0, -11.6)]
WIDE = [3.2, 3.9, 4.4, 4.7, 4.9, 4.2]


def blade_at(t, k=1.0, y=0.0, off=0.0):
    """A point of the blade: t along it, k from the inner (0) to the outer edge (1), off further out in studs."""
    o, i = along_line(OUTER, t), along_line(INNER, t)
    a, b = P(o.x, o.y), P(i.x, i.y)
    return b.lerp(a, k) + (a - b).normalized() * off + YY * y


def wide(t):
    f = t * (len(WIDE) - 1)
    i = min(int(f), len(WIDE) - 2)
    return WIDE[i] + (WIDE[i + 1] - WIDE[i]) * (f - i)


def shell_(q, ch, t0, t1, thick, grow=0.0, side=1.0, n=4, lift=0.0, keel=0.3):
    """One overlapping segment of the blade's armor. It flares toward its lower end, over the next one."""
    rings = []
    for j in range(n + 1):
        s = j / n
        t = t0 + (t1 - t0) * s
        w = (wide(t) + grow * s) * side
        up = lift + 0.4 * s
        e = 0.8 if j == 0 else 1.0
        sec = [(-w, -thick), (-w, -0.55), (-w * 0.62, 0), (0, keel), (w * 0.62, 0), (w, -0.55), (w, -thick)]
        rings.append([blade_at(t, 1.0, y * e, up + h) for y, h in sec])
    q.loft(ch, I4, rings)


def out_of(t):
    """The way out of the blade's outer face."""
    return (blade_at(t, 1.0, 0, 1.0) - blade_at(t, 1.0)).normalized()


def on_shell(t0, t1, t, y, h=0.0, lift=0.0):
    """A point h over the armor segment from t0 to t1, as shell_ shapes it."""
    s = (t - t0) / (t1 - t0)
    flat = (wide(t) + 0.45 * s) * 0.62
    keel = 0.3 * (1 - abs(y) / flat) if abs(y) < flat else -0.55 * (abs(y) - flat) / (flat / 0.62 - flat)
    return blade_at(t, 1.0, y, lift + 0.4 * s + keel + h)


def patch(q, t0, t1, a, b, y0, y1, ch, h, lift=0.0):
    """A plate that follows the armor segment t0..t1, from a to b along the blade and y0 to y1 across."""
    ys = sorted({y0, y1, (y0 + y1) / 2} | ({0.0} if y0 < 0 < y1 else set()))
    out = []
    for t in (a, (a + b) / 2, b):
        top = [on_shell(t0, t1, t, y, h, lift) for y in ys]
        out.append([on_shell(t0, t1, t, y0, -0.25, lift), *top, on_shell(t0, t1, t, y1, -0.25, lift)])
    q.loft(ch, I4, out)


def flank_plate(q, ch, t0, t1, k0, k1, s, depth=0.55, stick=0.0):
    """A plate on one flank of the blade, between two depths."""
    pts = [blade_at(t0, k0), blade_at((t0 + t1) / 2, k0 - 0.04), blade_at(t1, k0), blade_at(t1, k1), blade_at((t0 + t1) / 2, k1), blade_at(t0, k1)]
    y = s * (wide((t0 + t1) / 2) - 0.35 + stick)
    plate(q, ch, [(p.x, p.z) for p in pts], y - s * depth, y, 0.2)
    for t in (t0 + 0.035, t1 - 0.035):
        for k in (k0 + 0.1, k1 - 0.1):
            p = blade_at(t, k)
            hexb(q, (p.x, y, p.z), (0, s, 0), 0.36)


def mount(q):
    # the round black bearing that joins the body, and a bare steel flange on it
    spun(q, "Hardware", P(-14.8, 0), P(-13.3, 0), [(0, 2.7), (0.15, 3.2), (0.75, 3.2), (1, 2.6)], 20)
    cyl(q, "Ivory", P(-13.5, 0), P(-12.9, 0), 2.9, 16)
    for i in range(8):
        t = TAU * i / 8 + 0.4
        hexb(q, Vector((-12.9, math.cos(t) * 2.35, math.sin(t) * 2.35)), (1, 0, 0), 0.36)
    drum(q, HIP, 3.5, 2.05, "Primary")
    spun(q, "Ivory", P(-14.7, 0), P(-15.02, 0), [(0, 2.25), (1, 2.1)], 16)
    spun(q, "Hardware", P(-14.92, 0), P(-15.16, 0), [(0, 1.45), (1, 1.35)], 16)
    bar(q, "Primary", P(-15.16, -1.15), P(-15.16, 1.15), 0.45, 0.14)
    for i in range(6):
        t = TAU * i / 6
        hexb(q, Vector((-15.0, math.cos(t) * 1.8, math.sin(t) * 1.8)), (-1, 0, 0), 0.34)


def thigh(q, k):
    mount(q)
    # the core and its ribs
    bar(q, "Hardware", on(0.4, 0.2), on(12.6, 0.2), 1.8, 1.2)
    for t in (3.0, 4.6, 6.2, 7.8, 9.4):
        bar(q, "Hardware", on(t - 0.35, 0.2), on(t + 0.35, 0.2), 2.5, 1.7)
    # crab segments on top: an orange door skin, then a white hood that overlaps it
    for ch, t0, t1, h0, h1, w0, w1 in (("Primary", 1.5, 6.6, 1.9, 2.75, 2.8, 3.8), ("Secondary", 5.9, 10.5, 2.45, 2.55, 3.4, 3.7)):
        rings = []
        for t, h, w in ((t0, h0, w0), ((t0 + t1) / 2, (h0 + h1) / 2 + 0.55, (w0 + w1) / 2 + 0.15), (t1, h1 + 0.25, w1)):
            sec = [(-w, -1.0), (-w, -0.45), (-w * 0.6, 0), (0, 0.25), (w * 0.6, 0), (w, -0.45), (w, -1.0)]
            rings.append([on(t, h + dh, y) for y, dh in sec])
        q.loft(ch, I4, rings)
        for s in (-1, 1):
            for t, h, w in ((t0 + 0.8, h0 + 0.15, w0), (t1 - 0.7, h1 + 0.2, w1)):
                hexb(q, on(t, h, s * w * 0.68), RISE, 0.38)
        # ribs pressed into the hood
        for y in (-1.0, 1.0):
            start = t0 + (2.7 if ch == "Primary" else 1.0)  # the orange ribs begin below the strap
            bar(q, ch, on(start, (h0 + h1) / 2 + 0.45, y), on(t1 - 1.0, (h0 + h1) / 2 + 0.75, y), 0.3, 0.25)
    # flanks: a green guard near the hip, a white-steel adapter over the joint of the two, an orange cheek at the knee
    for s in (-1, 1):
        for ch, pts, y in (
            ("Accent", [(1.7, -0.7), (5.6, -0.9), (6.2, 0.4), (5.6, 2.0), (2.2, 1.5)], 3.35),
            ("Primary" if s < 0 else "Secondary", [(7.0, -0.9), (10.4, -0.5), (10.6, 1.8), (6.8, 1.9)], 3.45),
        ):
            xz = [(on(t, h).x, on(t, h).z) for t, h in pts]
            plate(q, ch, xz, s * (y - 0.9), s * y, 0.2)
            for t, h in pts:
                c = (sum(a for a, _ in pts) / len(pts), sum(b for _, b in pts) / len(pts))
                p = on(c[0] + (t - c[0]) * 0.7, c[1] + (h - c[1]) * 0.62)
                hexb(q, (p.x, s * y, p.z), (0, s, 0), 0.36)
        # vent slots on the guard, a steel adapter strip between the two plates
        for t in (3.1, 4.2):
            bar(q, "Hardware", on(t - 0.25, -0.15, s * 3.35), on(t + 0.25, 1.1, s * 3.35), 0.22, 0.25)
        bar(q, "Ivory", on(5.7, 0.4, s * 3.25), on(7.5, 0.55, s * 3.25), 0.45, 0.6)
        for t in (6.2, 7.0):
            hexb(q, on(t, 0.5, s * 3.7), (0, s, 0), 0.36)
    # a pump box and its pipes near the knee, a strap round the orange segment
    bar(q, "Secondary", on(8.0, 3.1), on(10.0, 3.25), 1.5, 0.75)
    for t in (8.45, 9.0, 9.55):
        bar(q, "Hardware", on(t - 0.14, 3.75), on(t + 0.14, 3.75), 1.6, 0.35)
    h, w = 2.7, 3.33  # the orange segment at this place
    loop = [(-w + 0.7, h - 1.12), (-w - 0.1, h - 1.05), (-w - 0.1, h - 0.42), (-0.6 * w, h + 0.1), (0, h + 0.36), (0.6 * w, h + 0.1), (w + 0.1, h - 0.42), (w + 0.1, h - 1.05), (w - 0.7, h - 1.12)]
    pts = [on(3.6, b, a) for a, b in loop]
    k.bent("Gold", pts, [0.55] * len(pts), 0.22, WAY, 0.04)
    buckle(q, on(3.6, 3.0, -0.4), YY, RISE)
    # under the bone: twin rams and hoses
    for s in (-1, 1):
        ram(q, on(1.6, -2.0, s * 1.25), on(11.2, -2.3, s * 1.25), 0.68, "Accent")
        bands(k, on(1.6, -2.0, s * 1.25), on(11.2, -2.3, s * 1.25), 0.68)
        cable(q, k, [on(1.2, -1.0, s * 2.8), on(4.5, -2.6, s * 3.0), on(8.5, -2.0, s * 2.9), on(11.0, -0.8, s * 2.5)], 0.32)
    for t in (1.7, 11.0):
        bar(q, "Ivory", on(t, -0.6), on(t, -2.3), 2.1, 0.55)


def shin(q, k):
    drum(q, KNEE, 4.1, 2.45, "Accent")
    # the hooked cap over the knee: a green fender and a white tip
    for ch, pts, w, t in (
        ("Accent", [(-5.0, 7.7), (-3.7, 11.6), (-0.3, 13.1), (2.6, 12.4)], (1.4, 3.2, 3.6, 3.3), 1.5),
        ("Secondary", [(-4.9, 8.6), (-3.4, 12.2), (-0.6, 13.4), (1.0, 13.3)], (0.8, 1.7, 1.9, 1.7), 0.6),
    ):
        rings = []
        for i, ((x, z), ww) in enumerate(zip(pts, w)):
            a, b = Vector(pts[max(i - 1, 0)]), Vector(pts[min(i + 1, len(pts) - 1)])
            d = (b - a).normalized()
            n = P(-d.y, d.x)
            sec = [(-ww, -t), (-ww, -0.4), (-ww * 0.6, 0.1), (ww * 0.6, 0.1), (ww, -0.4), (ww, -t)]
            rings.append([P(x, z, y) + n * h for y, h in sec])
        q.loft(ch, I4, rings)
    for s in (-1, 1):
        plate(q, "Hardware", [(-2.4, 8.0), (-2.9, 9.4), (-0.8, 10.7), (1.0, 10.4), (0.5, 8.2)], s * 1.2, s * 2.0)
        bolts(q, [(-2.0, 9.4), (-0.7, 10.0), (0.5, 9.8)], s * 2.0)
        bolts(q, [(-2.9, 11.1), (-0.6, 12.2), (1.4, 11.9)], s * 3.25)
    # the spine: a dark box frame just inside the armor, with ribs and a bare bone
    for s in (-1, 1):
        for i in range(5):
            bar(q, "Hardware", blade_at(i * 0.2, 0.42, s * 2.0), blade_at((i + 1) * 0.2, 0.42, s * 2.0), 0.7, 0.75)
    for t in (0.1, 0.27, 0.45, 0.63, 0.8, 0.95):
        cyl(q, "Ivory", blade_at(t, 0.4, -3.0), blade_at(t, 0.4, 3.0), 0.55, 8)
    for t in (0.19, 0.36, 0.54, 0.72, 0.88):
        a, b = blade_at(t - 0.04, 0.55), blade_at(t + 0.04, 0.55)
        bar(q, "Hardware", a, b, 2.7, 0.9)
        for s in (-1, 1):
            hexb(q, blade_at(t, 0.55, s * 2.7), (0, s, 0), 0.4)
    bar(q, "Hardware", KNEE, P(11.9, -12.9), 1.25, 0.95)
    for t in (0.22, 0.45, 0.66, 0.84):
        a, b = KNEE.lerp(P(11.9, -12.9), t - 0.025), KNEE.lerp(P(11.9, -12.9), t + 0.025)
        bar(q, "Accent" if t in (0.45, 0.84) else "Ivory", a, b, 1.6, 1.25)
        for s in (-1, 1):
            hexb(q, (a + b) / 2 + YY * s * 1.55, (0, s, 0), 0.38)
    # three segments, each from another machine, each over the next
    shell_(q, "Secondary", 0.05, 0.34, 1.2, 0.35)
    shell_(q, "Primary", 0.31, 0.70, 1.3, 0.55, n=5)
    shell_(q, "Accent", 0.67, 1.0, 1.3, 0.15, lift=-0.1)
    # bare steel adapter plates over the joins, and pressed ribs
    for t in (0.33, 0.69):
        for s in (-1, 1):
            a, b = blade_at(t - 0.05, 1.0, s * 2.2, 0.3), blade_at(t + 0.055, 1.0, s * 2.2, 0.5)
            bar(q, "Ivory", a, b, 0.85, 0.3)
            for c in (a.lerp(b, 0.2), a.lerp(b, 0.8)):
                d = blade_at(t, 1.0, s * 2.2, 1.0) - blade_at(t, 1.0, s * 2.2)
                hexb(q, c + d.normalized() * 0.28, d, 0.4)
    for t0, t1, ch in ((0.09, 0.27, "Secondary"), (0.74, 0.95, "Accent")):
        for y in (-1.3, 1.3):
            for a, b in ((t0, (t0 + t1) / 2), ((t0 + t1) / 2, t1)):
                lift = -0.1 if ch == "Accent" else 0.0
                bar(q, ch, blade_at(a, 1.0, y, 0.35 + lift + (a - t0) * 1.0), blade_at(b, 1.0, y, 0.35 + lift + (b - t0) * 1.0), 0.34, 0.3)
    # the middle one carries a vent hatch
    bar(q, "Ivory", blade_at(0.43, 1.0, 0, 0.75), blade_at(0.59, 1.0, 0, 0.9), 2.1, 0.3)
    for t in (0.46, 0.50, 0.54):
        bar(q, "Hardware", blade_at(t - 0.011, 1.0, 0, 1.1), blade_at(t + 0.011, 1.0, 0, 1.13), 1.65, 0.2)
    for s in (-1, 1):
        for t in (0.442, 0.578):
            d = blade_at(t, 1.0, 0, 1.0) - blade_at(t, 1.0)
            hexb(q, blade_at(t, 1.0, s * 1.8, 1.05), d, 0.36)
        for t in (0.1, 0.27, 0.37, 0.64, 0.75, 0.93):
            d = blade_at(t, 1.0, 0, 1.0) - blade_at(t, 1.0)
            hexb(q, blade_at(t, 1.0, s * wide(t) * 0.55, 0.4), d, 0.4)
    # an old steel patch from another machine right of the vent, a latched seam below it, a teal filler lid on the left
    patch(k, 0.31, 0.70, 0.505, 0.625, 1.45, 3.55, "Hardware", 0.14)
    patch(k, 0.31, 0.70, 0.517, 0.613, 1.7, 3.3, "Ivory", 0.34)
    for t in (0.535, 0.595):
        for y in (2.05, 2.95):
            hexb(q, on_shell(0.31, 0.70, t, y, 0.42), out_of(t), 0.34)
    patch(k, 0.31, 0.70, 0.632, 0.656, -3.3, 3.3, "Hardware", 0.2)
    for y in (-1.6, 2.2):
        bar(k, "Ivory", on_shell(0.31, 0.70, 0.616, y, 0.34), on_shell(0.31, 0.70, 0.676, y, 0.34), 0.4, 0.2)
    patch(k, 0.31, 0.70, 0.525, 0.6, -3.2, -1.55, "Accent", 0.3)
    at, n = on_shell(0.31, 0.70, 0.562, -2.35, 0.2), out_of(0.562)
    cyl(k, "Hardware", at, at + n * 0.45, 0.6, 10)
    cyl(k, "Ivory", at + n * 0.35, at + n * 0.65, 0.36, 8)
    # the low end of the teal shell: a second patch and a drain plug
    patch(k, 0.67, 1.0, 0.855, 0.965, 1.65, 3.6, "Hardware", 0.14, -0.1)
    patch(k, 0.67, 1.0, 0.868, 0.952, 1.88, 3.37, "Ivory", 0.34, -0.1)
    for t in (0.885, 0.935):
        for y in (2.25, 3.0):
            hexb(q, on_shell(0.67, 1.0, t, y, 0.42, -0.1), out_of(t), 0.32)
    at, n = on_shell(0.67, 1.0, 0.755, 2.6, -0.05, -0.1), out_of(0.755)
    cyl(k, "Hardware", at, at + n * 0.5, 0.75, 10)
    cyl(k, "Primary", at + n * 0.4, at + n * 0.75, 0.45, 8)
    # flank plates: they stop short of the inner edge, so the works show
    for s in (-1, 1):
        flank_plate(q, "Secondary", 0.07, 0.28, 0.4, 0.84, s)
        flank_plate(q, "Primary", 0.34, 0.66, 0.16, 0.9, s, 0.65, 0.3)
        flank_plate(q, "Accent", 0.71, 0.96, 0.08, 0.84, s)
        # a bare steel adapter and two old slots on the big green plate
        yo = s * (wide(0.835) - 0.3)
        a, b = blade_at(0.77, 0.45, yo), blade_at(0.9, 0.45, yo)
        bar(q, "Ivory", a, b, 0.3, 0.9)
        for c in (a.lerp(b, 0.16), a.lerp(b, 0.84)):
            hexb(q, c + YY * s * 0.25, (0, s, 0), 0.4)
        for k0 in (0.18, 0.68):
            bar(q, "Hardware", blade_at(0.78, k0, yo), blade_at(0.88, k0, yo), 0.28, 0.22)
        # cooling slats between the upper plates
        for t in (0.295, 0.33):
            bar(q, "Ivory", blade_at(t, 0.35, s * (wide(t) - 0.6)), blade_at(t, 0.8, s * (wide(t) - 0.6)), 0.35, 0.3)
        mid = blade_at(0.5, 0.53, s * (wide(0.5) - 0.02))
        right = (blade_at(0.4, 0.55) - blade_at(0.6, 0.55)).normalized()
        if (YY * s).cross(right).z < 0:
            right = -right
        digits(k, mid, right, (YY * s).cross(right), "47", 2.7, "Secondary")
    # ratchet straps round the blade
    for t in (0.15, 0.82):
        w = wide(t) + 0.15
        strap(q, [blade_at(t, 1.0, -w * 0.62, 0.65), blade_at(t, 1.0, 0, 0.95), blade_at(t, 1.0, w * 0.62, 0.65), blade_at(t, 0.8, w), blade_at(t, 0.15, w * 0.7), blade_at(t, 0.15, -w * 0.7), blade_at(t, 0.8, -w)], blade_at(t + 0.05, 0.5) - blade_at(t - 0.05, 0.5), 0.45)
        d = blade_at(t, 1.0, 0, 1.0) - blade_at(t, 1.0)
        buckle(q, blade_at(t, 1.0, 1.2, 0.4), YY, d)
    # rams and cables across the inside of the bend
    for s in (-1, 1):
        ram(q, P(0.1, 3.9, s * 1.6), P(7.2, -8.6, s * 1.6), 0.7, "Primary")
        bands(k, P(0.1, 3.9, s * 1.6), P(7.2, -8.6, s * 1.6), 0.7)
        cable(q, k, [P(-0.6, 4.6, s * 3.0), P(2.2, -0.6, s * 3.4), P(6.8, -6.6, s * 3.2), P(10.2, -11.4, s * 2.6)], 0.34)
    for x, z, bx, bz in ((0.1, 3.9, 1.6, 6.0), (7.2, -8.6, 8.8, -7.4)):
        bar(q, "Ivory", P(x - 0.2, z - 0.1), P(bx, bz), 1.1, 0.75)


def foot(q, k):
    drum(q, ANKLE, 3.0, 2.15, "Primary")
    # one sharp point, broad at the top
    rings = []
    for x, z, w, d in ((12.0, -13.6, 2.2, 1.7), (13.1, -16.0, 2.4, 1.5), (13.8, -18.0, 1.4, 0.95), (13.95, -20.0, 0.12, 0.1)):
        sec = [(-w, -d * 0.4), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.4), (w, d * 0.4), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.4)]
        rings.append([P(x + a, z, y) for y, a in sec])
    q.loft("Hardware", I4, rings)
    # the orange armor on the outer face, over a steel adapter
    for ch, pts, t in (("Primary", [(13.3, -11.9, 2.3), (14.6, -14.6, 2.8), (14.75, -16.8, 2.1), (14.4, -18.0, 1.2)], 0.9), ("Secondary", [(14.15, -13.3, 1.2), (14.95, -15.0, 1.5), (14.98, -16.4, 1.1)], 0.5)):
        rings = []
        for x, z, w in pts:
            rings.append([P(x + a, z, y) for y, a in ((-w, -t), (-w, -0.3), (-w * 0.6, 0), (w * 0.6, 0), (w, -0.3), (w, -t))])
        q.loft(ch, I4, rings)
    for y in (-0.75, 0.75):
        hexb(q, (14.9, y, -15.6), (1, 0, 0.2), 0.36)
    for s in (-1, 1):
        plate(q, "Accent", [(11.2, -14.0), (13.4, -13.8), (14.0, -16.2), (13.2, -17.6), (11.8, -15.8)], s * 2.0, s * 2.8, 0.2)
        bolts(q, [(12.0, -14.6), (13.1, -14.5), (13.2, -16.5)], s * 2.8)
        cyl(q, "Ivory", P(12.2, -16.2, s * 1.4), P(13.3, -17.8, s * 0.8), 0.45, 8)
    cyl(q, "Ivory", P(12.6, -15.9, -3.0), P(12.6, -15.9, 3.0), 0.5, 8)
    ram(q, P(10.6, -12.6), P(11.9, -16.8), 0.55, "Accent")


def build():
    b = Remake("SalvageSpiderLeg", (30, 12, 40), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    q, k = b.nodes[3][1], None
    chips(q, 20, 5, "Primary", 0.8)
    chips(q, 14, 6, "Accent", 0.8)
    return b
