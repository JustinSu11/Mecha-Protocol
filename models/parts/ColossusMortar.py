"""Skyfall: a mortar built as a stone tower in four thick steps with a crenellated crown and blue light in its seams, hung on
two bearings between four stone buttresses on a round paved foot.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from kit.mortar import pipe as lean
from kit.remake import *  # noqa: F403
from parts.SiegeLauncher import E, V, pin, plate, ring, rivet, rod
from parts.SiegeMortar import disc

GRADE = "Colossus"
PAINTS = {"Primary": "#93a6b0", "Secondary": "#2d4456", "Accent": "#c8603a", "Hardware": "#17191c", "Detail": "#7d868f"}
MESHES = {c: [("*", (c,))] for c in (*PAINTS, "Glow")}
GLOW = "#4a8dff"
PLAIN = 9000

TUBE = lean("Mortar")  # the pipe drawn flat: mouth at y = 0, z to the back of the mortar


def T(x, y, z):
    return TUBE @ V(x, y, z)


# ---- pieces that the three Colossus mortars share


def make(name, paints, meshes, build_, at):
    """The clean low shapes go into `keep`, the close-up pieces into `fine`. One tiny stud of each color, hidden in solid metal
    at `at`, so that no mesh holds only kept and close-up faces."""
    b = Remake(name, (16, 20, 20), paints, meshes)
    b.main.bevel = 0
    build_(b.node("keep", soft=0), b.node("fine", soft=0, ornament=True))
    q = b.node("studs", soft=0)
    for i, ch in enumerate((*paints, "Glow")):
        q.bolt(frame(Vector(at) + Vector((0.12 * i - 0.3, 0, 0)), X, Y), 0, 0, 0, 0.08, ch)
    return b


def beam(k, ch, a, b, wa, ha, wb, hb, side=(1, 0, 0), c=0.2):
    """A solid bar with cut edges from a to b. w is along `side`, h across it."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = Vector(side)
    u = (u - d * u.dot(d)).normalized()
    v = d.cross(u)
    if not c:
        k.loft(ch, FLAT, [[tuple(p + u * x * w / 2 + v * y * h / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, w, h in ((a, wa, ha), (b, wb, hb))])
        return
    loops = []
    long = (b - a).length
    for t, s in ((0, c), (min(c / long, 0.3), 0), (1 - min(c / long, 0.3), 0), (1, c)):
        p = a.lerp(b, t)
        w, h = (wa + (wb - wa) * t) / 2 - s, (ha + (hb - ha) * t) / 2 - s
        e = min(c, w * 0.6, h * 0.6)
        loops.append([tuple(p + u * x + v * y) for x, y in box(-w, -h, w, h, e)])
    k.loft(ch, FLAT, loops)


def stone(k, ch, y0, y1, ri, ro, d0, d1, c=0.18):
    """One cut stone around the flat pipe: from y0 to y1, between two radii and two angles in degrees."""
    e = math.degrees(c / ro)
    loops = []
    for d, s in ((d0, c), (d0 + e, 0), (d1 - e, 0), (d1, c)):
        n = E(d)
        pts = [(ri, y0 + s), (ro - c - s, y0 + s), (ro - s, y0 + c + s), (ro - s, y1 - c - s), (ro - c - s, y1 - s), (ri, y1 - s)]
        loops.append([tuple(n * r + Vector((0, y, 0))) for r, y in pts])
    k.loft(ch, FLAT, loops)


def course(k, ch, y0, y1, ri, ro, count, turn, gap=4.0, c=0.18):
    for i in range(count):
        a = turn + 360 * i / count
        stone(k, ch, y0, y1, ri, ro, a + gap / 2, a + 360 / count - gap / 2, c)


def bore(k, ch="Secondary", r=4.1, sides=14, hole=2.65):
    """The lip of the mouth and the deep black bore. In the flat pipe, the mouth ends at y = 0.18."""
    ring(k, ch, -1.5, 0.0, r, hole, sides, 0.3)
    ring(k, "Accent", -0.15, 0.18, 3.2, hole + 0.07, sides, 0.06)
    ring(k, "Hardware", -6.0, -0.2, 2.75, 2.5, 14, 0.04)
    rod(k, "Hardware", (0, -6.4, 0), (0, -5.9, 0), [(0, 2.7), (1, 2.7)], 14)
    rod(k, "Detail", (0, -5.9, 0), (0, -4.7, 0), [(0, 1.5), (0.5, 1.2), (1, 0.45)], 10)


def shell(k, base, top, r, band="Glow", body="Secondary", nose="Detail"):
    """A standing finned mortar shell with a band of light."""
    a, b = Vector(base), Vector(top)

    def at(t):
        return a.lerp(b, t)

    rod(k, "Hardware", a, at(0.3), [(0, r * 0.55), (1, r * 0.5)], 8)
    rod(k, body, at(0.24), at(0.66), [(0, r * 0.5), (0.3, r), (1, r)], 10)
    rod(k, band, at(0.64), at(0.73), [(0, r * 1.03), (1, r * 1.03)], 10)
    rod(k, nose, at(0.71), b, [(0, r * 0.97), (0.4, r * 0.78), (1, r * 0.2)], 10)
    for i in range(4):
        t = TAU * i / 4 + 0.6
        n = Vector((math.cos(t), math.sin(t), 0))
        beam(k, "Accent", a + n * r * 0.62 + V(0, 0, 0.05), a + n * r * 0.62 + (b - a) * 0.22, r * 0.75, 0.3, r * 0.4, 0.3, n, 0)


# ---- Skyfall

PIVOT = 8.0  # how far behind the mouth the pipe tilts


def tower(k, fine):
    """The pipe: a core of light, four steps of cut stone with a dark cornice on each, and the crown with its merlons."""
    bore(k, "Secondary", 3.9)
    rod(k, "Hardware", (0, -14.5, 0), (0, -6.3, 0), [(0, 3.0), (1, 3.0)], 12)
    ring(k, "Glow", -13.9, -2.0, 3.45, 2.85, 14, 0.04)
    steps = ((-14.3, -11.0, 5.0, 8), (-10.3, -7.0, 4.62, 8), (-6.3, -3.55, 4.2, 8))
    for n, (y0, y1, r, count) in enumerate(steps):
        mid = y0 + (y1 - y0) * 0.5
        course(k, "Primary", y0, mid - 0.14, 3.3, r, count, 9 + n * 18, 4.5)
        course(k, "Primary", mid + 0.14, y1, 3.3, r - 0.06, count, 27 + n * 18, 4.5)
        ring(k, "Secondary", y1 - 0.02, y1 + 0.45, r + 0.22, 3.2, 14, 0.14)
        for i in range(count):
            if i % 2 == 0:
                d = 27 + n * 18 + 18 + 360 * i / count
                out = E(d)
                rivet(fine, out * (r + 0.14) + V(0, y1 + 0.2, 0), out, 0.28, "Detail")
            d = 9 + n * 18 + 18 + 360 * i / count
            out = E(d)
            t = out.cross(Vector(Y))
            at = out * (r * math.cos(math.radians(18)) + 0.08)
            if i % 4 == 1:
                # an arrow slit that looks into the light
                plate(k, "Hardware", at + V(0, (y0 + mid) / 2, 0) + out * 0.08, Y, t, out, box(-0.62, -0.42, 0.62, 0.42, 0.2), 0.16, 0.04)
                plate(k, "Glow", at + V(0, (y0 + mid) / 2, 0) + out * 0.22, Y, t, out, box(-0.42, -0.14, 0.42, 0.14, 0.1), 0.12, 0.03)
            elif i % 2 == 0:
                for u, v in ((-0.3, 0.5), (0.15, -0.55)):
                    plate(fine, "Detail", at + V(0, (y0 + mid) / 2 + u, 0) + t * v + out * 0.05, Y, t, out, [(-0.45, 0), (0.05, -0.12), (0.5, 0.06), (0, 0.1)], 0.14, 0.02)
    # the crown: corbels under a ring of stones, and merlons around the mouth
    for i in range(10):
        d = 18 + 36 * i
        out = E(d)
        k.loft("Secondary", FLAT, [[tuple(out * r + Vector((0, y, 0)) + out.cross(Vector(Y)) * s) for r, y in ((3.2, -3.5), (4.55, -2.75), (4.55, -2.35), (3.2, -2.35))] for s in (-0.5, 0.5)])
    course(k, "Primary", -2.55, -1.25, 3.5, 4.75, 10, 0, 3.5, 0.2)
    ring(k, "Secondary", -1.3, -1.0, 4.45, 3.5, 20, 0.08)
    for i in range(8):
        stone(k, "Primary", -1.05, 0.06, 3.6, 4.9, 45 * i + 9, 45 * i + 36, 0.2)
        out = E(45 * i + 22.5)
        rivet(fine, out * 3.6 + V(0, -0.02, 0), (0, 1, 0), 0.24, "Detail")
    # the cradle band with its two trunnions
    ring(k, "Hardware", -8.55, -7.45, 4.86, 3.4, 14, 0.2)
    for i in range(14):
        out = E(360 * i / 14 + 360 / 28)
        rivet(fine, out * 4.82 + V(0, -8.0, 0), out, 0.28, "Detail")
    # the breech: stepped stone rings and an iron knob
    ring(k, "Secondary", -15.0, -14.25, 4.2, 1.0, 14, 0.25)
    ring(k, "Glow", -15.3, -14.95, 2.9, 1.0, 14, 0.06)
    ring(k, "Primary", -15.95, -15.25, 3.0, 0.8, 14, 0.25)
    pin(k, "Hardware", (0, -16.5, 0), (0, -15.8, 0), 1.4, 10)
    pin(k, "Accent", (0, -16.75, 0), (0, -16.4, 0), 0.6, 6, 0.08)
    for i in range(8):
        rivet(fine, E(45 * i) * 2.3 + V(0, -15.93, 0), (0, -1, 0), 0.3, "Accent")
        rivet(fine, E(45 * i + 22) * 3.6 + V(0, -14.98, 0), (0, -1, 0), 0.34, "Detail")


def paving(k, fine):
    """The round foot: a black sole, a slate deck, curb stones around the rim with light between them, and flagstones."""
    disc(k, "Hardware", [(-9.65, 6.9), (-9.4, 7.3), (-8.7, 7.3)], 16)
    disc(k, "Secondary", [(-10.0, 1.6), (-9.6, 2.0)], 8)
    disc(k, "Glow", [(-9.35, 7.55), (-9.05, 7.55)], 16)
    disc(k, "Secondary", [(-8.8, 7.15), (-8.55, 7.15), (-8.4, 7.0)], 16)
    for i in range(12):
        a0, a1 = TAU * i / 12 + 0.035, TAU * (i + 1) / 12 - 0.035
        loops = []
        for a in (a0, (a0 + a1) / 2, a1):
            loops.append([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((6.8, -9.7), (7.75, -9.7), (7.95, -9.45), (7.95, -8.6), (7.6, -8.25), (6.8, -8.25))])
        k.loft("Primary", FLAT, loops)
        m = (a0 + a1) / 2
        out = V(math.cos(m), math.sin(m), 0)
        rivet(fine, out * 7.2 + V(0, 0, -8.25), (0, 0, 1), 0.34, "Accent")
        rivet(fine, out * 7.92 + V(0, 0, -9.05), out, 0.32, "Detail")
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        for r in (2.6,):
            n, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            beam(k, "Secondary", n * 1.4 + V(0, 0, -9.8), n * 6.8 + V(0, 0, -9.8), 0.9, 0.4, 1.7, 0.4, t, 0.08)
            rivet(fine, n * 5.6 + V(0, 0, -9.7), (0, 0, -1), 0.28, "Detail")
    for i in range(6):
        a = TAU * i / 6 + 0.15
        n, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        beam(k, "Detail", n * 3.3 + V(0, 0, -8.33), n * 6.3 + V(0, 0, -8.33), 1.5, 0.24, 2.6, 0.24, t, 0.08)
        rivet(fine, n * 5.7 + V(0, 0, -8.22), (0, 0, 1), 0.26, "Hardware")


def buttress(k, fine, sx, sy):
    """One buttress: a stepped pier with a spike on the foot, and three cut stones that climb to the bearing, with light inside."""
    foot = V(sx * 5.2, sy * 5.3, -8.3)
    path = [foot + V(0, 0, 1.4), V(sx * 5.75, sy * 4.9, -4.6), V(sx * 6.05, sy * 3.0 + 0.3, -1.7), V(sx * 6.1, sy * 1.0 + 0.6, 0.1)]
    wide = [2.1, 1.85, 1.65, 1.5]
    for i in range(3):
        a, b = path[i], path[i + 1]
        d = (b - a).normalized()
        beam(k, "Glow", a, b, wide[i] - 0.8, wide[i] - 0.75, wide[i + 1] - 0.8, wide[i + 1] - 0.75, c=0)
        beam(k, "Primary", a + d * 0.1, b - d * 0.1, wide[i] * 0.92, wide[i], wide[i + 1] * 0.92, wide[i + 1])
        up = V(1, 0, 0).cross(d).normalized()
        if up.y * sy < 0:
            up = -up
        lift = up * ((wide[i] + wide[i + 1]) / 4 + 0.08)
        beam(k, "Secondary", a.lerp(b, 0.14) + lift, a.lerp(b, 0.86) + lift, 0.9, 0.4, 0.8, 0.4, (1, 0, 0), 0.1)
        for t in (0.5,):
            at = a.lerp(b, t)
            rivet(fine, at + V(sx * ((wide[i] + wide[i + 1]) * 0.23 - 0.02), 0, 0), (sx, 0, 0), 0.34, "Accent")
    for z0, z1, w, ch in ((-8.45, -7.3, 2.6, "Secondary"), (-7.4, -6.3, 2.15, "Primary")):
        beam(k, ch, (foot.x, foot.y, z0), (foot.x, foot.y, z1), w, w, w - 0.15, w - 0.15, (1, 0, 0), 0.22)
        rivet(fine, V(foot.x + sx * (w / 2 - 0.1), foot.y, (z0 + z1) / 2), (sx, 0, 0), 0.34, "Detail")
    # the pinnacle
    at = V(foot.x, foot.y + sy * 0.75, -6.4)
    beam(k, "Secondary", at, at + V(0, 0, 1.3), 0.95, 0.95, 0.85, 0.85, (1, 0, 0), 0.14)
    beam(k, "Accent", at + V(0, 0, 1.25), at + V(0, 0, 2.5), 1.1, 1.1, 0.3, 0.3, (1, 0, 0), 0.1)


def skyfall(k, fine):
    paving(k, fine)
    with k.placed(TUBE), fine.placed(TUBE):
        tower(k, fine)
    p = T(0, -PIVOT, 0)
    for s in (-1, 1):
        pin(k, "Hardware", (s * 4.4, p.y, p.z), (s * 7.3, p.y, p.z), 1.85, 14, 0.3)
        pin(k, "Secondary", (s * 5.35, p.y, p.z), (s * 6.0, p.y, p.z), 2.05, 10, 0.16)
        pin(k, "Secondary", (s * 6.85, p.y, p.z), (s * 7.55, p.y, p.z), 1.45, 12)
        pin(k, "Glow", (s * 7.5, p.y, p.z), (s * 7.68, p.y, p.z), 0.95, 12, 0.04)
        pin(k, "Accent", (s * 7.6, p.y, p.z), (s * 7.98, p.y, p.z), 0.6, 6, 0.1)
        for i in range(6):
            t = TAU * i / 6
            rivet(fine, (s * 7.55, p.y + math.cos(t) * 1.15, p.z + math.sin(t) * 1.15), (s, 0, 0), 0.24, "Detail")
        for front in (-1, 1):
            buttress(k, fine, s, front)
        # a tie beam between the two piers of a side, and the two shells that stand on the deck under the bearing
        beam(k, "Hardware", (s * 4.7, -4.6, -7.7), (s * 4.7, 4.6, -7.7), 0.8, 0.8, 0.8, 0.8, c=0)
        shell(k, (s * 6.45, 0, -8.35), (s * 6.45, 0, -2.0), 1.25)
        pin(k, "Hardware", (s * 6.45, 0, -8.4), (s * 6.45, 0, -7.9), 1.3, 10, 0.1)
        beam(k, "Hardware", (s * 4.8, 0, -5.4), (s * 6.0, 0, -5.4), 0.7, 0.5, 0.7, 0.5, (0, 1, 0), 0)
        beam(k, "Hardware", (s * 4.7, 0, -7.9), (s * 4.7, 0, -5.2), 0.7, 0.7, 0.7, 0.7, c=0)
    # the block that takes the recoil, under the tower, and steps at the front
    for z0, z1, w, y0, y1, ch in ((-8.45, -7.6, 3.0, -4.4, 1.6, "Secondary"), (-7.7, -6.7, 2.3, -3.6, 0.6, "Hardware")):
        beam(k, ch, (0, y0, (z0 + z1) / 2), (0, y1, (z0 + z1) / 2), w * 2, z1 - z0, w * 2, z1 - z0, (1, 0, 0), 0.25)
        for s in (-1, 1):
            for y in (y0 + 1.0, y1 - 1.0):
                rivet(fine, (s * w, y, (z0 + z1) / 2), (s, 0, 0), 0.34, "Accent")
    for y, w, h in ((4.3, 3.6, 0.55), (5.4, 2.8, 0.4)):
        beam(k, "Primary", (-w / 2, y, -8.3 + h / 2), (w / 2, y, -8.3 + h / 2), 1.3, h, 1.3, h, (0, 1, 0), 0.12)


def build():
    return make("ColossusMortar", PAINTS, MESHES, skyfall, (0, -1, -7.2))
