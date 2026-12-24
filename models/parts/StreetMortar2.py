"""Rooftop Drum: a garage-built mortar with a finned white pipe on four polished legs, a cobalt revolver drum of six shells behind it.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V, twin
from parts.StreetMortar import FLOOR, HOLE, MESHES, M, PAINTS, Rig, S, ev

GRADE = "Street"
PLAIN = 9000
DZ = 6.35  # how far behind the pipe the drum's axle is
FRONT_EAR, BACK_EAR = 215, 180  # the angles of the left legs' ears on the collar; the right ones mirror them


def strut(g, low, top, r=0.6):
    """A polished leg: a bolted pad, clamps along it, a red adjuster and a clevis on top."""
    low, top = Vector(low), Vector(top)
    d = (top - low).normalized()
    long = (top - low).length
    g.rod("Detail", low, top, [(0, r), (1, r)], 9)
    g.rod("Hardware", low, low + d * long * 0.3, [(0, r * 1.25), (1, r * 1.25)], 9)
    g.rod("Red", low + d * long * 0.3, low + d * (long * 0.3 + 0.55), [(0, r * 1.6), (1, r * 1.6)], 10)
    for k in (0.56, 0.8):
        g.rod("Gold", low + d * long * k, low + d * (long * k + 0.55), [(0, r * 1.4), (1, r * 1.4)], 9)
    g.rod("Hardware", top - d * 0.9, top + d * 0.2, [(0, r * 1.3), (1, r * 1.3)], 8)
    g.block("Hardware", frame((low.x, low.y, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 2.2, 2.2, 0.7, 0.6)
    for s in (1, -1):
        g.bolt((low.x + s * 0.7, low.y + s * 0.7, FLOOR + 0.6), (0, 0, 1), 0.3)


def build():
    g = Rig("StreetMortar2")
    p = g.p
    g.foot()

    with p.placed(M):
        # ---------------- the pipe: a cobalt shroud below, three fat white cooling fins above
        g.ring("Hardware", -15.6, -1.8, HOLE, 2.5, c=0.02, sides=14)
        g.rod("Hardware", (0, -16.4, 0), (0, -15.2, 0), [(0, 1.8), (0.4, 2.85), (1, 2.9)], 14)
        g.ring("Detail", -15.4, -14.6, 2.45, 3.25)
        shroud = [(-14.6, 2.85), (-14.1, 3.1), (-9.0, 3.1), (-8.5, 2.85)]
        tube(p, "Primary", [(-14.6, 2.4)] + shroud + [(-8.5, 2.4)], 16)
        for mid in (270, 180, 0):
            twin(p, shroud, mid, 0.0, y0=-14.1, y1=-10.4, w=12)
        for y in (-13.0, -10.8):
            for d in (232, 308):
                g.bolt(ev(d) * 3.06 + V(0, y, 0), ev(d), 0.3)
        # a louvred cover on each side of the back, toward the drum
        for d in (45, 135):
            out = ev(d)
            g.vent(frame(out * 2.92 + V(0, -12.3, 0), V(out.z, 0, -out.x), (0, 1, 0)), 2.3, 3.0, 2, "Primary")
        # ---------------- the leg collar below the fins: a black band with a steel ear and a bolt for each leg
        g.ring("Hardware", -10.15, -8.75, 2.85, 3.45, c=0.2, sides=16)
        for d in (FRONT_EAR, 540 - FRONT_EAR, BACK_EAR, 180 - BACK_EAR):
            out = ev(d)
            f = frame(out * 3.2 + V(0, -9.45, 0), out, (0, 1, 0))
            n = f.to_3x3() @ V(0, 0, 1)
            g.slab("Gold", f @ Matrix.Translation((0, 0, -0.4)), [(0, -0.75), (1.0, -0.65), (1.45, -0.25), (1.45, 0.25), (1.0, 0.65), (0, 0.75)], 0.8)
            # the leg's bolt goes through its head and shows on both sides
            at = out * 4.35 + V(0, -9.45, 0)
            g.rod("Detail", at - n * 1.12, at + n * 1.12, [(0, 0.34), (0.12, 0.46), (0.88, 0.46), (1, 0.34)], 6)
        for y in (-6.3, -4.75, -3.2):
            g.ring("Ivory", y - 0.45, y + 0.45, 2.4, 3.42, c=0.22, sides=16)
        g.vband(-2.2, 2.85, at=145)
        g.mouth()
        for d in (150, 330):
            g.bolt(ev(d) * 2.72, (0, 1, 0), 0.22)

        # ---------------- the drum: six shells between two drilled cobalt plates with the twin stripe
        y0, y1 = -13.6, -6.8
        for a, b, out in ((y0, y0 + 1.0, -1), (y1 - 1.0, y1, 1)):
            g.ring("Primary", a, b, 0.6, 3.6, 0, DZ, c=0.25, sides=18)
            face = b if out > 0 else a
            for i in range(6):
                t = math.radians(60 * i + 30)
                if out > 0:  # between the collars of the shells there is only room for a bolt
                    g.bolt((math.cos(t) * 3.05, face, DZ + math.sin(t) * 3.05), (0, 1, 0), 0.34)
                    continue
                at = V(math.cos(t) * 2.75, face, DZ + math.sin(t) * 2.75)
                g.rod("Detail", at - V(0, out * 0.1, 0), at + V(0, out * 0.16, 0), [(0, 0.66), (1, 0.55)], 8)
                g.rod("Hardware", at, at + V(0, out * 0.3, 0), [(0, 0.4), (1, 0.36)], 8)
            g.ring("Ivory", a + 0.3, a + 0.7, 3.45, 3.72, 0, DZ, c=0.02, sides=18)
        for i in range(6):
            t = math.radians(60 * i)
            x, z = math.cos(t) * 2.3, DZ + math.sin(t) * 2.3
            g.shell((x, y0 + 0.2, z), (x, y1 + 1.7, z), 1.0)
            g.ring("Detail", y1 - 0.1, y1 + 0.3, 0.9, 1.12, x, z, c=0.02, sides=10)
        g.rod("Hardware", (0, y0 - 0.5, DZ), (0, y1 + 0.3, DZ), [(0, 1.1), (1, 1.1)], 10)
        g.rod("Detail", (0, y1, DZ), (0, y1 + 1.1, DZ), [(0, 1.25), (0.5, 1.25), (1, 0.9)], 6)
        g.rod("Red", (0, y1 + 1.0, DZ), (0, y1 + 1.6, DZ), [(0, 0.55), (1, 0.48)], 6)
        # the ratchet wheel that turns it, behind the drum
        pts = []
        for i in range(24):
            t = TAU * i / 24
            r = 2.2 if i % 2 == 0 else 1.65
            pts.append((math.cos(t) * r, math.sin(t) * r))
        g.slab("Detail", frame((0, y0 - 0.1, DZ), (1, 0, 0), (0, 0, 1)), pts, 0.55)
        g.rod("Hardware", (0, y0 - 0.55, DZ), (0, y0 - 1.0, DZ), [(0, 1.1), (1, 0.9)], 8)
        for i in range(4):
            t = TAU * i / 4 + 0.6
            g.bolt((math.cos(t) * 1.45, y0 - 0.65, DZ + math.sin(t) * 1.45), (0, -1, 0), 0.26)
        # the yoke that carries the axle: two dark arms from clamps on the pipe
        for y in (y0 - 0.45, y1 + 0.55):
            g.slab("Hardware", frame((0, y + 0.35, 0), (1, 0, 0), (0, 0, 1)), [(-1.5, 1.8), (1.5, 1.8), (0.75, DZ + 0.2), (-0.75, DZ + 0.2)], 0.7)
            for x in (-0.7, 0.7):
                g.bolt((x, y - 0.35, 3.2), (0, -1, 0), 0.3)

    # ---------------- four polished legs
    for s, front, back in ((1, 540 - FRONT_EAR, 180 - BACK_EAR), (-1, FRONT_EAR, BACK_EAR)):
        for low, d in (((s * 5.6, 5.0, FLOOR), front), ((s * 5.7, -3.6, FLOOR), back)):
            strut(g, low, S(9.45, ev(d).x * 4.35, ev(d).z * 4.35))
    with p.placed(M):
        for y in (-10.0, -6.4):
            for s in (1, -1):
                g.block("Hardware", frame((s * 2.7, y, -0.5), (0, 1, 0), (0, 0, 1)) if s > 0 else frame((s * 2.7, y, -0.5), (0, -1, 0), (0, 0, 1)), 1.6, 2.0, 0.6)

    # ---------------- two headers from the breech, down to heat-tinted tips on the foot
    for s in (1, -1):
        g.pipe([S(13.6, s * 2.6, -1.2), S(14.4, s * 3.7, -2.4), V(s * 3.3, 0.6, -6.6), V(s * 2.5, 2.6, -7.3)], 0.55, 1.6, 2.4)
        g.rod("Gold", (s * 2.6, 2.4, FLOOR - 0.1), (s * 2.55, 2.55, -7.3), [(0, 0.55), (1, 0.45)], 6)

    # ---------------- the crank box on the foot, with its louvres and a hose to the drum
    g.block("Hardware", frame((0, -5.3, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 4.4, 2.6, 2.0)
    g.vent(frame((0, -5.3, FLOOR + 1.85), (1, 0, 0), (0, 1, 0)), 4.6, 2.9, 3)
    g.hose([V(1.6, -5.9, -6.4), V(2.8, -7.4, -5.0), S(14.6, 2.2, 3.4), S(14.4, 0.9, 5.4)], 0.34)
    g.hose([V(-1.6, -5.9, -6.4), V(-2.8, -7.0, -5.6), S(15.6, -2.2, 1.6), S(15.4, -1.7, -0.2)], 0.34)
    return g.b
