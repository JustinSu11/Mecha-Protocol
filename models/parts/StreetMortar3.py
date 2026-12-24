"""Curb Jumper: a garage-built mortar with a polished pipe and a striped cobalt bell mouth between two tall coil-overs, shells up front.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V, twin
from parts.StreetMortar import FLOOR, MESHES, M, PAINTS, Rig, S, ev

GRADE = "Street"
PLAIN = 9000
BORE = 2.45


def build():
    g = Rig("StreetMortar3")
    p = g.p
    g.foot()

    with p.placed(M):
        # ---------------- the pipe: cobalt breech, polished middle that turns gold and violet, a cobalt bell
        g.ring("Hardware", -14.0, -2.6, 2.0, 2.45, c=0.02, sides=14)
        g.rod("Hardware", (0, -14.9, 0), (0, -13.78, 0), [(0, 1.8), (0.4, 2.7), (1, 2.75)], 14)
        low = [(-13.8, 3.0), (-13.3, 3.3), (-10.4, 3.3), (-9.9, 3.0)]
        tube(p, "Primary", [(-13.8, 2.4)] + low + [(-9.9, 2.4)], 16)
        for mid in (270, 180, 0, 90):
            twin(p, low, mid, 0.0, y0=-13.3, y1=-10.4, w=13)
        g.vband(-9.5, 2.9, at=210)
        g.ring("Detail", -9.1, -3.9, 2.4, 2.9, c=0.1, sides=14)
        for y0, y1, ch in ((-6.3, -5.5, "Copper"), (-5.5, -4.9, "Foam")):
            g.ring(ch, y0, y1, 2.6, 2.98, c=0.02, sides=14)
        g.vband(-8.0, 2.85, at=150)
        g.vband(-3.8, 2.9, at=180)
        # the bell: outside and inside of one wall
        bell = [(-3.4, 3.0), (-2.4, 3.1), (-1.4, 3.35), (-0.55, 3.65)]
        tube(p, "Primary", [(-3.4, 2.3)] + bell + [(-0.55, 2.55)], 18)
        for mid in (270, 180, 0, 90):
            twin(p, bell, mid, 0.0, y0=-3.3, y1=-0.6, w=11)
        g.ring("Detail", -0.6, 0.05, BORE, 3.85, c=0.22, sides=18)
        for d in (20, 160, 200, 340):
            g.bolt(ev(d) * 3.2 + V(0, 0.02, 0), (0, 1, 0), 0.25)
        g.ring("Hardware", -6.4, -0.15, BORE - 0.16, BORE + 0.06, c=0.02, sides=18)
        g.rod("Hardware", (0, -6.8, 0), (0, -6.2, 0), [(0, BORE + 0.02), (1, BORE + 0.02)], 18)
        for y, angles in ((-12.6, (232, 308, 50, 130)), (-11.1, (232, 308))):
            for d in angles:
                g.bolt(ev(d) * 3.27 + V(0, y, 0), ev(d), 0.3)

    # ---------------- the two tall coil-overs and the chrome cross tube they push against
    high = S(4.5)
    for s in (1, -1):
        foot = V(s * 5.6, 0.3, FLOOR + 0.9)
        eye = V(s * 5.3, high.y, high.z)
        g.coilover(foot, eye, 1.35, turns=6, sides=5, per=6)
        g.block("Hardware", frame((s * 5.6, 0.3, FLOOR - 0.1), (0, 1, 0), (-1, 0, 0)), 3.4, 2.4, 1.0)
        for y in (-0.9, 1.5):
            g.bolt((s * 6.2, y, FLOOR + 0.9), (0, 0, 1), 0.34)
        g.boss(s * 6.0, s * 7.5, high.y, high.z, 1.2)
    for s in (1, -1):
        g.rod("Detail", (s * 3.0, high.y, high.z), (s * 5.6, high.y, high.z), [(0, 0.75), (1, 0.75)], 10)  # the bore stays open
        g.rod("Hardware", (s * 2.6, high.y, high.z), (s * 3.9, high.y, high.z), [(0, 1.35), (1, 1.35)], 12)
        g.rod("Gold", (s * 3.9, high.y, high.z), (s * 4.35, high.y, high.z), [(0, 1.05), (1, 1.05)], 10)
    with p.placed(M):
        g.ring("Hardware", -5.4, -4.35, 2.85, 3.3, c=0.1)  # clear of the V-band above it

    # ---------------- the cobalt wedge the breech sits on: drilled, striped, vented at the back
    side = [(-6.6, FLOOR - 0.1), (2.0, FLOOR - 0.1), (0.6, -6.2), (-3.0, -4.6), (-5.6, -6.0)]
    g.slab("Primary", frame((-3.3, 0, 0), (0, 1, 0), (0, 0, 1)), side, 6.6, 0.1)
    for s in (1, -1):
        f = frame((s * 3.3, 0, 0), (0, s, 0), (0, 0, 1))
        g.holes(f, [(y * s, z) for y, z in ((-4.5, -6.9), (-1.9, -6.8))], 0.62, 0.02)
        g.stripe(f, -5.6 * s, -2.9 * s, -6.2, -5.0, 0.02, 0.34, 0.24)
        g.block("Gold", frame((s * 3.6, -2.2, FLOOR - 0.1), (0, 1, 0), (-1, 0, 0)), 9.2, 1.0, 0.45)
        for y in (-6.0, 1.6):
            g.bolt((s * 3.6, y, FLOOR + 0.35), (0, 0, 1), 0.32)
    g.vent(frame((0, -6.1, -7.3), (1, 0, 0), (0, 0.359, 0.933)), 5.2, 2.3, 2, "Primary")

    slope = frame((0, -4.3, -5.3), (1, 0, 0), (0, 0.88, 0.47))
    g.stripe(slope, 0, 0, -1.3, 1.3, 0.0, 0.6, 0.4)
    for x in (-2.6, 2.6):
        for v in (-0.9, 0.9):
            g.bolt(slope @ V(x, v, 0), (0, -0.47, 0.88), 0.34)

    # ---------------- four shells standing up front in a rack
    g.block("Primary", frame((0, 6.0, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 9.8, 2.7, 0.8, 0.7)
    for x in (-3.6, -1.2, 1.2, 3.6):
        g.shell((x, 6.2, FLOOR + 0.6), (x, 6.2, FLOOR + 6.0), 1.05)
        g.rod("Detail", (x, 6.2, FLOOR + 2.55), (x, 6.2, FLOOR + 2.95), [(0, 1.2), (1, 1.2)], 10)
    # the retaining bar behind them, on two posts with capped ends
    g.rod("Detail", (-5.3, 4.95, FLOOR + 2.75), (5.3, 4.95, FLOOR + 2.75), [(0, 0.42), (1, 0.42)], 8)
    for x in (-5.0, 5.0):
        g.rod("Hardware", (x, 4.95, FLOOR - 0.1), (x, 4.95, FLOOR + 2.9), [(0, 0.55), (1, 0.46)], 6)
        g.rod("Red", (x - 0.4, 4.95, FLOOR + 2.75), (x + 0.4, 4.95, FLOOR + 2.75), [(0, 0.7), (1, 0.7)], 8)

    # ---------------- two polished side pipes from the breech to heat-tinted tips at the back, and two hoses
    for s in (1, -1):
        g.pipe([S(12.4, s * 3.0, 1.4), S(13.0, s * 4.6, 2.4), V(s * 4.4, -5.0, -5.4), V(s * 4.6, -6.6, -6.6)], 0.62, 1.6, 3.0)
        g.rod("Gold", (s * 4.45, -5.6, FLOOR - 0.1), (s * 4.45, -5.3, -5.7), [(0, 0.48), (1, 0.4)], 6)
        g.hose([V(s * 3.2, 0.6, -5.9), V(s * 4.3, 1.4, -5.8), V(s * 4.2, 2.9, -7.0), V(s * 3.7, 3.5, -8.3)], 0.34)
    return g.b
