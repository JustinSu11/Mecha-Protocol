"""Salvage thruster, "Welding Tank". Two gas bottles on a hand truck feed one giant cutting torch. The mech is at +y, the flame
goes to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#2f8a4a",
    Secondary="#e8b21c",
    Accent="#a82a22",
    Hardware="#201e1d",
    Detail="#b4b0a8",
    Copper="#c8743c",
    Red="#c8261e",
    Gold="#d99a3a",
    Ivory="#ece5d2",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#7cc8ff"
PLAIN = 9000


def blue(point, _facing):
    """White-blue at the preheat cones and the middle hole, deep blue up the inside of the cup."""
    r = math.hypot(point.x, point.z)
    deep = min(1, max(0, (r - 1.6) / 2.0))
    return (0.7 - 0.69 * deep, 0.88 - 0.84 * deep, 1.0 - 0.7 * deep)


SHADES = {"Glow": blue}


def cup_radius(a, r, y):
    return across(a)[0] * r + yv(y)


def build():
    b = Remake("SalvageThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    d = random.Random(7)

    # The hand truck: its back plate bolts to the mech, two yellow rails run under the bottles, a toe plate holds their feet
    p.slab("Hardware", frame((0, 9.45, 0), (1, 0, 0), (0, 0, 1)), box(-4.3, -3.9, 4.3, 3.6, 0.9), 0.55, 0.12, True)
    for x in (-3.9, 3.9):
        for z in (-3.2, 2.7):
            p.bolt(face((x * 0.96, 8.85, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 0, 0, 0, 0.32)
    p.slab("Secondary", frame((0, 8.7, -1.9), (1, 0, 0), (0, 0, 1)), box(-4.6, -1.25, 4.6, -0.35, 0.2), 0.5, 0.08, True)
    for x in (-3.55, 3.55):
        rail = [(x, 9.2, -3.5), (x, 3.0, -3.5), (x, -1.2, -3.4), (x * 0.82, -3.3, -2.4), (x * 0.45, -4.6, -1.9)]
        pipe(p, "Secondary", rail, 0.42, 12, 5)
    for y in (6.4, 0.2, -3.0):
        pipe(p, "Secondary", [(-3.5, y, -3.45), (3.5, y, -3.45)], 0.3, 10, 1)
        for x in (-3.55, 3.55):
            spun(p, "Detail", (x, y - 0.45, -3.45), (x, y + 0.45, -3.45), [(0, 0.45), (0.2, 0.6), (0.8, 0.6), (1, 0.45)], 12)
    # its two small wheels with spoked steel hubs, and the axle
    pipe(p, "Detail", [(-4.4, 6.4, -3.9), (4.4, 6.4, -3.9)], 0.28, 10, 1)
    for s in (-1, 1):
        a, c = Vector((s * 3.95, 6.4, -3.9)), Vector((s * 4.85, 6.4, -3.9))
        spun(p, "Hardware", a, c, [(0, 1.5), (0.1, 1.95), (0.3, 2.05), (0.7, 2.05), (0.9, 1.95), (1, 1.5)], 28)
        spun(p, "Secondary", c - Vector((s * 0.2, 0, 0)), c + Vector((s * 0.18, 0, 0)), [(0, 1.3), (0.6, 1.2), (1, 0.8)], 24)
        spun(p, "Detail", c, c + Vector((s * 0.45, 0, 0)), [(0, 0.55), (0.6, 0.5), (1, 0.25)], 8)
        boltring(p, c + Vector((s * 0.19, 0, 0)), (0, s, 0), (0, 0, 1), 0.92, 5, 0.17)

    # The two bottles: oxygen in green, acetylene shorter and fatter in dark red, each with shoulder, neck and valve
    for x, ch, r, top in ((-2.3, "Primary", 2.1, -1.7), (2.3, "Accent", 2.28, -0.7)):
        at = Matrix.Translation((x, 0, -0.75))
        foot, neck = Vector((x, 8.8, -0.75)), Vector((x, top, -0.75))
        profile = [(0, r - 0.5), (0.03, r - 0.05), (0.07, r), (0.75, r), (0.83, r - 0.15), (0.9, r - 0.65), (0.95, r - 1.25), (1, 0.6)]
        spun(p, ch, foot, neck, profile, 40)
        hoop(p, "Hardware", 8.0, 8.75, r - 0.2, r + 0.14, 0.1, 40, at)
        for y in (6.0, 2.0):
            hoop(p, "Detail", y - 0.16, y + 0.16, r - 0.1, r + 0.16, 0.07, 40, at)
        hoop(p, "Ivory", top + 2.55, top + 3.0, r - 0.2, r + 0.05, 0.05, 40, at)
        spun(p, "Gold", (x, top + 0.2, -0.75), (x, top - 0.8, -0.75), [(0, 0.62), (0.3, 0.75), (0.8, 0.75), (1, 0.55)], 6)
        # the regulator on top of the valve, with its two dials, and the hand wheel behind it
        hub = Vector((x, top - 1.25, -0.75))
        spun(p, "Detail", hub + Vector((0, 0.6, 0)), hub - Vector((0, 0.55, 0)), [(0, 0.5), (0.3, 0.72), (0.8, 0.72), (1, 0.45)], 14)
        pipe(p, "Gold", [hub, hub + Vector((0, 0, 1.7))], 0.34, 10, 1)
        for k, (dx, size) in enumerate(((-0.85, 0.85), (0.85, 0.72))):
            o = hub + Vector((dx, -0.1, 2.0 + (0.25 if k else 0)))
            out = Vector((x * 0.12, -0.75, 0.66)).normalized()
            gauge(p, face(o, (1, 0, 0), out.cross(Vector((1, 0, 0))), out), size, "Gold", turn=0.6 + k * 1.3 + (x > 0))
            pipe(p, "Gold", [hub + Vector((0, 0, 1.3)), o], 0.22, 8, 1)
        wheel = hub + Vector((x * 0.45, -0.2, 0))
        out = Vector((1 if x > 0 else -1, 0, 0))
        pipe(p, "Gold", [hub, wheel], 0.25, 8, 1)
        pipe(p, "Red", [wheel + Vector((0, math.cos(TAU * i / 20), math.sin(TAU * i / 20))) * 0.8 for i in range(21)], 0.2, 8, 1)
        for i in range(3):
            v = Vector((0, math.cos(TAU * i / 3), math.sin(TAU * i / 3))) * 0.8
            pipe(p, "Red", [wheel, wheel + v], 0.12, 6, 1)
        spun(p, "Detail", wheel, wheel + out * 0.3, [(0, 0.26), (1, 0.14)], 6)
    # a chain and two steel straps hold the bottles to the truck
    for y in (5.0, 1.0):
        pts = [(-4.55, y, -3.3), (-4.55, y, -0.6), (-3.7, y, 1.15), (-2.3, y, 1.65), (-0.6, y, 0.8), (0.1, y, 0.2)]
        pts += [(0.8, y, 1.0), (2.3, y, 1.85), (3.9, y, 1.2), (4.65, y, -0.6), (4.55, y, -3.3)]
        p.bent("Hardware", pts, [0.75] * len(pts), 0.22, (0, 1, 0), 0.05)
        buckle = face((0, y, 0.35), (1, 0, 0), (0, 1, 0), (0, 0, 1))
        p.slab("Detail", buckle, box(-0.55, -0.6, 0.55, 0.6, 0.15), 0.45, 0.08)
        p.bolt(buckle, 0, 0, 0.45, 0.24)
        for x in (-4.6, 4.7):
            p.bolt(face((x, y, -2.2), (0, 1, 0), (0, 0, 1), (x, 0, 0)), 0, 0, 0, 0.26)
    # the signs of the yard: stencil plates and warning stripes on the bottles
    label(p, face((-4.38, 3.6, -0.75), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 2.4, 1.7, "Ivory", 4, 3)
    label(p, face((4.56, 3.6, -0.75), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 2.4, 1.7, "Secondary", 3, 5)
    for x, z in ((-2.3, 1.38), (2.3, 1.56)):
        stripes(p, face((x, 7.2, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 2.0, 0.8, 4, "Secondary")

    # The torch: a grip with two knobs, the mixer and three brass tubes to the head, and the lever for the cutting oxygen
    spun(p, "Hardware", (0, 0.6, -2.2), (0, -3.0, -1.2), [(0, 0.5), (0.1, 0.85), (0.9, 0.9), (1, 0.7)], 20)
    for i in range(6):
        at = Vector((0, 0.1, -2.06)).lerp(Vector((0, -2.5, -1.34)), i / 5)
        spun(p, "Gold", at, at + Vector((0, -0.22, 0.06)), [(0, 0.98), (1, 0.98)], 20)
    spun(p, "Gold", (0, -2.8, -1.2), (0, -4.4, -0.55), [(0, 0.95), (0.2, 1.25), (0.8, 1.2), (1, 0.85)], 8)
    for s in (-1, 1):
        a = Vector((s * 1.0, -3.6, -0.9))
        c = a + Vector((s * 0.95, 0, 0))
        pipe(p, "Gold", [a, c], 0.24, 8, 1)
        spun(p, "Red" if s > 0 else "Primary", c, c + Vector((s * 0.6, 0, 0)), [(0, 0.45), (0.2, 0.65), (0.8, 0.65), (1, 0.4)], 10)
    for off in ((0, 0.95), (-0.85, -0.45), (0.85, -0.45)):
        x, z = off
        pts = [(x * 0.5, -4.2, -0.65 + z * 0.5), (x, -5.2, z), (x, -6.6, z), (x * 0.9, -7.4, z * 0.9)]
        pipe(p, "Copper", pts, 0.42, 12, 4)
        for y in (-5.4, -6.7):
            fitting(p, (x, y, z), (0, -1, 0), 0.3, "Gold", "Detail")
    pipe(p, "Red", [(0, -0.3, -2.75), (0, -2.6, -2.6), (0, -4.6, -2.5), (0, -5.5, -1.8)], 0.26, 8, 4)
    spun(p, "Gold", (0, -5.3, -0.0), (0, -5.95, 0.0), [(0, 1.5), (0.5, 1.75), (1, 1.5)], 32)
    # the two hoses, green for oxygen and red for gas, from the regulators down to the grip
    for x, ch, top in ((-2.3, "Primary", -1.7), (2.3, "Red", -0.7)):
        s = 1 if x > 0 else -1
        pts = [(x, top - 1.75, -0.95), (x * 1.3, top - 2.7, -2.0), (x * 1.55, -1.6, -4.0), (x * 1.1, 1.2, -4.6), (s * 0.6, 2.0, -3.6)]
        braid(p, pts + [(s * 0.35, 0.7, -2.3)], 0.36, "Gold", ch)

    # The head: a big cutting nozzle that flares wider than all the rest. A steel collar, a brass cup with cooling ribs, a dark lip
    spun(p, "Hardware", yv(-5.9), yv(-7.2), [(0, 1.5), (0.2, 2.3), (0.8, 2.4), (1, 2.1)], 32)
    boltring(p, yv(-5.95), (1, 0, 0), (0, 0, 1), 1.95, 8, 0.24)
    outer = [(-7.0, 2.5), (-7.6, 3.2), (-8.4, 4.3), (-9.2, 5.05), (-9.8, 5.45)]
    tube(p, "Gold", outer + [(-9.85, 5.1)] + [(y, r - 0.4) for y, r in reversed(outer[:-1])] + [(-7.0, 1.9)], 48)
    rim = b.node("keeprim")  # the plain model keeps the lip round
    hoop(rim, "Hardware", -10.0, -9.5, 4.95, 5.75, 0.12, 32)
    hoop(p, "Detail", -8.5, -8.15, 3.9, 4.65, 0.1, 48)
    for i in range(12):
        a = TAU * i / 12 + 0.13
        p.horn("Copper", [cup_radius(a, r + 0.05, y) for y, r in outer], [0.14, 0.22, 0.26, 0.22, 0.16], 6)
        p.rivet(frame(cup_radius(a + 0.26, 5.45, -10.0), across(a + 0.26)[1], across(a + 0.26)[0]), 0, 0, 0, 0.18)
    for i in range(4):  # steel claws that keep the work off the tip
        a = TAU * i / 4 + TAU / 8
        p.bent(
            "Detail", [cup_radius(a, 3.3, -7.3), cup_radius(a, 5.3, -8.8), cup_radius(a, 5.55, -10.0)], [1.1, 0.9, 0.5], 0.3, across(a)[1]
        )
    # inside the cup: the glowing lining, the copper tip with its six preheat cones around the cutting hole
    q = b.node("liner")
    tube(q, "Glow", [(y, r - 0.58) for y, r in outer[:-1]] + [(y, r - 0.66) for y, r in reversed(outer[:-1])], 40)
    for i in range(12):  # thin vanes that guide the gas up the cup
        a = TAU * i / 12
        p.horn("Hardware", [cup_radius(a, r - 0.62, y) for y, r in outer[:-1]], [0.1, 0.13, 0.13, 0.1], 6)
    spun(p, "Hardware", yv(-6.8), yv(-7.7), [(0, 2.0), (1, 1.95)], 32)
    spun(p, "Copper", yv(-7.6), yv(-8.6), [(0, 1.75), (0.5, 1.6), (1, 1.25)], 32)
    g = b.node("hot", (0, 0, 0))
    spun(g, "Glow", yv(-8.58), yv(-9.0), [(0, 0.45), (0.5, 0.35), (1, 0.08)], 12)
    for i in range(6):
        a = TAU * i / 6
        spun(p, "Gold", cup_radius(a, 1.0, -8.5), cup_radius(a, 1.0, -8.75), [(0, 0.34), (1, 0.28)], 10)
        spun(g, "Glow", cup_radius(a, 1.0, -8.73), cup_radius(a, 1.0, -9.7), [(0, 0.24), (0.3, 0.27), (1, 0.03)], 10)

    b.shine = dict(
        Primary=(0.3, 0.42),
        Secondary=(0.25, 0.45),
        Accent=(0.3, 0.42),
        Detail=(0.85, 0.3),
        Copper=(0.95, 0.28),
        Red=(0.3, 0.35),
        Gold=(0.9, 0.3),
        Ivory=(0, 0.5),
    )
    chips(p, 70, 3, "Primary", 0.9)
    chips(p, 70, 4, "Secondary", 0.9)
    chips(p, 40, 5, "Accent", 0.8)
    return b
