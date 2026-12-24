"""Titan's Grip: a six-sided pipe with a red mouth that two giant steel hands close around and hold up off its round foot, on two
armored forearms, with three shells standing in front.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from parts.ColossusMortar import T, TUBE, beam, bore, make, shell
from parts.SiegeLauncher import E, V, pin, plate, ring, rivet, rod
from parts.SiegeMortar import disc, side

GRADE = "Colossus"
PAINTS = {"Primary": "#b0432b", "Secondary": "#a7b0b8", "Accent": "#d39236", "Hardware": "#17191c", "Detail": "#33444a"}
MESHES = {c: [("*", (c,))] for c in (*PAINTS, "Glow")}
GLOW = "#f7b733"
PLAIN = 9000


def pipe_(k, fine):
    """The six-sided pipe: thick dark drums with a plate on each face, light in the gaps, the red mouth and the breech."""
    bore(k, "Hardware", 3.3, 14)
    rod(k, "Hardware", (0, -14.2, 0), (0, -6.3, 0), [(0, 2.95), (1, 2.95)], 12)
    ring(k, "Glow", -13.6, -2.8, 3.35, 3.2, 6, 0.04)
    for y0, y1, r in ((-14.0, -10.3, 4.25), (-9.5, -5.3, 3.95), (-4.5, -3.0, 3.9)):
        ring(k, "Detail", y0, y1, r, 3.25, 6, 0.3)
        ring(k, "Accent", y1 - 0.53, y1 - 0.17, r + 0.16, r - 0.4, 6, 0.06)
    # on the faces that no hand covers: a hatch with bolts, or a row of vent slits over the light
    for deg in (60, 120, 240, 300):
        out = E(deg)
        t = out.cross(Vector(Y))
        for y, r, h in ((-12.15, 4.25, 1.2), (-7.4, 3.95, 1.4)):
            at = out * (r * math.cos(math.pi / 6) - 0.05) + V(0, y, 0)
            plate(k, "Secondary", at, Y, t, out, box(-h, -1.25, h, 1.25, 0.35), 0.36, 0.12)
            for v in (-0.45, 0.45):
                plate(k, "Hardware", at + out * 0.34 + t * v, Y, t, out, box(-h + 0.5, -0.17, h - 0.5, 0.17, 0.08), 0.14, 0.03)
            for u in (-h + 0.35, h - 0.35):
                for v in (-0.9, 0.9):
                    rivet(fine, at + out * 0.34 + V(0, u, 0) + t * v, out, 0.22, "Accent")
    # the mouth
    ring(k, "Primary", -2.8, -0.05, 4.7, 3.25, 6, 0.45)
    ring(k, "Secondary", -3.2, -2.7, 4.4, 3.25, 6, 0.12)
    ring(k, "Accent", -1.75, -1.25, 4.85, 4.2, 6, 0.1)
    for i in range(6):
        out = E(60 * i)
        t = out.cross(Vector(Y))
        at = out * (4.7 * math.cos(math.pi / 6) - 0.04)
        plate(k, "Hardware", at + V(0, -0.8, 0), Y, t, out, box(-0.4, -0.95, 0.4, 0.95, 0.2), 0.14, 0.04)
        for v in (-1.5, 1.5):
            rivet(fine, at + V(0, -0.6, 0) + t * v, out, 0.28, "Secondary")
        rivet(fine, E(60 * i + 30) * 3.8 + V(0, -0.07, 0), (0, 1, 0), 0.34, "Accent")
    # the breech
    ring(k, "Secondary", -14.6, -13.9, 3.9, 1.0, 6, 0.25)
    ring(k, "Primary", -15.3, -14.55, 3.2, 0.8, 6, 0.22)
    ring(k, "Glow", -15.5, -15.25, 1.9, 0.6, 12, 0.04)
    pin(k, "Hardware", (0, -16.0, 0), (0, -15.3, 0), 1.6, 10)
    pin(k, "Accent", (0, -16.35, 0), (0, -15.9, 0), 0.7, 6, 0.1)
    for i in range(6):
        rivet(fine, E(60 * i) * 2.6 + V(0, -15.28, 0), (0, -1, 0), 0.3, "Secondary")


def digit(k, fine, s, points, wide, thick):
    """One finger of a hand, from its knuckle to its tip: one long bent steel piece that tapers, with a dark ring at each
    joint. Points are (angle from the hand's side towards the front, radius, y)."""
    pts = [E(-d if s > 0 else 180 + d) * r + Vector((0, y, 0)) for d, r, y in points]
    n = len(pts) - 1
    sizes = (1.0, 0.94, 0.84, 0.5) if n == 3 else (1.0, 0.9, 0.5)
    u = Vector(Y)

    def section(i, at, along_, grow=1.0, shrink=0.0):
        d = along_.normalized()
        side_ = (u - d * u.dot(d)).normalized()
        v = d.cross(side_)
        w, h = wide * sizes[i] * grow / 2 - shrink, thick * sizes[i] * grow / 2 - shrink
        return [tuple(at + side_ * x + v * y) for x, y in box(-w, -h, w, h, min(w, h) * 0.55)]

    dirs = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    mean = [dirs[0]] + [(a + b).normalized() for a, b in zip(dirs, dirs[1:])] + [dirs[-1]]
    loops = [section(i, pts[i], mean[i]) for i in range(n + 1)]
    loops.append(section(n, pts[-1] + dirs[-1] * 0.35, dirs[-1], 1.0, 0.22))
    k.loft("Secondary", FLAT, loops)
    for i in range(1, n):
        k.loft("Hardware", FLAT, [section(i, pts[i] + mean[i] * e, mean[i], 1.14) for e in (-0.22, 0.22)])
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if i < n - 1:
            out = Vector((a.x + b.x, 0, a.z + b.z)).normalized()
            rivet(fine, a.lerp(b, 0.5) + out * (thick * sizes[i] / 2 - 0.12), out, 0.26, "Accent")


def hand(k, fine, s):
    """Drawn on the flat pipe: the palm at the side, four fingers round the front and the thumb round the back."""
    for i, y in enumerate((-10.8, -7.9, -5.0)):
        far = (72, 76, 70)[i]
        digit(k, fine, s, [(2, 5.05, y), (30, 5.35, y), (54, 5.05, y), (far, 4.25, y)], 1.8, 1.65)
        # the knuckle: a round steel dome with a red guard
        n = E(2 if s > 0 else 178)
        pin(k, "Secondary", n * 5.0 + V(0, y, 0), n * 6.15 + V(0, y, 0), 0.92, 8, 0.36)
        pin(k, "Primary", n * 6.05 + V(0, y, 0), n * 6.45 + V(0, y, 0), 0.55, 8, 0.14)
    digit(k, fine, s, [(-22, 5.0, -11.4), (-52, 5.1, -12.1), (-76, 4.35, -12.3)], 2.1, 1.8)
    # the palm, a red guard on its back and the pivot through it
    side(k, "Secondary", s, 3.9, [(-12.4, -0.6), (-11.4, -1.3), (-4.2, -1.3), (-3.55, -0.4), (-3.55, 2.0), (-5.2, 3.1), (-11.0, 3.1), (-12.4, 2.0)], 1.5, 0.4)
    side(k, "Primary", s, 5.3, [(-11.2, 0.9), (-10.4, 0.35), (-5.3, 0.35), (-4.5, 1.0), (-5.6, 2.55), (-10.4, 2.55), (-11.2, 1.8)], 0.5, 0.2)
    # inside the palm: a red pad for each finger, and a tendon that runs past them
    for y in (-10.8, -7.9, -5.0):
        beam(k, "Primary", (s * 3.72, y, 1.6), (s * 3.72, y, 3.0), 0.6, 2.1, 0.6, 1.7, (1, 0, 0), 0.14)
        beam(fine, "Hardware", (s * 3.4, y - 0.75, 1.95), (s * 3.4, y + 0.75, 1.95), 0.3, 0.3, 0.3, 0.3, (1, 0, 0), 0)
        rivet(fine, (s * 3.42, y, 2.3), (-s, 0, 0), 0.24, "Accent")
    pin(k, "Detail", (s * 3.3, -12.1, 2.7), (s * 3.3, -3.8, 2.7), 0.3, 4, 0.04)
    for y in (-12.0, -9.35, -6.45, -3.9):
        beam(k, "Accent", (s * 3.1, y, 2.7), (s * 4.0, y, 2.7), 0.45, 0.8, 0.45, 0.8, (0, 1, 0), 0.1)
    pin(k, "Hardware", (s * 5.6, -8.0, 1.35), (s * 6.45, -8.0, 1.35), 1.35, 12, 0.22)
    pin(k, "Accent", (s * 6.35, -8.0, 1.35), (s * 6.85, -8.0, 1.35), 0.95, 12, 0.12)
    pin(k, "Primary", (s * 6.75, -8.0, 1.35), (s * 7.2, -8.0, 1.35), 0.45, 6, 0.1)
    for y in (-10.1, -5.9):
        for v in (0.95, 1.95):
            rivet(fine, (s * 5.8, y, v), (s, 0, 0), 0.26, "Accent")


def arm(k, fine, s):
    """The forearm that carries a hand: a socket on the foot, an armored bone, an elbow, a gauntlet cuff and a piston."""
    base = V(s * 5.9, -3.6, -8.1)
    elbow = V(s * 6.4, -3.7, -4.6)
    wrist = T(s * 4.9, -10.4, 1.2)
    pin(k, "Primary", (base.x, base.y, -8.6), (base.x, base.y, -7.5), 1.7, 10, 0.2)
    pin(k, "Secondary", (base.x, base.y, -7.6), (base.x, base.y, -6.9), 1.35, 10, 0.16)
    for i in range(5):
        a = TAU * i / 5 + (0 if s > 0 else math.pi)
        rivet(fine, (base.x + math.cos(a) * 1.4, base.y + math.sin(a) * 1.4, -7.5), (0, 0, 1), 0.24, "Accent")
    for a, b, w0, w1 in ((base + V(0, 0, 0.9), elbow, 1.5, 1.8), (elbow, wrist, 1.9, 2.3)):
        d = (b - a).normalized()
        beam(k, "Hardware", a, b, w0 * 0.6, w0 * 0.6, w1 * 0.6, w1 * 0.6)
        beam(k, "Secondary", a.lerp(b, 0.14), b - d * 0.5, w0, w0, w1, w1, (1, 0, 0), 0.34)
        out = V(s, 0, 0)
        out = (out - d * out.dot(d)).normalized()
        lift = out * ((w0 + w1) / 4 + 0.1)
        beam(k, "Primary", a.lerp(b, 0.2) + lift, a.lerp(b, 0.82) + lift, 0.45, w0 * 0.8, 0.45, w1 * 0.8, d.cross(out), 0.14)
        for t in (0.34, 0.68):
            rivet(fine, a.lerp(b, t) + out * ((w0 + w1) / 4 + 0.28), out, 0.26, "Accent")
    pin(k, "Hardware", elbow - V(1.25, 0, 0), elbow + V(1.25, 0, 0), 1.15, 10, 0.2)
    pin(k, "Accent", elbow + V(s * 1.15, 0, 0), elbow + V(s * 1.55, 0, 0), 0.7, 8, 0.1)
    d = (wrist - elbow).normalized()
    pin(k, "Primary", wrist - d * 2.1, wrist - d * 0.8, 1.75, 10, 0.3)
    pin(k, "Accent", wrist - d * 0.9, wrist - d * 0.5, 1.95, 10, 0.1)
    # the piston behind the arm
    a, b = V(s * 4.3, -6.3, -8.3), elbow.lerp(wrist, 0.45) + V(s * -0.3, -0.5, 0)
    m = a.lerp(b, 0.55)
    pin(k, "Detail", a, m, 0.68, 8)
    pin(k, "Accent", a.lerp(b, 0.5), a.lerp(b, 0.6), 0.82, 8, 0.08)
    rod(k, "Secondary", m, b, [(0, 0.38), (1, 0.38)], 6)
    for p in (a, b):
        pin(k, "Hardware", p - V(0.75, 0, 0), p + V(0.75, 0, 0), 0.62, 8)


def foot(k, fine):
    """The round foot: a black sole, a dark deck with a rim of keyed steel blocks, and ribs below."""
    disc(k, "Hardware", [(-9.65, 7.0), (-9.4, 7.4), (-8.9, 7.4)], 16)
    disc(k, "Detail", [(-9.0, 7.55), (-8.75, 7.55), (-8.5, 7.25)], 16)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        loops = [[(math.cos(b) * r, math.sin(b) * r, z) for r, z in ((6.7, -9.5), (7.7, -9.5), (7.95, -9.2), (7.95, -8.55), (7.65, -8.25), (6.7, -8.25))] for b in (a - 0.22, a, a + 0.22)]
        k.loft("Secondary", FLAT, loops)
        n = V(math.cos(a), math.sin(a), 0)
        rivet(fine, n * 7.25 + V(0, 0, -8.25), (0, 0, 1), 0.34, "Accent")
        rivet(fine, n * 7.92 + V(0, 0, -8.9), n, 0.3, "Hardware")
        b = TAU * i / 8
        n, t = V(math.cos(b), math.sin(b), 0), V(-math.sin(b), math.cos(b), 0)
        beam(k, "Primary", n * 7.3 + V(0, 0, -8.7), n * 7.75 + V(0, 0, -8.7), 1.3, 0.5, 1.1, 0.4, t, 0.1)
        beam(k, "Secondary", n * 1.6 + V(0, 0, -9.8), n * 6.9 + V(0, 0, -9.8), 0.9, 0.4, 1.6, 0.4, t, 0.08)
        rivet(fine, n * 5.8 + V(0, 0, -9.7), (0, 0, -1), 0.28, "Accent")
    disc(k, "Primary", [(-10.0, 1.7), (-9.6, 2.1)], 8)
    # the scorched plate under the pipe, with vent bars over a glow
    beam(k, "Hardware", (0, -5.4, -8.4), (0, 2.6, -8.4), 6.0, 0.4, 6.0, 0.4, (1, 0, 0), 0.12)
    disc(k, "Glow", [(-8.3, 1.9), (-8.12, 1.9)], 12, y=-1.4)
    for y in (-2.4, -1.4, -0.4):
        beam(k, "Secondary", (-2.3, y, -8.0), (2.3, y, -8.0), 0.45, 0.3, 0.45, 0.3, (0, 1, 0), 0.08)
    for x in (-2.55, 2.55):
        beam(k, "Primary", (x, -3.4, -8.05), (x, 0.6, -8.05), 0.9, 0.6, 0.9, 0.6, (1, 0, 0), 0.16)
        for y in (-2.7, -0.1):
            rivet(fine, (x, y, -7.75), (0, 0, 1), 0.3, "Accent")


def treads(k, fine):
    """Raised plates with grip bars in two rings round the deck, wherever nothing else stands."""
    taken = [(sx * 5.9, -3.6, 1.7) for sx in (-1, 1)] + [(sx * 4.3, -6.3, 0.8) for sx in (-1, 1)] + [(-3.4, 6.0, 1.3), (0.0, 6.4, 1.3), (3.4, 6.0, 1.3), (-4.8, 4.6, 0.6), (4.8, 4.6, 0.6)]

    def free(x, y):
        if abs(x) < 3.05 and -5.5 < y < 2.75:
            return False
        return all(math.hypot(x - u, y - v) > q for u, v, q in taken)

    for r0, r1, count, turn in ((5.05, 6.6, 18, 0.0), (3.2, 4.85, 12, TAU / 24)):
        for i in range(count):
            a0, a1 = turn + TAU * i / count + 0.025, turn + TAU * (i + 1) / count - 0.025
            am = (a0 + a1) / 2
            corners = [(math.cos(a) * q, math.sin(a) * q) for a in (a0, am, a1) for q in (r0, r1)]
            if not all(free(x, y) for x, y in corners):
                continue
            loops = [[(math.cos(a) * q, math.sin(a) * q, z) for a, q, z in ((a0, r0, -8.6), (a1, r0, -8.6), (a1, r1, -8.6), (a0, r1, -8.6))]]
            loops.append([(math.cos(a) * q, math.sin(a) * q, -8.2) for a, q in ((a0 + 0.02, r0 + 0.14), (a1 - 0.02, r0 + 0.14), (a1 - 0.02, r1 - 0.14), (a0 + 0.02, r1 - 0.14))])
            k.loft("Secondary" if i % 2 else "Hardware", FLAT, loops)
            n, t = V(math.cos(am), math.sin(am), 0), V(-math.sin(am), math.cos(am), 0)
            for q in (r0 + 0.5, r1 - 0.5):
                wide = q * (a1 - a0) * 0.62
                beam(k, "Accent" if i % 2 == 0 else "Detail", n * q - t * wide / 2 + V(0, 0, -8.15), n * q + t * wide / 2 + V(0, 0, -8.15), 0.3, 0.3, 0.3, 0.3, n, 0)


def rack(k, fine):
    """Three shells in cups in front, held by one bar that stands on two posts."""
    for x in (-3.4, 0.0, 3.4):
        y = 6.0 if x else 6.4
        pin(k, "Hardware", (x, y, -8.6), (x, y, -7.6), 1.25, 10)
        pin(k, "Accent", (x, y, -7.75), (x, y, -7.45), 1.35, 10, 0.06)
        shell(k, (x, y, -8.0), (x, y, -2.9), 1.3, "Accent", "Primary", "Primary")
    beam(k, "Detail", (-5.0, 4.6, -5.9), (5.0, 4.6, -5.9), 0.7, 0.9, 0.7, 0.9, (0, 1, 0), 0.14)
    for x in (-4.8, 4.8):
        beam(k, "Detail", (x, 4.6, -8.6), (x, 4.6, -5.6), 0.8, 0.8, 0.8, 0.8, (1, 0, 0), 0.16)
    for x, y in ((-3.4, 6.0), (0.0, 6.4), (3.4, 6.0)):
        beam(k, "Secondary", (x, 4.5, -5.9), (x, y - 0.9, -5.9), 0.9, 0.7, 0.9, 0.7, (1, 0, 0), 0.14)
        rivet(fine, (x, 4.6, -5.45), (0, 0, 1), 0.32, "Accent")


def grip(k, fine):
    foot(k, fine)
    rack(k, fine)
    treads(k, fine)
    with k.placed(TUBE), fine.placed(TUBE):
        pipe_(k, fine)
        for s in (-1, 1):
            hand(k, fine, s)
    for s in (-1, 1):
        arm(k, fine, s)


def build():
    return make("ColossusMortar3", PAINTS, MESHES, grip, (0, 0, -9.2))
