"""Three Rods: a heavy siege grenade launcher whose barrel rides on three fat recoil rods into a muzzle brake like an engine block, fed by upright grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, V  # noqa: F401
from parts.SiegeLauncher import E, bearing, grenade, oct_, pin, plate, ring, rivet, rod, scar
from parts.SiegeLauncher2 import SIDES, bored

GRADE = "Siege"
MUZZLE = (0, 13.9, 0.4)
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9500

AXIS = 0.4  # the bore sits this far above the middle
KEYED = [(-1.0, -0.85), (-0.35, -0.5), (0.35, -0.5), (1.0, -0.85), (1.0, 0.85), (0.35, 0.5), (-0.35, 0.5), (-1.0, 0.85)]


def build():
    b = Remake("SiegeLauncher3", (14, 28, 14), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)

    with k.placed(Matrix.Translation((0, 0, AXIS))):
        # ---- the barrel: dark iron with stepped bands, open and deep
        ring(k, "Primary", -7.0, 6.6, 3.8, 3.3, 12, 0.08)
        ring(k, "Hardware", 4.0, 13.75, 3.62, 3.3, 14, 0.04)
        rod(k, "Hardware", (0, 4.0, 0), (0, 4.6, 0), [(0, 3.4), (1, 3.4)], 14)
        rod(k, "Detail", (0, 4.6, 0), (0, 6.0, 0), [(0, 1.8), (0.5, 1.5), (1, 0.6)], 10)
        for y, w, r, ch in ((-6.2, 1.2, 4.45, "Secondary"), (-3.0, 1.0, 4.3, "Secondary"), (3.0, 1.0, 4.3, "Secondary"), (5.6, 1.1, 4.5, "Primary")):
            ring(k, ch, y - w / 2, y + w / 2, r, 3.7, 12, 0.2)
            for i in range(12):
                a = 30 * i
                if a in (0, 30, 150, 180, 270):
                    rivet(k, E(a) * (r * math.cos(math.pi / 12) - 0.04) + V(0, y, 0), E(a), 0.34)
        for y in (-4.6, 4.35):
            ring(k, "Hardware", y - 0.45, y + 0.45, 4.05, 3.7, 12, 0.1)
            ring(k, "Accent", y - 0.12, y + 0.12, 4.18, 3.95, 12, 0.04)
        # slabs on the barrel between the rods
        for a in (30, 150, 270):
            n = E(a)
            u = n.cross(Vector(Y))
            for y, half in ((1.45, 1.05), (-1.5, 1.05)):
                at = n * 3.72 + V(0, y, 0)
                plate(k, "Secondary", at, Y, u, n, oct_(half, 1.2, 0.4), 0.55, 0.15)
                for s in (-1, 1):
                    rivet(k, at + u * s * 0.65 + n * 0.55, n, 0.34)
            scar(k, n * 4.29 + V(0, 1.45, 0), Y, u, n, 1.0, 0.8)

        # stepped saddle plates on the shoulders of the tube, beside the upper rod
        for a in (63, 117):
            n = E(a)
            u = n.cross(Vector(Y))
            plate(k, "Secondary", n * 3.7, Y, u, n, oct_(2.35, 0.95, 0.35), 0.45, 0.14)
            plate(k, "Primary", n * 4.1, Y, u, n, oct_(1.2, 0.65, 0.25), 0.35, 0.1)
            for y in (-1.8, 1.8):
                rivet(k, n * 4.15 + V(0, y, 0), n, 0.34)

        # ---- the muzzle brake: three thick baffles with open ports between them, bridged at the corners
        for y0, y1, h, ch in ((6.5, 8.3, 5.7, "Primary"), (9.25, 10.9, 5.55, "Secondary"), (11.85, 13.6, 5.9, "Secondary")):
            bored(k, ch, y0, y1, h, 1.8, 3.82, 0.32)
        bored(k, "Primary", 13.55, 13.85, 4.8, 1.7, 3.82, 0.1)
        ring(k, "Accent", 13.7, 14.0, 4.15, 3.38, 14, 0.08)
        for y in (8.75, 11.35):
            ring(k, "Hardware", y - 0.55, y + 0.55, 4.0, 3.6, 12, 0.08)
        for sx in (-1, 1):
            for sz in (-1, 1):
                n = V(sx, 0, sz).normalized()
                u = n.cross(Vector(Y))
                plate(k, "Primary", n * 5.55 + V(0, 10.1, 0), Y, u, n, [(-3.0, -0.8), (-2.2, -1.05), (2.2, -1.05), (3.0, -0.8), (3.0, 0.8), (2.2, 1.05), (-2.2, 1.05), (-3.0, 0.8)], 0.75, 0.2)
                for y in (7.7, 10.1, 12.5):
                    rivet(k, n * 6.28 + V(0, y, 0), n, 0.4)
                rivet(k, (sx * 4.1, 13.6, sz * 4.1), (0, 1, 0), 0.5)
        for n in SIDES:
            u = n.cross(Vector(Y))
            rivet(k, n * 4.55 + V(0, 13.8, 0), (0, 1, 0), 0.36)
            # a keyed block on the face of the last baffle, an armored cheek on the first
            plate(k, "Primary", n * 5.8 + V(0, 12.7, 0), Y, u, n, [(x * 0.95, y * 1.9) for x, y in KEYED], 0.4)
            rivet(k, n * 6.18 + V(0, 12.7, 0), n, 0.42, "Detail")
            if abs(n.x) > 0.5 or n.z < 0:
                plate(k, "Secondary", n * 5.6 + V(0, 7.4, 0), Y, u, n, oct_(0.75, 2.4, 0.3), 0.4, 0.12)
                for s in (-1.6, 1.6):
                    rivet(k, n * 5.98 + V(0, 7.4, 0) + u * s, n, 0.36)

        # ---- the three recoil rods: a fat buffer, a bright rod in a spring, ending in the brake
        for a in (90, 225, 315):
            c = E(a) * 5.2
            back = -8.0 if a == 90 else -6.9  # the lower two stop short of the grenade crate
            pin(k, "Secondary", c + V(0, back, 0), c + V(0, -0.9, 0), 1.08, 10, 0.2)
            for y in (-6.2, -3.0):
                pin(k, "Primary", c + V(0, y - 0.45, 0), c + V(0, y + 0.45, 0), 1.24, 10, 0.12)
                rod(k, "Accent", c + V(0, y - 0.12, 0), c + V(0, y + 0.12, 0), [(0, 1.3), (1, 1.3)], 10)
            pin(k, "Primary", c + V(0, -1.2, 0), c + V(0, 0.1, 0), 1.24, 6, 0.2)
            rod(k, "Detail", c + V(0, 0.0, 0), c + V(0, 6.9, 0), [(0, 0.58), (1, 0.58)], 10)
            coil(k, "Hardware", c + V(0, 0.3, 0), c + V(0, 5.3, 0), 0.82, 4.5, 0.25, 4, 8)
            pin(k, "Primary", c + V(0, 5.2, 0), c + V(0, 6.6, 0), 1.2, 10, 0.18)
            rivet(k, c + V(0, back + 0.1, 0), (0, -1, 0), 0.6)
            # saddles that tie the rod to two bands of the barrel
            n = E(a)
            u = n.cross(Vector(Y))
            for y in (-6.2, 3.0):
                plate(k, "Primary", n * 3.9 + V(0, y - 0.45, 0), u, n, (0, 1, 0), [(-1.25, 0), (1.25, 0), (0.7, 1.0), (-0.7, 1.0)], 0.9, 0.14)
            plate(k, "Secondary", n * 4.6 + V(0, 2.65, 0), u, n, (0, 1, 0), [(-0.85, -0.3), (0.85, -0.3), (0.55, 0.6), (-0.55, 0.6)], 0.7, 0.1)

    # ---- the sides: a stepped saddle plate and the bearing
    for s in (-1, 1):
        n = V(s, 0, 0)
        plate(k, "Primary", (s * 3.9, 0, 0), Y, Z, n, oct_(2.5, 2.55, 1.0), 0.9, 0.2)
        for y in (-1.95, 1.95):
            for z in (-2.0, 2.0):
                rivet(k, (s * 4.75, y * 0.95, z * 0.95), n, 0.34)
    bearing(k, 2.3, 4.6)

    # ---- the breech: a squat block of layered slabs above the feed
    def stern(ch, y0, y1, x, z0, z1, cut=0.9, c=0.22):
        k.loft(ch, FLAT, [[(px, y, pz) for px, pz in box(-x + d, z0 + d, x - d, z1 - d, cut)] for y, d in ((y0, c), (y0 + c, 0), (y1 - c, 0), (y1, c))])

    stern("Primary", -13.6, -6.7, 4.1, -0.6, 5.2, 1.4)
    stern("Secondary", -8.3, -6.9, 4.75, -0.9, 5.8, 1.7)
    stern("Secondary", -13.2, -11.9, 4.55, -0.8, 5.6, 1.6)
    stern("Hardware", -13.85, -13.5, 3.3, 0.0, 4.5, 1.0, 0.08)
    for s in (-1, 1):
        n = V(s, 0, 0)
        plate(k, "Secondary", (s * 4.05, -10.1, 2.3), Y, Z, n, oct_(1.65, 2.0, 0.6), 0.5, 0.15)
        pin(k, "Hardware", (s * 4.75, -10.1, 1.0), (s * 4.75, -10.1, 3.6), 0.3, 6, 0.08)
        for y in (-11.15, -9.05):
            for z in (0.95, 3.65):
                rivet(k, (s * 4.55, y, z), n, 0.32)
        for y, x in ((-7.6, 4.75), (-12.55, 4.55)):
            for z in (0.8, 3.9):
                rivet(k, (s * x, y, z), n, 0.4)
    for y, z in ((-7.6, 5.8), (-12.55, 5.6)):
        for x in (-1.9, 1.9):
            rivet(k, (x, y, z), (0, 0, 1), 0.4)
    plate(k, "Secondary", (0, -10.1, 5.15), Y, X, Z, oct_(1.65, 2.2, 0.6), 0.5, 0.15)
    pin(k, "Hardware", (0, -11.3, 5.8), (0, -8.9, 5.8), 0.4, 6, 0.08)
    pin(k, "Primary", (0, -14.0, 2.3), (0, -13.75, 2.3), 1.7, 10, 0.08)
    for i in range(4):
        t = TAU * i / 4 + TAU / 8
        rivet(k, (math.cos(t) * 2.4, -13.65, 2.3 + math.sin(t) * 2.4), (0, -1, 0), 0.36)
    rivet(k, (0, -13.5, 2.3), (0, -1, 0), 0.6)

    # ---- the feed: four fat grenades standing in a clip under the breech
    for y in (-12.35, -9.45):
        for x in (-1.75, 1.75):
            grenade(k, (x, y, -6.15), (0, 0, 1), 1.45, 5.0, "Accent", "Primary")
    # a slab floor and a slab lid, four thick posts and one thick band: the crate that carries it all
    for z, h in ((-6.5, 1.05), (-1.4, 1.05)):
        plate(k, "Primary", (0, -10.95, z), X, Y, Z, oct_(4.45, 2.9, 0.8), h, 0.22)
        for x in (-2.2, 2.2):
            for y, way in ((-13.85, -1), (-8.05, 1)):
                rivet(k, (x, y, z + h / 2), (0, way, 0), 0.44)
        for s in (-1, 1):
            for y in (-11.9, -10.0):
                rivet(k, (s * 4.45, y, z + h / 2), (s, 0, 0), 0.44)
    for x in (-3.9, 3.9):
        for y in (-13.3, -8.6):
            plate(k, "Secondary", (x, y, -5.5), X, Y, Z, oct_(0.65, 0.65, 0.24), 4.2, 0.12)
            rivet(k, (x, y, -6.45), (0, 0, -1), 0.5)
    for x in (-3.9, 3.9):
        plate(k, "Primary", (x, -10.95, -5.4), X, Y, Z, oct_(0.45, 1.8, 0.1), 0.95, 0.14)
        rivet(k, (x + math.copysign(0.45, x), -10.95, -4.92), (x, 0, 0), 0.34)
    for y, way in ((-13.3, -1), (-8.6, 1)):
        plate(k, "Primary", (0, y, -5.4), X, Y, Z, oct_(3.3, 0.45, 0.1), 0.95, 0.14)
        rivet(k, (0, y + way * 0.45, -4.92), (0, way, 0), 0.34)
    for x in (-1.75, 1.75):
        for y in (-12.35, -9.45):
            rivet(k, (x, y, -6.45), (0, 0, -1), 0.5)
    return b
