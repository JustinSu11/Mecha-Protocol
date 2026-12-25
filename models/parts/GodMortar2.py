"""Sun Bell: a golden bell of a mortar with a white rim, with twelve shells standing around it like the rays of a sun.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from parts.CataclysmMortar import bar, block, bolt, collar, drum, plate, rim, ring_of
from parts.GodMortar import ALONG_Y, around, at, beam, leaning, made, mouth_ring, seg, under
from kit.remake import *  # noqa: F403

GRADE = "God"
COLORS = ("#f4efe2", "#0e8a66", "#e2a41c", "#1b1e27", "#b9bec8")
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#0e8a66",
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
GLOW = "#ff8a1c"
PLAIN = 10700
V = Vector
# The outside of the bell along the pipe, as (y, radius).
BELL = ((-11.4, 2.9), (-9.0, 3.3), (-6.6, 3.75), (-4.4, 4.45), (-2.9, 5.15), (-1.7, 5.75))


def bell_r(y):
    for (a, r), (b, s) in zip(BELL, BELL[1:]):
        if y <= b:
            return r + (s - r) * max(0, y - a) / (b - a)
    return BELL[-1][1]


def foot(k, o):
    """A round foot with a golden sun inlaid around the breech."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.25), 6.8, 16, 0.2)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -8.95), 6.95, 16, 0.04)
    drum(k, "Primary", (0, 0, -9.05), (0, 0, -8.3), 7.4, 16, 0.2)
    drum(k, "Secondary", (0, 0, -8.4), (0, 0, -8.0), 6.5, 16, 0.12)
    drum(k, "Accent", (0, 0, -8.1), (0, 0, -7.7), 3.4, 16, 0.1)
    for i in range(12):
        a = TAU * i / 12
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        tip = 6.55 if i % 3 else 6.9
        k.loft("Accent", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((3.2, -0.6), (tip, -0.06), (tip, 0.06), (3.2, 0.6))] for z in (-8.15, -7.72)])
        b = a + TAU / 24
        v, q = V((math.cos(b), math.sin(b), 0)), V((-math.sin(b), math.cos(b), 0))
        k.loft("Accent", FLAT, [[tuple(v * d + q * e + V((0, 0, z))) for d, e in ((6.6, -0.35), (7.55, -0.42), (7.55, 0.42), (6.6, 0.35))] for z in (-8.8, -8.1)])
        bolt(o, v * 7.1 + V((0, 0, -8.1)), (0, 0, 1), 0.22, "Detail")
        for d in (3.9, 5.3):
            bolt(o, u * d + V((0, 0, -7.72)), (0, 0, 1), 0.14, "Primary")
        bolt(o, v * 5.0 + V((0, 0, -8.0)), (0, 0, 1), 0.24, "Accent")


def bell(k, o):
    with leaning(k, o):
        tube(k, "Void", [(-8.4, 0.05), (-8.4, 2.5), (-4.4, 3.7), (-1.0, 4.1), (-0.3, 4.1)], 20)
        tube(k, "Accent", [(-11.4, 2.3)] + list(BELL) + [(-1.4, 4.3), (-4.4, 3.8), (-8.6, 2.7), (-11.4, 2.3)], 20)
        mouth_ring(k, o, 6.4, 4.1, 1.9, "Primary", sides=20)
        collar(k, "Accent", -2.3, -1.75, 5.2, 6.15, 20, 0.14)
        collar(k, "Accent", -1.35, -0.7, 6.2, 6.58, 20, 0.12)
        for i in range(12):
            e, t = around(i * 30), around(i * 30 + 90)
            key = ((4.9, -0.26), (5.75, -0.55), (6.15, 0.0), (5.75, 0.55), (4.9, 0.26))
            k.loft("Accent", FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in key] for y in (-0.2, 0.2)])
        # The gold throat behind the shells: a jade band and white ribs.
        collar(k, "Secondary", -10.75, -10.05, 2.6, 3.4, 16, 0.12)
        for i in range(8):
            e, t = around(i * 45 + 22.5), around(i * 45 + 112.5)
            k.loft("Primary", FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in ((2.6, -0.34), (2.6, 0.34), (h, 0.24), (h, -0.24))] for y, h in ((-11.3, 3.6), (-9.45, 3.8))])
        # Light around the waist of the bell, under white straps.
        collar(k, "Glow", -4.1, -3.2, bell_r(-4.1) - 0.3, bell_r(-3.4) + 0.12, 20, 0.05)
        collar(k, "Primary", -3.35, -2.9, bell_r(-3.35) - 0.2, bell_r(-3.1) + 0.38, 20, 0.12)
        collar(k, "Primary", -4.55, -4.1, bell_r(-4.5) - 0.2, bell_r(-4.3) + 0.38, 20, 0.12)
        for i in range(12):
            deg = i * 30 + 15
            e = around(deg)
            path = [e * (r + 0.12) + yv(y) for y, r in ((-6.3, bell_r(-6.3)), (-4.4, 4.5), (-3.0, 5.15), (-1.8, 5.8))]
            pipe(k, "Accent", path, 0.3, 4, 1)
            for y in (-5.3, -2.35):
                bolt(o, e * (bell_r(y) + 0.38) + yv(y), e, 0.18, "Detail")
            # White tongues with a jade stone on the upper bell, seen between the rays.
            deg = i * 30
            e, t = around(deg), around(deg + 90)
            k.loft("Primary", FLAT, [[tuple(e * (bell_r(y) + d) + t * (w * s) + yv(y)) for d, s in ((-0.1, -1), (-0.1, 1), (h, 0.7), (h, -0.7))] for y, w, h in ((-6.4, 0.2, 0.3), (-5.5, 0.78, 0.45), (-4.6, 0.55, 0.45))])
            bar(k, "Secondary", e * (bell_r(-5.4) + 0.2) + yv(-5.4), e * (bell_r(-5.4) + 0.75) + yv(-5.4), 0.34, 6)
        # The magazine ring that carries the shells.
        collar(k, "Hardware", -9.5, -7.7, 3.0, 4.15, 20, 0.2)
        collar(k, "Primary", -8.95, -8.25, 3.9, 4.55, 20, 0.15)
        for i in range(24):
            bolt(o, around(i * 15 + 7.5) * 4.55 + yv(-8.6), around(i * 15 + 7.5), 0.14, "Accent")
        # The breech: a golden crown with white blocks and a jade pommel.
        drum(k, "Primary", (0, -13.9, 0), (0, -11.2, 0), 3.0, 16, 0.4)
        for y in (-13.35, -11.75):
            collar(k, "Accent", y - 0.22, y + 0.22, 2.8, 3.25, 16, 0.08)
        for i in range(8):
            seg(k, "Secondary", -13.0, -12.1, 2.9, 3.35, i * 45, 24, 0.15, 1)
            bolt(o, around(i * 45) * 3.35 + yv(-12.55), around(i * 45), 0.22, "Accent")
        drum(k, "Accent", (0, -14.6, 0), (0, -13.8, 0), 2.1, 12, 0.25)
        drum(k, "Secondary", (0, -14.95, 0), (0, -14.5, 0), 1.2, 8, 0.12)
        ring_of(o, (0, -14.6, 0), (0, -1, 0), 1.65, 8, 0.16, "Detail")


def rays(k, o):
    """Twelve shells on the magazine ring, and a short white flame between each two."""
    with leaning(k, o):
        for i in range(12):
            e, t = around(i * 30), around(i * 30 + 90)
            a, b = e * 3.9 + yv(-9.1), e * 7.75 + yv(-5.5)
            d = (b - a).normalized()
            p = lambda s: a + d * s
            bar(k, "Hardware", p(0.1), p(0.9), 0.55, 8)
            drum(k, "Accent", p(0.75), p(1.45), 1.02, 8, 0.12)
            bar(k, "Primary", p(1.35), p(3.45), 0.95, 8)
            bar(k, "Secondary", p(2.05), p(2.75), 1.04, 8)
            spun(k, "Accent", p(3.4), p(5.3), [(0, 1.02), (0.12, 0.98), (0.55, 0.68), (1, 0.08)], 8)
            bar(k, "Glow", p(3.38), p(3.66), 1.06, 8)
            side_ = d.cross(t).normalized()
            for s in (-1, 1):
                bolt(o, p(1.1) + t * s * 1.0, t * s, 0.18, "Detail")
                bolt(o, p(1.1) + side_ * s * 1.0, side_ * s, 0.18, "Detail")
            # A clamp arm from the ring up the shell.
            k.loft("Hardware", FLAT, [[tuple(p(s) + side_ * h + t * w) for h, w in ((0.85, -0.2), (0.85, 0.2), (1.2, 0.2), (1.2, -0.2))] for s in (0.7, 2.5)])
            # The flame between two shells.
            e, t = around(i * 30 + 15), around(i * 30 + 105)
            pts = [e * r + yv(y) for r, y in ((4.2, -8.6), (5.4, -7.8), (7.3, -6.7))]
            beam(k, "Primary" , pts, [1.1, 0.9, 0.1], [0.6, 0.5, 0.3], 0.12, t)
            bolt(o, e * 5.0 + yv(-7.5), yv(1) + e * -0.4, 0.2, "Accent")


def cradle(k, o):
    pivot = at(-11.0)
    top = (pivot.y, pivot.z)
    for s in (1, -1):
        outline = [(-4.6, -8.3), (3.8, -8.3), (3.0, -6.4), (top[0] + 1.5, top[1] + 0.3), (top[0] + 0.5, top[1] + 1.4), (top[0] - 1.2, top[1] + 1.0), (-3.4, -5.6)]
        plate(k, "Primary", outline, s * 5.0, s * 5.8, 0.18)
        rim(k, "Accent", outline, s * 5.0, s * 5.8, 0.5, 0.3)
        # A lit window with jade bars, and feet.
        block(k, "Hardware", s * 5.7, s * 6.05, -2.3, 1.3, -7.3, -5.7, 0.15)
        block(k, "Glow", s * 5.9, s * 6.15, -2.0, 1.0, -6.75, -6.25)
        for y in (-1.4, -0.5, 0.4):
            block(k, "Secondary", s * 5.9, s * 6.35, y - 0.16, y + 0.16, -7.15, -5.85)
        for y in (-3.4, 2.6):
            block(k, "Accent", s * 4.3, s * 6.4, y - 0.85, y + 0.85, -8.45, -7.6, 0.25)
            bolt(o, (s * 6.0, y, -7.6), (0, 0, 1), 0.24, "Detail")
        for y, z in outline:
            bolt(o, (s * 6.05, y * 0.9 + top[0] * 0.1, z * 0.86 - 0.8), (s, 0, 0), 0.18, "Detail")
        # The trunnion: pin, cap and a small golden sun.
        p = lambda x: V((s * x, top[0], top[1]))
        drum(k, "Hardware", p(2.4), p(6.2), 1.1, 12, 0.12)
        drum(k, "Accent", p(5.75), p(6.55), 1.75, 12, 0.2)
        drum(k, "Primary", p(6.45), p(6.85), 1.15, 12, 0.1)
        drum(k, "Secondary", p(6.8), p(7.1), 0.65, 8, 0.08)
        ring_of(o, p(6.55), (s, 0, 0), 1.45, 8, 0.15, "Detail")
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            d = V((0, math.cos(a), math.sin(a)))
            beam(k, "Accent", [p(6.2) + d * 1.6, p(6.2) + d * 2.45], 0.4, [0.6, 0.08], 0.05)
        # A ram that sets the elevation, from the foot to under the bell.
        a, b = V((s * 2.7, 5.6, -7.9)), at(-7.4, -4.1, s * 2.1)
        d = (b - a).normalized()
        drum(k, "Hardware", a, a.lerp(b, 0.56), 0.62, 8, 0.12)
        bar(k, "Detail", a.lerp(b, 0.5), b, 0.4, 8)
        drum(k, "Accent", a.lerp(b, 0.5), a.lerp(b, 0.6), 0.82, 8, 0.1)
        drum(k, "Primary", b - V((0.7, 0, 0)), b + V((0.7, 0, 0)), 0.68, 8, 0.1)
        drum(k, "Accent", a.lerp(b, 0.1), a.lerp(b, 0.19), 0.84, 8, 0.1)
        # The shoe stands clear over the floor ring, with the pin of the ram hidden in it.
        block(k, "Hardware", s * 1.85, s * 3.55, 4.75, 6.45, -8.45, -7.2, 0.25)
        for x in (1.85, 3.55):
            bolt(o, (s * x, a.y, a.z), (s * (1 if x > 2 else -1), 0, 0), 0.3, "Accent")
    # The back support: a white swan neck from the foot to the breech, with a gold spine.
    pts = [(0, -4.6, -8.0), (0, -6.7, -6.8), (0, -7.4, -4.6), (0, -6.6, -2.8), at(-11.4, 2.9)]
    beam(k, "Primary", pts, [3.0, 2.3, 1.9, 1.7, 1.5], [1.5, 1.2, 1.1, 1.0, 1.0], 0.3)
    spine = [V(p) + V((0, -0.62, 0.1)) for p in pts[1:4]]
    beam(k, "Accent", spine, 0.8, 0.45, 0.12)
    for j in (1, 2, 3):
        a, b, c = V(pts[j - 1]), V(pts[j]), V(pts[j + 1])
        d = (c - a).normalized()
        beam(k, "Hardware", [b - d * 0.28, b + d * 0.28], [3.0, 3.0, 2.3, 2.1][j], [1.7, 1.45, 1.4, 1.3][j], 0.2)
        for x in (-1, 1):
            bolt(o, b + V((x * [1.5, 1.5, 1.15, 1.05][j], 0, 0)), (x, 0, 0), 0.24, "Accent")
    drum(k, "Accent", (-2.0, -4.7, -7.9), (2.0, -4.7, -7.9), 0.7, 10, 0.1)
    drum(k, "Hardware", (-1.3, *at(-11.4, 2.9).yz), (1.3, *at(-11.4, 2.9).yz), 0.8, 10, 0.1)
    # The saddle under the breech.
    drum(k, "Hardware", (0, -1.4, -8.0), at(-13.6, -1.8), 1.3, 12, 0.2)


def build():
    b, k, o = made("GodMortar2", PAINTS)
    foot(k, o)
    under(k, o, "Primary", "Secondary")
    bell(k, o)
    rays(k, o)
    cradle(k, o)
    return b
