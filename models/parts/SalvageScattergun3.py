"""Duck Bill: a pump gun with a flat mouth that spreads to both sides like a duck bill, bolted on with six studs.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, number, ratchet, strap
from parts.SalvageScattergun import MESHES, PAINTS, adapter, bearings, bolt, collar, cross, lathe, plate, prism, rect, shell, side, yoke

GRADE = "Salvage"
PLAIN = 9000
MUZZLE = (0, 11.9, 1.7)
Z, TZ = 1.7, -0.9


def flat(w, lo, hi, y, c):
    return [(x, y, z) for x, z in ((-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c))]


def mouth(q, ch, steps, wall=0.35, c=0.4):
    """A flat open duct that spreads: (y, half width, half height) along the gun."""
    out = [flat(w, Z - h, Z + h, y, c) for y, w, h in steps]
    inn = [flat(w - wall, Z - h + wall, Z + h - wall, y, c * 0.7) for y, w, h in steps]
    q.loft(ch, FLAT, out, False)
    bm = q.mesh[ch]
    lip = [[bm.verts.new(p) for p in ring] for ring in (out[-1], inn[-1])]
    for i in range(8):
        bm.faces.new((lip[0][i], lip[0][(i + 1) % 8], lip[1][(i + 1) % 8], lip[1][i]))
    # the inside is soot black
    q.loft("Hardware", FLAT, inn[::-1], False)
    q.loft("Hardware", FLAT, [flat(steps[0][1] - wall, Z - steps[0][2] + wall, Z + steps[0][2] - wall, y, c * 0.7) for y in (steps[0][0], steps[0][0] + 0.1)])


def build():
    b = Remake("SalvageScattergun3", (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)

    # ---- the barrel and the duck bill
    lathe(k, "Hardware", 0, Z, [(-2.2, 1.15), (8.75, 1.15)], 12)
    collar(k, "Ivory", 0, Z, -2.2, -1.5, 1.45, 12)
    mouth(k, "Primary", [(8.3, 1.6, 1.5), (9.3, 2.2, 1.35), (11.95, 3.9, 1.15)])
    cross(k, "Ivory", 7.9, 8.6, box(-1.85, Z - 1.75, 1.85, Z + 1.75, 0.6))
    for s in (1, -1):
        bolt(k, (s * 1.85, 8.25, Z), (s, 0, 0), 0.3, "Copper")
        # a steel strip down each edge of the bill
        k.bent("Ivory", [(s * 1.75, 8.4, Z), (s * 2.3, 9.35, Z), (s * 3.95, 11.9, Z)], [0.9, 0.9, 1.0], 0.4, (0, 0, 1))
    # six studs through the bill, three above and three below, on a welded steel saddle
    for n in (1, -1):
        for x, y in ((-2.1, 10.7), (0.0, 10.2), (2.1, 10.7)):
            zz = Z + n * (1.2 + (11.95 - y) * 0.076)
            spun(k, "Ivory", (x, y, zz - n * 0.2), (x, y, zz + n * 0.22), [(0, 0.62), (1, 0.55)], 10)
            spun(k, "Accent", (x, y, zz + n * 0.15), (x, y, zz + n * 0.55), [(0, 0.42), (1, 0.36)], 6)
            spun(k, "Detail", (x, y, zz + n * 0.5), (x, y, zz + n * 0.82), [(0, 0.2), (1, 0.16)], 6)
        # a steel lip along the mouth and two pressed ribs that spread with the bill
        k.bent("Ivory", [(-3.85, 11.74, Z + n * 1.17), (3.85, 11.74, Z + n * 1.17)], [0.55, 0.55], 0.3, (0, 1, 0))
        for x in (-3.0, -1.8, -0.6, 0.6, 1.8, 3.0):
            bolt(k, (x, 11.65, Z + n * 1.3), (0, 0, n), 0.2)
        for x in (-1.0, 1.0):
            k.bent("Hardware", [(x * 0.8, 8.6, Z + n * 1.52), (x * 1.0, 9.35, Z + n * 1.38), (x * 1.35, 11.4, Z + n * 1.2)], [0.35, 0.35, 0.45], 0.26, (1, 0, 0))
        k.bent("Accent", [(0, 8.5, Z + n * 1.55), (0, 9.4, Z + n * 1.45)], [1.5, 1.2], 0.3, (1, 0, 0))

    # ---- pierced heat shield off a trench gun, over the barrel
    arc_ = [math.radians(a) for a in range(0, 181, 30)]
    out = [(math.cos(a) * 1.6, math.sin(a) * 1.6) for a in arc_] + [(math.cos(a) * 1.3, math.sin(a) * 1.3) for a in reversed(arc_)]
    k.loft("Secondary", FLAT, [[(x, y, Z + u) for x, u in out] for y in (2.15, 6.3)])
    for a, ys in ((45, (3.2, 4.3, 5.4)), (135, (3.2, 4.3, 5.4)), (90, (3.75, 4.85))):
        d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
        for y in ys:
            spun(k, "Hardware", V(0, y, Z) + d * 1.4, V(0, y, Z) + d * 1.62, [(0, 0.36), (1, 0.36)], 8)
    for y in (2.55, 6.05):
        collar(k, "Ivory", 0, Z, y - 0.22, y + 0.22, 1.72, 12, 0.06)

    # ---- tube magazine, its cap and the clamp that holds it to the barrel
    lathe(k, "Hardware", 0, TZ, [(-2.2, 0.95), (7.8, 0.95)], 10)
    collar(k, "Primary", 0, TZ, 7.6, 8.3, 1.2, 10)
    collar(k, "Ivory", 0, TZ, 8.2, 8.8, 0.75, 6)
    cross(k, "Secondary", 6.4, 7.3, [(-1.1, TZ - 1.25), (1.1, TZ - 1.25), (1.5, TZ - 0.4), (0.9, 0.3), (1.65, Z - 0.5), (1.65, Z + 0.7), (0.8, Z + 1.6), (-0.8, Z + 1.6), (-1.65, Z + 0.7), (-1.65, Z - 0.5), (-0.9, 0.3), (-1.5, TZ - 0.4)])
    for s in (1, -1):
        for zz in (TZ - 0.3, Z):
            bolt(k, (s * 1.6, 6.85, zz), (s, 0, 0), 0.26)
    # ---- the pump: a ribbed grip off another gun, and two bars back into the receiver
    ribs = lambda w, lo, hi, y: flat(w, lo, hi, y, 0.55)
    rings = []
    for i in range(5):
        a = 2.3 + i * 0.75
        rings += [ribs(1.9, TZ - 1.65, TZ + 1.15, a), ribs(1.9, TZ - 1.65, TZ + 1.15, a + 0.45), ribs(1.5, TZ - 1.3, TZ + 0.95, a + 0.5), ribs(1.5, TZ - 1.3, TZ + 0.95, a + 0.7)]
    k.loft("Accent", FLAT, rings[:-2])
    for y in (2.05, 5.75):
        cross(k, "Ivory", y, y + 0.35, box(-2.0, TZ - 1.75, 2.0, TZ + 1.25, 0.6))
    for s in (1, -1):
        prism(k, "Ivory", *sorted((s * 1.3, s * 1.75)), [(-2.3, TZ + 0.45), (2.2, TZ + 0.45), (2.2, TZ + 1.0), (-2.3, TZ + 1.0)], 0.08)
    prism(k, "Hardware", -0.5, 0.5, [(2.6, TZ - 2.0), (5.4, TZ - 2.0), (5.7, TZ - 1.5), (2.3, TZ - 1.5)], 0.14)

    # ---- receiver: a dark core between flat white cheeks
    prism(k, "Hardware", -1.85, 1.85, [(-11.3, -1.9), (-10.2, -2.6), (-3.4, -2.6), (-2.1, -1.9), (-2.1, 2.9), (-3.4, 3.35), (-9.4, 3.2), (-11.6, 1.4)], 0.35)
    for s, num in ((1, "53"), (-1, "86")):
        plate(k, "Secondary", s, 1.75, 0.6, [(-11.8, -1.4), (-10.4, -2.7), (-6.1, -2.7), (-6.1, 3.15), (-9.4, 3.15), (-11.8, 1.2)], 0.18)
        plate(k, "Secondary", s, 1.75, 0.6, [(-5.0, -2.65), (-3.0, -2.65), (-2.1, -1.75), (-2.1, 3.1), (-5.0, 3.1)], 0.18)
        # steel adapter over the seam, with the ejection port and a shell in it
        adapter(k, s, 2.15, -7.4, -0.1, -3.9, 2.8, 0.35, 0.24)
        plate(k, "Hardware", s, 2.45, 0.14, rect(-6.85, 0.7, -4.45, 2.05, 0.35), 0.04)
        shell(k, (s * 2.55, -6.6, 1.37), (0, 1, 0), "Primary", 1.95, 0.34)
        # an orange patch from the third machine, the old number and a louvred cover
        plate(k, "Primary", s, 2.3, 0.22, [(-11.3, 0.75), (-7.9, 0.75), (-7.9, 2.75), (-9.6, 2.75), (-11.3, 1.3)], 0.08)
        number(k, side(s, 2.55, -9.35, 1.7), num, 1.25, "Hardware", 5 if s > 0 else 11)
        for i in range(3):
            plate(k, "Hardware", s, 2.3, 0.18, rect(-3.9, -2.0 + i * 0.6, -2.5, -1.65 + i * 0.6, 0.12), 0.04)
        for y, zz in ((-7.6, 1.6), (-4.4, -0.8), (-5.6, -1.9), (-2.7, 2.6), (-2.7, 1.2)):
            bolt(k, (s * 2.35, y, zz), (s, 0, 0), 0.25)
        # the shell carrier, four shells with their brass heads down
        plate(k, "Hardware", s, 2.3, 0.3, rect(-11.0, -2.0, -5.1, 0.1, 0.3), 0.08)
        for i in range(4):
            shell(k, (s * 3.1, -10.25 + i * 1.45, 0.75), (0, 0, -1), "Primary" if i % 2 == 0 else "Accent", 3.4, 0.62)
        for zz, ch in ((-1.5, "Ivory"), (-0.2, "Gold")):
            plate(k, ch, s, 3.6, 0.28, rect(-11.05, zz - 0.3, -5.0, zz + 0.3, 0.12), 0.07)
            for y in (-10.95, -5.1):
                prism(k, ch, *sorted((s * 2.35, s * 3.75)), [(y - 0.16, zz - 0.3), (y + 0.16, zz - 0.3), (y + 0.16, zz + 0.3), (y - 0.16, zz + 0.3)], 0.05)
                bolt(k, (s * 3.88, y, zz), (s, 0, 0), 0.22)
    # ---- roof: a toothed sight rail like on the shell saddle
    prism(k, "Hardware", -0.8, 0.8, [(-9.3, 3.1), (-3.4, 3.2), (-3.8, 3.65), (-8.9, 3.55)], 0.12)
    for i in range(5):
        y = -8.6 + i * 1.1
        prism(k, "Ivory", -0.95, 0.95, [(y - 0.3, 3.45), (y + 0.3, 3.45), (y + 0.3, 4.05), (y - 0.3, 4.05)], 0.1)
    # ---- back cap, belly gate and a ratchet strap
    cross(k, "Primary", -12.0, -11.4, box(-2.0, -1.3, 2.0, 1.3, 0.55))
    collar(k, "Ivory", 0, 0, -12.1, -11.85, 0.85, 10, 0.04)
    collar(k, "Hardware", 0, 0, -12.18, -11.9, 0.4, 6, 0.03)
    for x in (-1.4, 1.4):
        for zz in (-0.8, 0.8):
            bolt(k, (x, -12.0, zz), (0, -1, 0), 0.24)
    prism(k, "Accent", -1.25, 1.25, [(-8.9, -3.1), (-4.6, -3.1), (-4.1, -2.5), (-9.4, -2.5)], 0.14)
    for x in (-0.75, 0.75):
        for y in (-8.3, -5.1):
            bolt(k, (x, y, -3.1), (0, 0, -1), 0.26)
    loop = [(-1.4, -2.4), (1.4, -2.4), (1.4, -3.15), (0.9, -3.4), (-0.9, -3.4), (-1.4, -3.15)]
    strap(k, [(x, -6.7, z) for x, z in loop], (0, 1, 0), 0.8, 0.18, "Gold")
    ratchet(k, (0, -6.7, -3.45), (1, 0, 0), (0, 0, -1), 0.65)

    yoke(k, -1.8, 3.0, 2.35, ("Accent", "Accent"))
    bearings(k, 2.35, ("Primary", "Primary"), 2.15)
    return b
