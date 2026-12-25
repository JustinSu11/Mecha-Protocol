"""Plague Crawler: a spider leg whose swamp black hooked blade is broken crab plates over a sick yellow-green core, with swollen caged sacs in its neck and shed plates that circle it.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The small pieces come from WarlordSpiderLeg. The other two Cataclysm spider legs use `shed`, `crack`, `bone` and `frame_`."""

from kit.remake import *  # noqa: F403
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, belly, bolt, cheek, collar, cuff,
    drum, hose, keel, lathe, line, make, rams, rim, rod, saddle, shell_, shin_rams, sized, spike, studs, vents)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#587426",  # moss
    Secondary="#20261f",  # swamp black
    Gold="#98a532",  # old sick brass
    Ivory="#d5d2a6",  # old shell
    Hardware="#121517",
    Detail="#8a9088",
    Glow="#8ad806",
)
GLOW = "#8ad806"
PLAIN = 9000
SHINE = dict(Primary=(0.3, 0.42), Secondary=(0.55, 0.38), Gold=(0.5, 0.34), Ivory=(0.0, 0.45), Hardware=(0.55, 0.38), Detail=(0.85, 0.32))


# ---------------------------------------------------------------- pieces that the Cataclysm legs share


def shed(q, at, out, along_, size, ch="Primary", mark="Gold", seed=1, small=None):
    """A broken piece of armor that circles the leg: a thick ragged plate with the light of the core on its broken side."""
    at, out = Vector(at), Vector(out).normalized()
    a = Vector(along_) - out * Vector(along_).dot(out)
    a.normalize()
    f = face(at, a, out.cross(a), out)
    dice = random.Random(seed)
    shape = [(-1.35, -0.2), (-0.55, -0.85), (0.5, -0.55), (1.45, -0.05), (0.55, 0.75), (-0.2, 0.45), (-0.95, 0.8)]
    shape = [((x + dice.uniform(-0.12, 0.12)) * size, (z + dice.uniform(-0.1, 0.1)) * size) for x, z in shape]
    q.slab("Glow", f @ Matrix.Translation((0, 0, -0.34)), [(x * 1.1, z * 1.1) for x, z in shape], 0.34, 0.05)
    q.slab(ch, f, shape, 0.6, 0.16)
    (small or q).slab(mark, f @ Matrix.Translation((0, 0, 0.55)), [(-0.7 * size, 0), (0, -0.3 * size), (0.65 * size, 0), (0, 0.3 * size)], 0.3, 0.06)


def crack(q, place, t0, t1, u, r=0.3, n=6, jag=0.16):
    """A jagged split in a plate on both flanks, with the light of the core in it."""
    for s in (1, -1):
        pts = []
        for i in range(n + 1):
            p, out = place(t0 + (t1 - t0) * i / n, s * (u + (jag if i % 2 else -jag)), 0.02)
            pts.append(p)
        pipe(q, "Glow", pts, lambda w: r * (0.35 + 0.9 * math.sin(math.pi * (0.1 + 0.8 * w))), 4, 1)


def bone(q, t, ch="Secondary"):
    """The lower leg inside the bend: ribs with keys, lit slits between them and a cable on each flank."""
    d = SHIN
    n = d.cross(SIDE).normalized()
    beam(q, "Hardware", KNEE + d * 1.5, ANKLE - d * 1.0, 1.0, 1.0)
    long = (ANKLE - KNEE).length - 4.0
    for i in range(7):
        c = KNEE + d * (2.8 + long * (i + 0.5) / 7)
        beam(q, ch, c - d * 0.55, c + d * 0.55, 1.45, 1.4, 0.5)
        beam(q if i % 2 else t, "Gold", c - d * 0.3 - n * 1.4, c + d * 0.3 - n * 1.4, 0.7, 0.26, 0.15)
        for s in (1, -1):
            bolt(t, c + SIDE * s * 1.45, SIDE * s, 0.28, "Detail")
        if i < 6:
            m = c + d * long / 14
            beam(q, "Glow", m - d * 0.36 - n * 0.95, m + d * 0.36 - n * 0.95, 0.66, 0.16, 0.05)
            beam(t, "Detail", m - d * 0.2, m + d * 0.2, 1.2, 1.2)
    for s in (1, -1):
        hose(t, [KNEE + d * 1.2 + SIDE * s * 1.2 - n * 0.6, KNEE + d * 5 + SIDE * s * 2.0 - n * 0.4, ANKLE - d * 5 + SIDE * s * 2.0 - n * 0.4, ANKLE - d * 0.8 + SIDE * s * 1.4], 0.32, 2.95)


def frame_(q, t):
    """The bearing, the hip, the bone of the thigh, two rams under it and two hoses that only show close up."""
    a = V(-14.75, 0, 0)  # the round black bearing on the mech
    lathe(q, "Hardware", a - V(0.02, 0, 0), a + V(1.9, 0, 0), [(0, 2.9), (0.15, 3.3), (0.55, 3.3), (1, 2.4)], 14)
    collar(q, "Gold", a + V(0.95, 0, 0), (1, 0, 0), 3.65, 0.55, 12)
    collar(q, "Primary", a + V(1.75, 0, 0), (1, 0, 0), 3.0, 0.5, 12)
    for i in range(8):
        w = TAU * i / 8 + 0.3
        bolt(t, a + V(-0.02, math.cos(w) * 2.5, math.sin(w) * 2.5), (-1, 0, 0), 0.2, "Detail")
    lathe(q, "Primary", a - V(0.15, 0, 0), a, [(0, 2.0), (1, 2.15)], 10)  # its face on the mech: a plate, a ring and a hub
    lathe(q, "Gold", a - V(0.23, 0, 0), a - V(0.15, 0, 0), [(0, 1.0), (1, 1.15)], 7)
    drum(q, t, HIP, 2.02, 3.7)
    beam(q, "Hardware", HIP, KNEE, 1.1, 1.0)
    a, b = HIP + V(2.0, 0, -3.3), KNEE + V(-1.8, 0, -3.5)
    rams(q, a, b, 1.5, 0.62)
    saddle(q, t, HIP + V(1.2, 0, -1.0), a, 0.75)
    saddle(q, t, KNEE - WAY * 1.6, b, 0.75)
    for s in (1, -1):
        hose(t, [HIP + V(0.8, s * 2.9, -1.7), HIP + V(4.4, s * 3.1, -1.0), HIP + V(8.0, s * 2.6, 0.6), KNEE + V(-2.0, s * 2.6, -1.4)], 0.34, 2.95, clamp="Gold")


# ---------------------------------------------------------------- this leg


HOOD = line([(-5.6, 11.0), (-3.8, 14.3), (-0.8, 15.3), (2.2, 13.6), (4.4, 10.4)], 8)
HOOD_SIZES = [(0.7, 0.6), (3.0, 2.2), (4.3, 2.9), (3.9, 2.7), (2.5, 1.9)]
NECK = line([(3.2, 11.0), (5.0, 7.4), (6.8, 3.2), (8.0, 0.2)], 8)
LOWER = line([(6.8, 2.6), (8.8, -1.8), (10.6, -6.4), (11.6, -9.8)], 8)
LOWER_SIZES = [(2.7, 2.0), (3.8, 2.9), (3.7, 2.8), (2.4, 2.0)]


def hood(q, t):
    """The big broken carapace over the knee, hooked down at the back."""
    core = shell_(q, "Glow", HOOD, HOOD_SIZES, 0.08, 0.95, 0.66, flare=1.04, n=4)
    for tt in (0.335, 0.66):
        rim(t, core, tt, 1.08, 0.3, "Detail")
    for i, (t0, t1) in enumerate(((0.0, 0.3), (0.37, 0.63), (0.69, 1.0))):
        p = shell_(q, "Secondary" if i == 0 else "Primary", HOOD, HOOD_SIZES, t0, t1, 1.0, flare=1.12, n=3)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.14, 0.3, "Secondary" if i else "Gold")
        studs(t, p, t0, t1, ch="Detail")
        if not i:
            cheek(q, t, p, t0 + 0.08, t1 - 0.04, "Primary", 0.24, 0.8, edge="Detail")
        if i:
            keel(q, p, t0 + 0.02, t1 - 0.03, 0.34, "Gold", n=2)
            cheek(q, t, p, t0 + 0.02, t1 - 0.04, "Secondary", 0.22, 0.82, edge="Detail")
            crack(q, lambda a, u, h, p=p: p(a, u, h + 0.34), t0 + 0.03, t1 - 0.05, 0.52, 0.24, 4, 0.17)
            belly(t, t, p, HOOD_SIZES, (t0 + t1) / 2, 0.95)
            # two crab thorns on the ridge
            spot, out = p((t0 + t1) / 2, 0, 0.0)
            spike(q, "Ivory", spot, out - HOOD((t0 + t1) / 2)[1] * 0.45, 1.9, 0.6)
    # the hooked beak at the back
    c, d = HOOD(0.04)
    for y in (-1.0, 1.0):
        spike(q, "Ivory", c + SIDE * y, -d + V(0, y * 0.12, -0.7), 2.4, 0.55, 5)


def sac(q, t, at, way, r):
    """A swollen sac of the sickness: a glowing blister in a black seat, held by three claws."""
    at, way = Vector(at), Vector(way).normalized()
    lathe(q, "Hardware", at - way * 0.5, at + way * 0.35, [(0, r * 1.3), (0.7, r * 1.35), (1, r * 1.1)], 6)
    collar(q, "Gold", at + way * 0.35, way, r * 1.2, 0.3, 7)
    lathe(q, "Glow", at + way * 0.3, at + way * (0.3 + r * 0.95), [(0, r * 0.98), (0.45, r * 0.9), (0.8, r * 0.6), (1, r * 0.15)], 8)
    f = along(at, at + way)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        e = (f.to_3x3() @ Vector((math.cos(a), math.sin(a), 0))).normalized()
        pipe(t, "Secondary", [at + e * r * 1.15 + way * 0.2, at + e * r * 0.95 + way * (0.4 + r * 0.8), at + e * r * 0.2 + way * (0.45 + r * 1.02)], lambda u: 0.3 - 0.14 * u, 4, 1)


def neck(q, t):
    """Four ribbed segments with light between them, and a sac on each flank of the two middle ones."""
    pipe(q, "Glow", [NECK(i / 6)[0] for i in range(7)], 1.35, 8, 1)
    for i, tt in enumerate((0.04, 0.34, 0.65, 0.95)):
        c, d = NECK(tt)
        n = d.cross(SIDE).normalized()
        beam(q, "Primary" if i % 2 else "Secondary", c - d * 1.15, c + d * 1.15, 2.4 - 0.1 * i, 2.0, 0.8)
        beam(q, "Hardware", c - d * 1.45, c - d * 1.05, 1.9, 1.6, 0.5)
        beam(q, "Gold", c - d * 0.5 + n * 2.0, c + d * 0.5 + n * 2.0, 0.9, 0.3, 0.2)
        for s in (1, -1):
            bolt(t, c + SIDE * s * (2.4 - 0.1 * i) + d * 0.3, SIDE * s, 0.3, "Detail")
            bolt(t, c + SIDE * s * (2.4 - 0.1 * i) - d * 0.45 + n * 0.8, SIDE * s, 0.24, "Detail")
        if i in (1, 2):
            for s in (1, -1):
                sac(q, t, c + SIDE * s * 2.45, SIDE * s + n * 0.15, 1.35 if i == 1 else 1.15)
            spike(q if i == 1 else t, "Ivory", c + n * 2.05, n - d * 0.5, 2.0, 0.55)


    for tt in (0.19, 0.495, 0.8):  # a black cage over the light in each gap
        c, d = NECK(tt)
        collar(q, "Hardware", c, d, 1.75, 0.55, 8)
    for k in range(4):
        turn = TAU * (k + 0.5) / 4
        way = lambda u, turn=turn: (NECK(u)[1].cross(SIDE).normalized() * math.cos(turn) + SIDE * math.sin(turn))
        pipe(q, "Secondary", [NECK(u)[0] + way(u) * 1.55 for u in (0.04, 0.34, 0.65, 0.95)], 0.34, 4, 1)


def lower(q, t):
    """The long plate down to the ankle: three crab plates that overlap, split along both flanks."""
    core = shell_(q, "Glow", LOWER, LOWER_SIZES, 0.06, 0.95, 0.66, flare=1.04, n=4)
    for tt in (0.355, 0.685):
        rim(t, core, tt, 1.08, 0.3, "Detail")
    for i, (t0, t1) in enumerate(((0.0, 0.32), (0.39, 0.65), (0.72, 1.0))):
        p = shell_(q, "Primary" if i != 1 else "Secondary", LOWER, LOWER_SIZES, t0, t1, 1.0, flare=1.16, n=3)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.18, 0.34, "Secondary" if i != 1 else "Primary")
        studs(t, p, t0, t1, ch="Detail")
        keel(q, p, t0 + 0.02, t1 - 0.03, 0.36, "Gold", n=2)
        cheek(q, t, p, t0 + 0.02, t1 - 0.04, "Secondary" if i != 1 else "Primary", 0.24, 0.84, edge="Detail")
        crack(q, lambda a, u, h, p=p: p(a, u, h + 0.34), t0 + 0.03, t1 - 0.05, 0.54, 0.26, 4, 0.18)
        vents(q, t, p, LOWER_SIZES, (t0 + t1) / 2, 2.2, plate="Detail", glow=False) if i == 1 else None
        belly(t, t, p, LOWER_SIZES, (t0 + t1) / 2)
        for f in (0.3, 0.72):  # crab thorns along the outer edge
            tt = t0 + (t1 - t0) * f
            spot, out = p(tt, 0, 0.0)
            spike(q if f < 0.5 and i != 1 else t, "Ivory", spot, out * 0.75 - LOWER(tt)[1] * 0.65, 1.7, 0.42)


def stays(q, t):
    for a, b in ((KNEE + V(0.2, 0, 2.0), HOOD(0.56)[0] + V(-0.2, 0, -1.6)), (KNEE + V(1.6, 0, 0.4), NECK(0.3)[0]),
                 (KNEE + SHIN * 9.1, NECK(0.97)[0]), (KNEE + SHIN * 14.5, LOWER(0.5)[0] - V(1.4, 0, 0.8)),
                 (KNEE + SHIN * 19.5, LOWER(0.88)[0] - V(0.9, 0, 0.5))):
        saddle(q, t, a, b, 0.8)


def point(q, t, ch="Secondary", flank="Primary", trim="Gold", claws="Ivory"):
    """The foot: the ankle drum, then four blades around a core that close in one point."""
    drum(q, t, ANKLE, 1.85, 3.0, flank)
    d = (TIP - ANKLE).normalized()
    out = V(-d.z, 0, d.x)
    long = (TIP - ANKLE).length - 0.1

    def on(u):
        return ANKLE + d * u

    pipe(q, "Hardware", [on(0.3), on(2.4), on(4.6), on(long - 0.35)], lambda u: (1.5, 1.35, 0.85, 0.12)[round(u * 3)], 7, 1)
    collar(q, "Glow", on(2.15), d, 1.6, 0.55, 10)
    collar(q, trim, on(2.8), d, 1.75, 0.6, 10)
    for way, c, wide in ((out, ch, 1.0), (-out, ch, 1.0), (SIDE, flank, 0.85), (-SIDE, flank, 0.85)):
        side = d.cross(way).normalized()
        rings = []
        for u, off, w, th in ((1.3, 1.25, 0.6, 0.35), (2.8, 1.6, 0.95, 0.45), (4.9, 0.95, 0.7, 0.36), (long, 0.04, 0.06, 0.05)):
            p = on(u) + way * off
            rings.append([tuple(p + side * wide * w * x + way * th * y) for x, y in ((-1, 0), (-0.4, 0.7), (0, 1.0), (0.4, 0.7), (1, 0), (0, -0.8))])
        q.loft(c, FLAT, rings)
        pipe(q, trim, [on(1.5) + way * 1.6, on(2.9) + way * 2.1, on(4.9) + way * 1.3], 0.18, 4, 1)
        bolt(q, on(3.5) + way * 1.75, way, 0.26, trim)
    for s in (1, -1):  # two dew claws beside the ankle
        for a in (-0.5, 0.5):
            way = (out * math.sin(a) + d * math.cos(a)).normalized()
            p = ANKLE + way * 1.8 + SIDE * s * 2.5
            pipe(q, claws, [p - way * 0.5, p + way * 0.6, p + way * 1.5 - SIDE * s * 0.5], lambda u: (0.55, 0.42, 0.08)[round(u * 2)], 5, 1)


def orbit(q, t):
    """Shed plates that circle the leg."""
    for i, (x, y, z, size) in enumerate((
        (-7.6, 3.0, 15.8, 0.95), (-1.6, -4.1, 17.6, 0.9), (6.4, 3.4, 14.0, 1.15), (9.6, -3.4, 8.2, 1.0), (9.8, 3.8, 2.6, 0.9),
        (13.2, -3.8, -0.6, 0.85), (13.4, 3.8, -6.4, 0.8), (3.0, -4.4, 2.0, 0.85), (6.4, 4.1, -7.0, 0.8),
    )):
        out = V(x - 3.0, y * 2.2, z - 1.0)
        shed(q, V(x, y, z), out, V(0.5, 0, -1), size * 1.18, "Primary" if i % 3 else "Secondary", "Gold", i + 4, t)


def thigh(q, t):
    frame_(q, t)
    at = line([HIP + WAY * 1.8 + RISE * 1.1, HIP + WAY * 6.4 + RISE * 1.9, HIP + WAY * 11.6 + RISE * 1.0])
    sizes = [(2.2, 1.8), (3.6, 3.0), (2.0, 1.6)]
    core = shell_(q, "Glow", at, sizes, 0.08, 0.94, 0.66, flare=1.04, n=2)
    rim(t, core, 0.52, 1.08, 0.3, "Detail")
    for i, (t0, t1) in enumerate(((0.0, 0.47), (0.57, 1.0))):
        p = shell_(q, "Primary" if i == 0 else "Secondary", at, sizes, t0, t1, 1.0, n=3)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.15, 0.3, "Secondary" if i == 0 else "Primary")
        studs(t, p, t0, t1, ch="Detail")
        keel(q, p, t0 + 0.04, t1 - 0.05, 0.32, "Gold", n=2)
        cheek(q, t, p, t0 + 0.04, t1 - 0.07, "Secondary" if i == 0 else "Primary", edge="Detail")
        crack(q, lambda a, u, h, p=p: p(a, u, h + 0.34), t0 + 0.05, t1 - 0.08, 0.5, 0.22, 4, 0.17)
        spot, out = p((t0 + t1) / 2, 0, 0.0)
        spike(q if i == 0 else t, "Ivory", spot, out - WAY * 0.4, 2.1, 0.55)
    shed(q, HIP + WAY * 6.5 + RISE * 6.6 + SIDE * 2.4, RISE + SIDE * 0.5, WAY, 1.0, "Primary", "Gold", 21, t)
    shed(q, HIP + WAY * 9.0 - RISE * 5.6 - SIDE * 3.2, -RISE - SIDE * 0.8, WAY, 0.85, "Secondary", "Gold", 22, t)


def shin(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Primary")
    for s in (1, -1):  # the light in the knee
        collar(q, "Glow", KNEE + SIDE * s * 4.1, SIDE, 1.9, 0.35, 12)
    bone(q, t)
    shin_rams(q)
    stays(q, t)
    hood(q, t)
    neck(q, t)
    lower(q, t)
    cuff(q, t, "Secondary")
    orbit(q, t)


def foot(q, t):
    point(q, t, "Secondary", "Primary", "Gold", "Ivory")


def build():
    return make("CataclysmSpiderLeg", PAINTS, SHINE, thigh, shin, foot)
