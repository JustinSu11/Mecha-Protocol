"""JunkCloak: two shells of torn scrap sheets, lashed and welded to bent rails, half closed round a dark lens.

The first half of this file is what the cloaking parts share inside (JunkCloak, SalvageCloak and StreetCloak use it): curved
pieces that lie on a slat, the lens, the yoke, and the rails and struts that carry the shells. The outline is kit/cloak.py."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import *  # noqa: F403
from kit.cloak import *  # noqa: F403  (last: its `shell` is the cloak's, not kit.shell's)

GRADE = "Junk"
PAINTS = dict(JUNK, Copper="#8a5a30", Gold="#8c6d2a", Ivory="#9b9286", Void="#1d3148")
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one. `build` puts the whole part in a node that the thinning
# leaves alone and builds it with about that few.
PLAIN = 14000
# How thick a slat is. It grows inwards from the outline, so that nothing gets wider than the shells.
THICK = 0.42


def lean(b):
    """Grades 1 to 6 have one model in the game, the thinned one. So it gets built with few triangles from the start: no soft bevels,
    and bolts of twenty triangles each. Returns the node whose shapes the thinning leaves alone, so that bolts and lens stay whole."""
    b.main.bevel = 0
    keep = b.node("keepsmall", soft=0)
    for part in (b.main, keep):

        def bolt(place, x, y, z, r=0.34, channel="Detail", part=part):
            m = place @ Matrix.Translation((x, y, z))
            rings = [[(math.cos(TAU * i / 6) * r * k, math.sin(TAU * i / 6) * r * k, h * r) for i in range(6)] for k, h in ((1.3, 0), (0.85, 0.95))]
            part.loft(channel, m, rings)

        part.bolt = bolt
    return keep


# ---- places on a slat: u runs along the shell, v from the foot to the upper end, lift goes outwards


def point(k, u, v, lift=0.0):
    return slat(k, lift)(u, v)


def normal(k, u, v):
    P = slat(k)
    n = (P(u + 1e-3, v) - P(u - 1e-3, v)).cross(P(u, v + 1e-3) - P(u, v - 1e-3))
    return n.normalized()


def on(k, u, v, lift=0.0):
    """A flat frame lying on slat k: x along the shell, y up, z out."""
    n = normal(k, u, v)
    up = point(k, u, v + 0.02) - point(k, u, v - 0.02)
    up = (up - n * up.dot(n)).normalized()
    return frame(point(k, u, v, lift), up.cross(n), up)


def strip(q, ch, k, u0, u1, v0, v1, lo, hi, nu=4, nv=8, c=0.05):
    """A curved piece that follows slat k, from `lo` to `hi` outside of it, with cut edges."""
    if nv > 1:  # fewer steps than the preview: a slat bends so little that nobody sees it
        nu, nv = max(2, round(nu * 0.5)), max(2, round(nv * 0.5))
    else:
        nu = 2
    rings = []
    for j in range(nv + 1):
        v = v0 + (v1 - v0) * j / nv
        us = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]
        du = c / max(1.0, (point(k, 1, v) - point(k, 0, v)).length)
        back = [point(k, u, v, lo) for u in us]
        front = [point(k, u, v, hi - c) for u in us]
        front[0], front[-1] = point(k, u0, v, hi - c), point(k, u1, v, hi - c)
        top = [point(k, min(max(u, u0 + du), u1 - du), v, hi) for u in us]
        ring_ = back + front[::-1][:1] + top[::-1] + front[:1]
        rings.append([tuple(p) for p in ring_])
    q.loft(ch, FLAT, rings)


def line(k, pts, lift):
    """Points on slat k from (u, v) pairs."""
    return [point(k, u, v, lift) for u, v in pts]


def bolt_on(q, k, u, v, r=0.26, ch="Detail", lift=0.0):
    q.bolt(on(k, u, v, lift - 0.04), 0, 0, 0, r, ch)


def round_shell(side, z, lift, a0=-60, a1=62, n=16):
    """Points around one shell at one height."""
    return [shell(side, a0 + (a1 - a0) * i / n, z, lift) for i in range(n + 1)]


# ---- the works inside: the lens, its yoke, and the rails that carry the shells


def disk_y(p, ch, s, y0, y1, r0, r1, sides=20):
    """A ring around the lens axis, from y0 to y1 on the side s: its outer wall, its face and its inner wall."""
    c = min(0.12, abs(y1 - y0) * 0.25, (r1 - r0) * 0.25)
    prof = [(0, r1), (1, r1 - c), (1, r0), (0, r0), (0, r1)]  # closed, or caps would fill the hole
    spun(p, ch, LENS + yv(s * y0), LENS + yv(s * y1), prof, sides)


def lens(p, barrel="Hardware", bezel="Primary", iris="Ivory", glint="Detail", bolts="Detail"):
    """A barrel with glass at both ends: rings of glass that step inwards to an iris of eight blades and a black floor."""
    spun(p, barrel, LENS + yv(-1.15), LENS + yv(1.15), [(0, 3.1), (0, 3.85), (0.08, 4.0), (0.92, 4.0), (1, 3.85), (1, 3.1), (0, 3.1)], 24)
    spun(p, "Void", LENS + yv(-0.12), LENS + yv(0.12), [(0, 3.2), (1, 3.2)], 24)
    for s in (1, -1):
        disk_y(p, bezel, s, 1.05, 1.5, 3.12, RING)
        for y, r0, r1 in ((1.02, 2.55, 3.16), (0.74, 1.95, 2.6), (0.46, 1.38, 2.0)):
            disk_y(p, "Void", s, y - 0.3, y, r0, r1)
            disk_y(p, glint, s, y - 0.02, y + 0.08, r0, r0 + 0.1)
        for i in range(8):  # iris blades, each one over the next
            a = TAU * i / 8 + 0.3
            f = face(LENS + yv(s * (0.16 + 0.012 * i)), across(a)[0], across(a)[1], (0, s, 0))
            p.slab(iris if i % 2 else barrel, f, [(0.55, -0.35), (1.45, -0.62), (1.5, 0.3), (0.7, 0.3)], 0.08, 0.02)
        dome = [(0, 0.95), (0.35, 0.86), (0.7, 0.62), (0.92, 0.34), (1, 0.05)]  # the last glass, a low dome behind the iris
        spun(p, "Void", LENS + yv(s * 0.12), LENS + yv(s * 0.62), dome, 16)
        # two bright curves on the glass, where the sky shows in it
        for y, r, a0, a1, w in ((1.08, 2.84, 105, 158, 0.12), (0.8, 2.3, 115, 142, 0.08), (0.49, 0.52, 100, 170, 0.09)):
            pts = [LENS + across(math.radians(a0 + (a1 - a0) * i / 8))[0] * r + yv(s * y) for i in range(9)]
            pipe(p, glint, pts, lambda t, w=w: w * (0.35 + 0.65 * math.sin(math.pi * min(0.99, max(0.01, t)))), 4, 1)
        for i in range(10):
            a = TAU * i / 10 + TAU / 20
            d = across(a)[0]
            p.bolt(face(LENS + d * 3.62 + yv(s * 1.48), across(a)[1], d, (0, s, 0)), 0, 0, 0, 0.2, bolts)


def yoke(p, ch="Hardware", cap="Accent", pin="Detail"):
    """A U of flat steel under the lens, with a clamp knob at each pivot."""
    pts = [
        V((-4.42, 0, 1.0)),
        V((-4.42, 0, -1.6)),
        V((-3.3, 0, -3.35)),
        V((0, 0, -3.55)),
        V((3.3, 0, -3.35)),
        V((4.42, 0, -1.6)),
        V((4.42, 0, 1.0)),
    ]
    p.bent(ch, pts, [1.5] * len(pts), 0.5, Y, 0.12)
    for s in (1, -1):
        c = LENS + V((s * 4.2, 0, 0))
        out = V((s, 0, 0))
        spun(p, ch, c - out * 0.5, c + out * 0.55, [(0, 0.8), (0.2, 1.05), (0.85, 1.05), (1, 0.85)], 18)
        spun(p, cap, c + out * 0.5, c + out * 0.82, [(0, 0.72), (0.7, 0.72), (1, 0.55)], 14)
        spun(p, pin, c + out * 0.78, c + out * 1.05, [(0, 0.34), (0.8, 0.34), (1, 0.24)], 6)


def rails(p, rail="Hardware", block="Detail", wheel="Hardware", rib="Hardware"):
    """Two curved rails inside each shell, roller blocks at every slat, a middle post, and stays from the drum to the rails."""
    for side in (1, -1):
        for z in RAILS:
            p.bent(rail, round_shell(side, z, -0.78, -58, 60), [0.55] * 17, 0.3, Z, 0.08)
            for k, s in enumerate(SLATS):
                if s[0] != side:
                    continue
                for u in (0.34, 0.7):
                    deg = s[1] + (s[2] - s[1]) * (u if side > 0 else 1 - u)
                    a, b = shell(side, deg, z, -0.82), point(k, u, (z - s[4]) / (s[5] - s[4]), -0.3)
                    out = (b - a).normalized()
                    spun(p, block, a, b, [(0, 0.3), (1, 0.2)], 5)
                    t = out.cross(V((0, 0, 1))).normalized()
                    spun(p, wheel, a - t * 0.3 + out * 0.1, a + t * 0.3 + out * 0.1, [(0, 0.42), (1, 0.42)], 6)
        # ribs that run up the inside
        for deg in (-30, 2, 32):
            pts = [shell(side, deg, z, -0.55) for z in (-4.2, -2.4, -0.4, 1.6, 3.6, 4.8)]
            p.bent(rib, pts, [0.42] * len(pts), 0.34, V((-math.sin(math.radians(deg)) * side, math.cos(math.radians(deg)), 0)), 0.08)
        for deg in (-34, 0, 34):  # stays from the drum to the lower rail
            a, b = V((side * math.cos(math.radians(deg)) * 2.7, math.sin(math.radians(deg)) * 2.7, -4.4)), shell(side, deg, RAILS[0], -0.72)
            pipe(p, rail, [a, a.lerp(b, 0.55) + V((0, 0, -0.25)), b], 0.26, 6, 2)
            spun(p, block, b - V((0, 0, 0.4)), b + V((0, 0, 0.35)), [(0, 0.38), (1, 0.38)], 6)


def strap_round(side, z, gap=0.13, a0=-58, a1=62):
    """Points for a strap that lies on the slats of one shell, over the one that sticks out most at each angle."""
    pts = []
    for i in range(31):
        deg = a0 + (a1 - a0) * i / 30
        out = [
            s[3] + 0.5 * (t if side > 0 else 1 - t)
            for s in SLATS
            if s[0] == side
            for t in [(deg - s[1]) / (s[2] - s[1]) if side > 0 else 1 - (deg - s[1]) / (s[2] - s[1])]
            if 0 <= t <= 1
        ]
        pts.append(shell(side, deg, z, max(out, default=0) + gap))
    return pts


def shut_points(side):
    """Where the piston of a shell sits: at the pivot of the yoke and under the upper rail."""
    return V((side * 4.95, 0, 1.0)), shell(side, 0, RAILS[1], -0.8)


def tuck(b, at=6.85, keep=0.3):
    """Presses what stands proud of the widest slat flat against it, so that the shells keep their width in the block."""
    for _, part, _, _ in b.nodes:
        for bm in part.mesh.values():
            for v in bm.verts:
                if abs(v.co.x) > at:
                    v.co.x = math.copysign(at + (abs(v.co.x) - at) * keep, v.co.x)


# ---- the same pieces with far fewer triangles, for JunkCloak and SalvageCloak. The whole part is built with about as many triangles as
# the game gets (PLAIN) and put in a node that the thinning leaves alone, so that nothing on it breaks.


def six_bolt(part, place, x, y, z, r=0.34, channel="Detail"):
    """A clean six-sided bolt head without a bottom, which nobody sees: sixteen triangles."""
    m, bm = place @ Matrix.Translation((x, y, z)), part.mesh[channel]

    def ring(k, h):
        return [bm.verts.new(m @ Vector((math.cos(TAU * i / 6) * r * k, math.sin(TAU * i / 6) * r * k, h * r))) for i in range(6)]

    low, high = ring(1.25, 0), ring(1.0, 0.8)
    for i in range(6):
        bm.faces.new((low[i], low[(i + 1) % 6], high[(i + 1) % 6], high[i]))
    bm.faces.new(high)


def slim(part, sides_most=14):
    """Makes the shared pieces (lens, yoke, rails, the kit's plates and buckles) cheaper in this node: rings without the back that
    nobody sees, the thinnest ones only as their face, bent plates with a plain cross section and only the steps that show, and
    `six_bolt` for every bolt."""
    turned = part.turned

    def less(channel, a, b, profile, sides=24):
        a, b = Vector(a), Vector(b)
        if len(profile) > 4 and profile[0] == profile[-1]:
            d = (b - a).normalized()
            rings = [(t * (b - a).length, r) for t, r in profile[:-1]]
            if (b - a).length < 0.15:
                rings = rings[1:3]  # the face
            u = d.orthogonal().normalized()
            w = d.cross(u)
            bm = part.mesh[channel]
            n = min(sides, 18)
            made = [
                [bm.verts.new(a + d * h + (u * math.cos(TAU * i / n) + w * math.sin(TAU * i / n)) * r) for i in range(n)] for h, r in rings
            ]
            for low, high in zip(made, made[1:]):
                for i in range(n):
                    bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]))
        else:
            turned(channel, a, b, profile, min(sides, sides_most))

    def bent(channel, points, widths, thick, wide, chamfer=0.07):
        points = [Vector(p) for p in points]
        keep = [0]  # only the points where the path bends by enough to see, so that a step between two slats stays sharp
        for i in range(2, len(points)):
            start, way = points[keep[-1]], points[i] - points[keep[-1]]
            if any((q - start).cross(way).length / way.length > 0.05 for q in points[keep[-1] + 1 : i]):
                keep.append(i - 1)
        keep.append(len(points) - 1)
        rings = []
        for i in keep:
            t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            w = Vector(wide[i] if isinstance(wide, list) else wide)
            w = (w - t * w.dot(t)).normalized()
            n = t.cross(w)
            half, high = widths[i] / 2, thick / 2
            rings.append([tuple(points[i] + w * x + n * z) for x, z in ((-half, -high), (half, -high), (half, high), (-half, high))])
        part.loft(channel, Matrix.Identity(4), rings)

    part.turned, part.bent = less, bent
    part.bolt = lambda place, x, y, z, r=0.34, channel="Detail": six_bolt(part, place, x, y, z, r, channel)


def slim_strip(q, ch, k, u0, u1, v0, v1, lo, hi, nu=4, nv=8, c=0.05):
    """`strip` with far fewer steps, a flat inner face, and cut edges only where they are wide enough to see."""
    nu = 4 if u1 - u0 > 0.9 else 2 if u1 - u0 > 0.25 else 1  # a whole plate keeps its curve, or the next one cuts into it
    nv = 1 if nv <= 2 else max(2, round(nv * 0.33))
    rings = []
    for j in range(nv + 1):
        v = v0 + (v1 - v0) * j / nv
        us = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]
        if c < 0.1:
            top = [point(k, u, v, hi) for u in us]
            edges = ([], [])
        else:
            du = c / max(1.0, (point(k, 1, v) - point(k, 0, v)).length)
            top = [point(k, min(max(u, u0 + du), u1 - du), v, hi) for u in us]
            edges = ([point(k, u0, v, hi - c)], [point(k, u1, v, hi - c)])
        rings.append([tuple(p) for p in [point(k, u0, v, lo), *edges[0], *top, *edges[1], point(k, u1, v, lo)]])
    q.loft(ch, FLAT, rings)


def slim_rails(p, rail="Hardware", block="Detail", wheel="Hardware", rib="Hardware"):
    """`rails` with fewer sides and steps: they lie behind the shells."""
    for side in (1, -1):
        for z in RAILS:
            p.bent(rail, round_shell(side, z, -0.78, -58, 60, 9), [0.55] * 10, 0.3, Z, 0.08)
            for k, s in enumerate(SLATS):
                if s[0] != side:
                    continue
                deg = s[1] + (s[2] - s[1]) * 0.5
                a, b = shell(side, deg, z, -0.82), point(k, 0.5, (z - s[4]) / (s[5] - s[4]), -0.3)
                out = (b - a).normalized()
                spun(p, block, a, b, [(0, 0.3), (1, 0.2)], 4)
                t = out.cross(Vector((0, 0, 1))).normalized()
                spun(p, wheel, a - t * 0.3 + out * 0.1, a + t * 0.3 + out * 0.1, [(0, 0.42), (1, 0.42)], 5)
        for deg in (-30, 2, 32):
            pts = [shell(side, deg, z, -0.55) for z in (-4.2, -1.4, 1.6, 4.8)]
            p.bent(rib, pts, [0.42] * len(pts), 0.34, Vector((-math.sin(math.radians(deg)) * side, math.cos(math.radians(deg)), 0)), 0.08)
        for deg in (-34, 0, 34):
            a, b = Vector((side * math.cos(math.radians(deg)) * 2.7, math.sin(math.radians(deg)) * 2.7, -4.4)), shell(side, deg, RAILS[0], -0.72)
            pipe(p, rail, [a, a.lerp(b, 0.55) + Vector((0, 0, -0.25)), b], 0.26, 4, 1)
            spun(p, block, b - Vector((0, 0, 0.4)), b + Vector((0, 0, 0.35)), [(0, 0.38), (1, 0.38)], 5)


def slim_piston(p, a, c, body, rod, ch="Detail"):
    """A cylinder and its rod with a gland between them and an eye at each end."""
    d = (c - a).normalized()
    mid = a.lerp(c, 0.55)
    spun(p, "Hardware", a, mid, [(0, body * 0.8), (0.08, body), (1, body)], 10)
    spun(p, ch, mid - d * 0.1, mid + d * 0.25, [(0, body * 1.18), (1, body * 1.18)], 10)
    spun(p, ch, mid, c, [(0, rod * 0.55), (1, rod * 0.55)], 8)
    u = d.orthogonal().normalized()
    for e in (a, c):
        spun(p, "Hardware", e - u * body * 0.7, e + u * body * 0.7, [(0, body * 0.75), (1, body * 0.75)], 8)


def slim_hose(q, pts, r, c1="Red", ch="Detail"):
    """A hose with one collar on each end."""
    P = pipe(q, ch, pts, r, 5, 2)
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        spun(q, c1, a, a + (b - a).normalized() * r * 2.4, [(0, r * 1.7), (1, r * 1.7)], 6)


def slim_weld(q, pts, r=0.17):
    """A weld bead of four sides that swells at every other point."""
    n = len(pts) - 1
    pipe(q, "Detail", pts, lambda t: r * (1.2 if round(t * n) % 2 else 0.95), 4, 1)


def slim_coil(q, ch, a, b, R, turns, r, sides=4, per=9):
    f = along(a, b)
    long, n = (b - a).length, int(turns * per)
    at = [f @ Vector((math.cos(TAU * i / per) * R, math.sin(TAU * i / per) * R, long * i / n)) for i in range(n + 1)]
    pipe(q, ch, at, r, sides, 1)


def slim_patch(q, ch, f, w, h, seed=2, turn=0.14):
    """`patch` of the grade 1 kit with cheaper welds."""
    m = f @ Matrix.Rotation(turn, 4, "Z")
    torn(q, ch, flat_(m, w, h), 4, 3, 0.24, jag=0.18, seed=seed)  # few cells: less jag, or the welds hang in the air
    at = lambda x, y: m @ Vector((x * w / 2, y * h / 2, 0.14))
    slim_weld(q, [at(-1, -0.8), at(-1.02, 0), at(-0.97, 0.8)], 0.17)
    slim_weld(q, [at(-0.8, 0.93), at(0, 0.89), at(0.75, 0.95)], 0.15)
    for x, y in ((-0.68, -0.62), (0.68, -0.62), (0.68, 0.62)):
        q.bolt(m, x * w / 2, y * h / 2, 0.1, 0.23, "Detail")
    n = m.to_3x3() @ Vector((0, 0, 1))  # the fourth is missing: its hole
    spun(q, "Hardware", at(-0.68, 0.62) - n * 0.06, at(-0.68, 0.62) + n * 0.03, [(0, 0.24), (1, 0.22)], 6)


# ---- what only this grade has

SHEET = ("Secondary", "Primary", "Accent", "Primary", "Primary", "Secondary", "Primary", "Accent")


def build():
    b = Remake("JunkCloak", (14, 14, 14), PAINTS, MESHES)
    junk_look(b)
    keep = p = lean(b)
    slim(keep)
    b.shine.update(Void=(0.55, 0.08), Ivory=(0.75, 0.45), Copper=(0.8, 0.45), Gold=(0.5, 0.55))

    lens(keep, "Hardware", "Red", "Ivory", "Ivory", "Detail")
    for s in (1, -1):  # the ring was cracked and is patched with two scraps, welded on
        for a0, a1, ch in ((20, 105, "Accent"), (190, 250, "Secondary"), (285, 320, "Primary")):
            disk = lambda u, v, a0=a0, a1=a1, s=s: LENS + across(math.radians(a0 + (a1 - a0) * u))[0] * (3.2 + 0.95 * v) + yv(s * 1.56)
            torn(p, ch, disk, 5, 2, 0.14, jag=0.3, seed=a0 + s)
            for a in (a0, a1):
                d = across(math.radians(a))[0]
                slim_weld(
                    p,
                    [LENS + d * r + yv(s * 1.6) + across(math.radians(a))[1] * 0.1 * (-1) ** i for i, r in enumerate((3.2, 3.6, 4.1))],
                    0.12,
                )
    yoke(p, "Hardware", "Primary", "Detail")
    slim_rails(p, "Hardware", "Detail", "Ivory", "Red")

    # the eight sheets: torn all round, some with holes that show the ribs behind
    holes = {
        1: [(0.45, 0.3, 0.1)],
        2: [(0.55, 0.72, 0.13)],
        3: [(0.5, 0.46, 0.09)],
        4: [(0.35, 0.62, 0.14)],
        6: [(0.5, 0.25, 0.12), (0.6, 0.8, 0.08)],
    }
    for k, ch in enumerate(SHEET):
        torn(p, ch, slat(k, -THICK / 2), 5, 9, THICK, holes=holes.get(k, ()), jag=0.3, seed=k + 3)
        for u, v in ((0.24, 0.07), (0.72, 0.07), (0.3, 0.92), (0.72, 0.9)):
            if (k + int(u * 10) + int(v * 10)) % 5:  # some bolts are missing
                bolt_on(p, k, u, v, 0.3, "Detail", -0.02)
        # an inner brace in every sheet, seen through the slit and from behind
        slim_strip(p, "Red", k, 0.12, 0.88, 0.48, 0.55, -THICK - 0.18, -THICK + 0.05, 5, 1)

    # corrugated roofing on one sheet of each shell
    for k, n in ((1, 4), (6, 3)):
        for i in range(n):
            u = 0.16 + 0.68 * i / (n - 1)
            slim_strip(p, SHEET[k], k, u - 0.055, u + 0.055, 0.48 if k == 1 else 0.36, 0.9, -0.1, 0.16, 2, 8, 0.07)
    # crooked patches over patches
    slim_patch(p, "Accent", on(2, 0.45, 0.3, 0.04), 2.5, 2.3, 5, 0.2)
    slim_patch(p, "Secondary", on(3, 0.5, 0.72, 0.04), 2.2, 1.9, 8, -0.22)
    slim_patch(p, "Primary", on(0, 0.5, 0.62, 0.04), 2.3, 2.6, 9, 0.14)
    slim_patch(p, "Secondary", on(4, 0.45, 0.28, 0.04), 2.3, 2.0, 11, -0.16)
    slim_patch(p, "Primary", on(5, 0.55, 0.5, 0.04), 2.6, 2.4, 12, 0.24)
    slim_patch(p, "Secondary", on(7, 0.45, 0.66, 0.04), 2.1, 2.4, 14, -0.12)
    slim_patch(p, "Accent", on(7, 0.55, 0.26, 0.04), 1.7, 1.4, 15, 0.28)
    # fat welds where two sheets lap
    for k, v0, v1 in ((0, 0.1, 0.45), (1, 0.55, 0.82), (2, 0.08, 0.5), (4, 0.4, 0.8), (6, 0.1, 0.4), (5, 0.62, 0.86)):
        u = 0.93
        slim_weld(p, line(k, [(u + 0.02 * (i % 2), v0 + (v1 - v0) * i / 6) for i in range(7)], 0.03), 0.17)
    # flat straps round each shell, bent and bolted
    for side in (1, -1):
        for z, tilt, ch in ((-2.9, 0.5 * side, "Hardware"), (0.2 if side > 0 else -0.6, -0.35, "Hardware")):
            pts = [p_ + V((0, 0, tilt * (i / 30 - 0.5))) for i, p_ in enumerate(strap_round(side, z, 0.14, -52, 60))]
            if side < 0 and z > -2:
                pts = pts[12:]
            p.bent(ch, pts[::3] + pts[-1:], [0.62] * len(pts[::3] + pts[-1:]), 0.2, Z, 0.05)
            for q_ in (pts[1], pts[len(pts) // 2], pts[-2]):
                d = V((q_.x, q_.y, 0)).normalized()
                p.bolt(face(q_ + d * 0.06, (-d.y, d.x, 0), Z, d), 0, 0, 0, 0.24, "Detail")
        # wire lashed round the upper rail and over the top edge of two sheets
        k = 2 if side > 0 else 6
        for i in range(4):
            u = 0.32 + 0.07 * i
            pipe(p, "Detail", line(k, [(u, 0.99), (u + 0.01, 0.9), (u + 0.02, 0.82)], 0.07), 0.09, 4, 1)
            pipe(p, "Detail", [point(k, u, 0.99, 0.07), point(k, u + 0.03, 1.0, -0.4), point(k, u + 0.01, 0.88, -0.8)], 0.09, 4, 2)
    # rust
    for i, (k, u, v) in enumerate(
        ((0, 0.5, 0.22), (1, 0.6, 0.75), (2, 0.3, 0.6), (3, 0.45, 0.14), (4, 0.65, 0.14), (5, 0.4, 0.16), (6, 0.35, 0.56), (7, 0.55, 0.88))
    ):
        rust(p, slat(k), u, v, 0.2, 0.09 + 0.02 * (i % 3), i, lift=0.07)
        rust(p, slat(k), 0.75 - 0.5 * u, (v + 0.4) % 0.8 + 0.1, 0.14, 0.05, i + 20, lift=0.08)

    # ---- the piston of each shell: one a real one, one a pipe with a spring from another machine
    for side in (1, -1):
        a, c = shut_points(side)
        if side > 0:
            slim_piston(p, a, c, 0.45, 0.45)
        else:
            spun(p, "Hardware", a, c, [(0, 0.23), (1, 0.23)], 6)
            slim_coil(p, "Accent", a, c, 0.42, 6, 0.13, 5, 8)
            for e, way in ((a, c - a), (c, a - c)):
                spun(p, "Hardware", e, e + way.normalized() * 0.19, [(0, 0.48), (0.7, 0.52), (1, 0.42)], 10)
        slim_coil(p, "Detail", a.lerp(c, 0.04), a.lerp(c, 0.22), 0.52, 3, 0.08)

    # ---- the drum: an old oil can with hoops, a welded patch and a coil of wire
    spun(
        p,
        "Primary",
        (0, 0, -5.4),
        (0, 0, -3.5),
        [(0, 2.9), (0.08, 3.15), (0.16, 2.85), (0.45, 2.85), (0.52, 3.1), (0.6, 2.85), (0.86, 2.85), (0.93, 3.1), (1, 2.6)],
        28,
    )
    for deg, ch, w in ((90, "Secondary", 1.9), (-90, "Accent", 2.2), (35, "Accent", 1.0)):
        a = math.radians(deg)
        d = V((math.cos(a), math.sin(a), 0))
        f = face(d * 2.86 + V((0, 0, -4.45)), (-d.y, d.x, 0), Z, d)
        p.slab(ch, f, box(-w / 2, -0.68, w / 2, 0.72, 0.2), 0.22, 0.05)
        slim_weld(p, [f @ V((-w / 2, -0.6, 0.22)), f @ V((-w / 2 + 0.06, 0.05, 0.24)), f @ V((-w / 2, 0.66, 0.2))], 0.12)
        for x in (-w / 2 + 0.3, w / 2 - 0.3):
            p.bolt(f, x, -0.3, 0.2, 0.26, "Detail")
    slim_coil(p, "Detail", V((0, 0, -3.95)), V((0, 0, -3.6)), 3.05, 2.6, 0.1, 4, 14)

    # ---- the foot: a thick dark plate with scraps welded on
    half, low, high = FOOT
    p.slab("Hardware", frame((0, 0, low), X, Y), box(-half, -half, half, half, 2.1), high - low - 0.35, 0.22)
    for seed, (x, y, w, h, ch, turn) in enumerate(
        (
            (-2.6, 2.3, 4.2, 4.0, "Secondary", 0.05),
            (2.5, 2.5, 4.3, 3.7, "Primary", -0.07),
            (2.6, -2.4, 4.0, 4.2, "Accent", 0.04),
            (-2.5, -2.4, 4.1, 3.9, "Primary", -0.05),
        )
    ):
        m = frame((x, y, high - 0.3 + 0.04 * seed), (math.cos(turn), math.sin(turn), 0), (-math.sin(turn), math.cos(turn), 0))
        torn(p, ch, flat_(m, w, h), 4, 4, 0.24, jag=0.3, seed=60 + seed, holes=[(0.3, 0.3, 0.12)] if seed == 1 else ())
        p.bolt(m, math.copysign(w / 2 - 0.55, x), math.copysign(h / 2 - 0.55, y), 0.1, 0.4, "Detail")
    for x, y, s in ((-4.4, 0.4, 1), (4.45, -0.5, -1)):
        slim_weld(p, [V((x, y - 1.6, high - 0.12)), V((x + 0.15 * s, y, high - 0.1)), V((x - 0.1 * s, y + 1.5, high - 0.12))], 0.22)
    # side walls of the foot: nailed on strips and two empty eyes
    for i, deg in enumerate((0, 90, 180, 270)):
        a = math.radians(deg)
        d = V((math.cos(a), math.sin(a), 0))
        f = face(d * (half - 0.04) + V((0, 0, (low + high) / 2 - 0.1)), (-d.y, d.x, 0), Z, d)
        torn(p, SHEET[i], flat_(f @ Matrix.Translation((0.3 - 0.2 * i, 0, 0.1)), 4.2 - 0.3 * i, 1.25), 5, 2, 0.2, jag=0.35, seed=70 + i)
        for x in (-1.4, 1.3):
            p.bolt(f, x + 0.2, 0, 0.18, 0.28, "Detail")
    # cables from the foot to the pivots, and a loose end
    slim_hose(p, [(3.6, 3.4, high - 0.2), (4.2, 3.0, -3.6), (5.0, 1.4, -1.4), (4.85, 0.4, 0.5)], 0.24)
    slim_hose(p, [(-3.4, -3.6, high - 0.2), (-4.4, -2.8, -3.8), (-4.9, -1.5, -1.6), (-4.8, -0.5, 0.4)], 0.28)
    slim_hose(p, [(-3.0, 3.6, high - 0.2), (-2.6, 3.9, -3.9), (-1.7, 3.0, -3.4), (-0.9, 2.3, -4.2)], 0.22)

    chips(p, 12, 3, "Primary", 0.7)
    chips(p, 8, 5, "Secondary", 0.7)
    tuck(b)
    return b
