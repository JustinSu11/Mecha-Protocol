"""Belfry: a fat siege mortar in slab sleeves between four thin steel towers that hold two rows of shells, propped on two shock absorbers.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from parts.SiegeMortar import *  # noqa: F403
from parts.SiegeMortar import T, collar, disc, foot, mouth, web

GRADE = "Siege"
PLAIN = 9500

RACK = 5.0  # how far out from the middle each row of shells stands


def bar(k, ch, x, y0, y1, z0, z1, c=0.2, b=0.1):
    """A block in the flat pipe, from x - to x + along its width."""
    k.slab(ch, frame((x[0], 0, 0), (0, 1, 0), (0, 0, 1)), box(y0, z0, y1, z1, c), x[1] - x[0], b)


def shell(k, x, z):
    """A fat shell that stands in its row, nose to the mouth: a dark tail, a steel case, an oxblood band and a blunt nose."""
    rod(k, "Hardware", (x, -13.9, z), (x, -13.0, z), [(0, 0.85), (1, 1.0)], 7)
    rod(k, "Detail", (x, -13.05, z), (x, -9.6, z), [(0, 0.98), (1, 0.98)], 7)
    rod(k, "Accent", (x, -11.0, z), (x, -10.1, z), [(0, 1.08), (1, 1.08)], 7)
    rod(k, "Secondary", (x, -9.65, z), (x, -6.5, z), [(0, 1.05), (0.25, 1.0), (0.7, 0.66), (1, 0.18)], 7)


def tube(k):
    mouth(k)
    for i in range(8):
        n = E(45 * i + 15)
        rivet(k, n * 3.25 + V(0, -0.02, 0), (0, 1, 0), 0.26)
    for d in (45, 135, 225, 315):
        n = E(d)
        plate(k, "Primary", n * 3.68 + V(0, -1.0, 0), Y, n.cross(Vector(Y)), n,
              [(-0.75, -0.7), (-0.25, -0.42), (0.25, -0.42), (0.75, -0.7), (0.75, 0.7), (0.25, 0.42), (-0.25, 0.42), (-0.75, 0.7)], 0.45, 0.08)
        rivet(k, n * 4.1 + V(0, -1.0, 0), n, 0.3, "Detail")
    rod(k, "Hardware", (0, -14.4, 0), (0, -6.0, 0), [(0, 2.9), (1, 2.9)], 12)
    ring(k, "Hardware", -6.4, -2.3, 2.95, 2.6, 12, 0.08)
    for y0, y1 in ((-4.6, -3.9), (-3.5, -2.8)):
        ring(k, "Detail", y0, y1, 3.35, 2.8, 12, 0.14)
    for d in (90, 210, 330):
        web(k, "Secondary", -5.6, -2.45, 2.9, d, 0.6, 0.72)
    # two thick slab sleeves with stepped collars
    for y0, y1 in ((-14.4, -10.4), (-9.4, -5.8)):
        ring(k, "Primary", y0, y1, 3.45, 2.8, 12, 0.18)
        for y in (y0, y1):
            ring(k, "Secondary", y - 0.42, y + 0.42, 3.8, 2.9, 12, 0.18)
            for d in (90, 210, 330):
                n = E(d)
                rivet(k, n * 3.66 + V(0, y, 0), n, 0.34)
        for d in (90, 270):
            n = E(d)
            t = n.cross(Vector(Y))
            at = n * 3.25 + V(0, (y0 + y1) / 2, 0)
            h = (y1 - y0) / 2 - 0.55
            plate(k, "Secondary", at, Y, t, n, box(-h, -1.3, h, 1.3, 0.35), 0.5, 0.14)
            plate(k, "Primary", at + n * 0.48, Y, t, n, box(-h + 0.45, -0.7, h - 0.45, 0.7, 0.25), 0.3, 0.1)
            for u in (-h + 0.4, h - 0.4):
                rivet(k, at + n * 0.5 + V(0, u, 0) + t * 0.95, n, 0.28)
                rivet(k, at + n * 0.5 + V(0, u, 0) - t * 0.95, n, 0.28)
    ring(k, "Accent", -10.0, -9.75, 3.55, 2.8, 12, 0.06)
    # the breech
    ring(k, "Secondary", -15.3, -14.7, 3.3, 1.0, 12, 0.2)
    ring(k, "Hardware", -15.65, -15.25, 2.4, 1.0, 12, 0.06)
    ring(k, "Primary", -16.0, -15.6, 2.1, 0.6, 12, 0.14)
    pin(k, "Detail", (0, -16.4, 0), (0, -15.9, 0), 0.9, 8)
    for i in range(6):
        rivet(k, E(60 * i) * 2.65 + V(0, -15.3, 0), (0, -1, 0), 0.34)


def racks(k):
    lo, hi = -2.9, 4.7
    for s in (-1, 1):
        x = s * RACK
        for z in (lo, hi):
            rod(k, "Detail", (x, -15.6, z), (x, -5.4, z), [(0, 0.42), (1, 0.42)], 6)
            for y in (-14.9, -12.6, -8.6):
                pin(k, "Primary", (x, y - 0.35, z), (x, y + 0.35, z), 0.68, 6)
            for y in (-12.6, -8.6):
                pin(k, "Hardware", (x + s * 0.3, y, z), (x + s * 1.05, y, z), 0.42, 6, 0.08)
            pin(k, "Secondary", (x, -5.9, z), (x, -5.2, z), 0.75, 8)
            rivet(k, (x, -5.25, z), (0, 1, 0), 0.55)
        for z in (-1.3, 0.9, 3.1):
            shell(k, x, z)
        # clamp beams outside the shells, a tooth between each two, and the floor that the shells stand on
        out = sorted((s * 5.95, s * 6.55))
        for y in (-12.6, -8.6):
            bar(k, "Secondary", out, y - 0.55, y + 0.55, lo - 0.3, hi + 0.3, 0.3)
            for z in (-2.35, 0.9, 4.15):
                rivet(k, (s * 6.52, y, z), (s, 0, 0), 0.36)
            for z in (-0.2, 2.0):
                bar(k, "Primary", sorted((s * 4.2, s * 6.0)), y - 0.35, y + 0.35, z - 0.22, z + 0.22, 0.08, 0.05)
            # the arm that holds the row on the sleeve of the pipe
            for z in (-0.2, 2.0):
                bar(k, "Primary", sorted((s * 2.8, s * 4.4)), y - 0.45, y + 0.45, z - 0.4, z + 0.4, 0.15)
        bar(k, "Primary", sorted((s * 3.9, s * 6.35)), -14.75, -13.95, lo - 0.45, hi + 0.45, 0.25, 0.14)
    # the yoke over the back that joins the two rows
    bar(k, "Primary", (-RACK, RACK), -6.9, -6.0, hi - 0.45, hi + 0.45, 0.2)
    for x in (-2.4, 0, 2.4):
        bar(k, "Secondary", (x - 0.45, x + 0.45), -7.05, -5.85, hi - 0.6, hi + 0.62, 0.2)
        rivet(k, (x, -6.45, hi + 0.6), (0, 0, 1), 0.36)
    bar(k, "Hardware", (-0.6, 0.6), -6.85, -6.05, 2.7, hi - 0.3, 0.1)


def build():
    b = Remake("SiegeMortar2", (16, 20, 20), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)
    foot(k)
    with k.placed(TUBE):
        tube(k)
        racks(k)

    # ---- the stands of the four towers on the deck
    for s in (-1, 1):
        for z, at in ((-2.9, (s * 4.9, 0.7, -8.1)), (4.7, (s * 4.7, -4.9, -8.1))):
            top = T(s * RACK, -15.2, z)
            pin(k, "Secondary", (at[0], at[1], -8.3), (at[0], at[1], -7.3), 1.15, 8)
            rod(k, "Hardware", at, top, [(0, 0.8), (1, 0.62)], 8)
            pin(k, "Primary", top + V(-0.75, 0, 0), top + V(0.75, 0, 0), 0.75, 8)
            mid = V(*at).lerp(top, 0.5)
            if (top - V(*at)).length > 2:
                pin(k, "Secondary", mid + V(0, 0, -0.4), mid + V(0, 0, 0.4), 0.95, 8)
        # a cross brace between the two stands of a row
        a, c = V(s * 4.9, 0.7, -7.4), T(s * RACK, -15.0, 4.7)
        rod(k, "Primary", a, c, [(0, 0.4), (1, 0.4)], 6)
        mid = a.lerp(c, 0.5)
        pin(k, "Accent", mid + V(-0.6, 0, 0), mid + V(0.6, 0, 0), 0.7, 6)

        # ---- the front legs: fat shock absorbers from a pad on the deck up to a lug on the pipe
        base, top = V(s * 4.2, 6.0, -7.5), T(s * 2.7, -8.9, -3.9)
        ram(k, base, top, 0.9)
        collar(k, base, top, 0.9)
        pin(k, "Primary", (s * 4.2, 6.0, -8.3), (s * 4.2, 6.0, -7.4), 1.45, 8)
        for dx in (-1, 1):
            rivet(k, (s * 4.2 + dx * 0.95, 6.0, -7.42), (0, 0, 1), 0.34)
        rod(k, "Primary", T(s * 2.2, -8.9, -2.5), top, [(0, 1.0), (1, 0.85)], 8)

    # ---- two keyed hatch slabs on the open deck in front, and one behind
    for deg in (38, 142, 270):
        a = math.radians(deg)
        n = V(math.cos(a), math.sin(a), 0)
        t = V(-n.y, n.x, 0)
        f = frame(n * 4.5 + V(0, 0, -7.85), n, t)
        k.slab("Primary", f, box(-1.35, -1.15, 1.35, 1.15, 0.45), 0.45, 0.14)
        k.slab("Accent", frame(n * 4.5 + V(0, 0, -7.45), n, t), box(-0.3, -1.3, 0.3, 1.3, 0.08), 0.25, 0.06)
        for u in (-0.85, 0.85):
            rivet(k, n * (4.5 + u) + V(0, 0, -7.42), (0, 0, 1), 0.34)

    # ---- the recoil block under the breech
    for z0, z1, w, y0, y1, ch in ((-8.0, -7.0, 3.4, -4.6, 2.2, "Secondary"), (-7.1, -6.2, 2.8, -4.0, 1.4, "Hardware"), (-6.3, -4.9, 2.4, -3.4, 0.6, "Primary")):
        k.slab(ch, frame((-w, 0, 0), (0, 1, 0), (0, 0, 1)), box(y0, z0, y1, z1, 0.25), w * 2, 0.14)
        for s in (-1, 1):
            rivet(k, (s * w, y0 + 1.3, (z0 + z1) / 2), (s, 0, 0), 0.34)
            rivet(k, (s * w, y1 - 1.3, (z0 + z1) / 2), (s, 0, 0), 0.34)
    k.slab("Primary", frame((0, 4.2, -7.85), (1, 0, 0), (0, 1, 0)), box(-2.0, -1.2, 2.0, 1.2, 0.5), 0.45, 0.14)
    for x in (-0.8, 0.0, 0.8):
        pin(k, "Detail", (x, 3.5, -7.4), (x, 4.9, -7.4), 0.24, 6, 0.06)
    for x in (-1.55, 1.55):
        rivet(k, (x, 4.2, -7.42), (0, 0, 1), 0.34)
    return b
