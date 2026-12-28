"""WarlordCloak, "Cloak and Dagger". Two iron war fans (tessen), each rib a dagger lying flat, its broad end making the scalloped edge, half closed around a lamp that breathes indigo smoke.
The mech is at -z, the slit looks along y."""

from kit.cloak import radius
from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#3a36c4",  # indigo lacquer
    Secondary="#3c3a48",  # forged black iron
    Accent="#c6953c",  # brass
    Hardware="#17161d",
    Detail="#9396aa",  # ground steel of the edges
    Gold="#e6b44a",
    Red="#8e1420",  # silk cord
    Copper="#b4673a",
    Ivory="#cdb27c",
    Void="#1c1960",  # the shaded side of each pleat
)
MESHES = {
    "Primary": [("*", ("Primary", "Void"))],
    "Secondary": [("*", ("Secondary", "Red"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Ivory"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb050"
PLAIN = 9000

RIBS = 7
SPREAD = 66  # degrees from the fan's middle to its guard
FOOT_Z = -4.85  # where the ribs meet
LONG = 11.55  # from the pivot to the top of the middle rib


def surf(side, deg, z, lift=0.0):
    a = math.radians(deg)
    r = radius(z) + lift
    return Vector((side * math.cos(a) * r, math.sin(a) * r, z))


def rib(side, k, v, lift=0.0):
    """A point on rib k (k may lie between two ribs): v runs from the pivot to the tip. All ribs are about as long, so that the open
    edge is one arc around the pivot. They open a little faster than straight lines would, which leaves the slit between the guards."""
    end = -SPREAD + 2 * SPREAD * k / (RIBS - 1)
    top = FOOT_Z + LONG * math.cos(math.radians(end * 0.6))
    z = FOOT_Z + (top - FOOT_Z) * v
    deg = end * (1 - (1 - min(v, 1.0)) ** 1.35)
    lift -= 0.75 * max(0.0, (v - 0.8) / 0.2) ** 2  # the edge bends in a little, like the lip of a shell
    # The ribs lie over each other from the back to the front, like the leaves of a folding fan.
    return surf(side, deg, z, lift + 0.06 * k - 0.12)


def strip(q, ch, side, k, v0, v1, width, thick, lift=0.0, offset=None, n=18):
    """A blade-like band along rib k. width(v) and thick(v) are in studs, offset(v) moves it across the rib."""
    rings = []
    for i in range(n + 1):
        v = v0 + (v1 - v0) * i / n
        c = rib(side, k, v, lift)
        t = (rib(side, k, min(1, v + 0.02), lift) - rib(side, k, max(0, v - 0.02), lift)).normalized()
        out = Vector((c.x, c.y, 0)).normalized()
        w = t.cross(out).normalized()
        o = w.cross(t).normalized()
        if o.dot(out) < 0:
            o = -o
        c = c + w * (offset(v) if offset else 0)
        half, deep = width(v) / 2, thick(v) / 2
        rings.append(
            [
                tuple(c + w * x * half + o * y * deep)
                for x, y in ((-1, 0), (-0.62, 0.62), (0, 1), (0.62, 0.62), (1, 0), (0.6, -0.8), (-0.6, -0.8))
            ]
        )
    q.loft(ch, FLAT, rings)


def on_rib(side, k, v, lift):
    """A frame that lies on rib k and looks outwards."""
    c = rib(side, k, v, lift)
    t = (rib(side, k, min(1, v + 0.02), lift) - rib(side, k, max(0, v - 0.02), lift)).normalized()
    out = Vector((c.x, c.y, 0)).normalized()
    w = t.cross(out).normalized()
    return face(c, w, t, out)


LEAF = 0.42, 0.9
CAP = 0.885  # where the broad rib ends begin


def bulge(v):
    """How far the middle of a pleat stands out."""
    return 0.55 * min(1, max(0.0, (v - 0.3) / 0.4))


def leaf(p, side):
    """The pleated leaf of the fan, its brass hem, the silk cord through it and a crescent moon."""
    lo, hi = LEAF
    n = 10
    for k in range(RIBS - 1):
        for half, color in ((0, "Primary"), (1, "Void")):
            rings = []
            for i in range(n + 1):
                v = lo + (hi - lo) * i / n
                a, c = rib(side, k, v, -0.1), rib(side, k + 1, v, -0.1)
                m = a.lerp(c, 0.5)
                m += Vector((m.x, m.y, 0)).normalized() * bulge(v)
                e, f = (a, m) if half == 0 else (m, c)
                inward = -Vector((m.x, m.y, 0)).normalized() * 0.16
                rings.append([tuple(e), tuple(f), tuple(f + inward), tuple(e + inward)])
            p.loft(color, FLAT, rings)
        # the crease of each pleat catches the light
        ridge = []
        for i in range(7):
            v = lo + (hi - lo) * i / 6
            m = rib(side, k + 0.5, v, -0.08)
            ridge.append(m + Vector((m.x, m.y, 0)).normalized() * bulge(v))
        pipe(p, "Primary", ridge, 0.09, 5, 2)

    def zigzag(v, lift, out):
        pts = []
        for k in range(RIBS):
            pts.append(rib(side, k, v, lift))
            if k < RIBS - 1:
                m = rib(side, k + 0.5, v, lift)
                pts.append(m + Vector((m.x, m.y, 0)).normalized() * out)
        return pts

    pipe(p, "Gold", zigzag(lo, 0.04, bulge(lo)), 0.11, 7, 2)
    # a red silk cord runs through the pleats
    pipe(p, "Red", zigzag(0.53, 0.2, bulge(0.53) * 0.8), 0.1, 6, 3)
    # the crest: a brass crescent in a bolted ring, on the middle rib
    f = on_rib(side, RIBS // 2, 0.685, 0.2)
    p.turned("Hardware", f @ Vector((0, 0, -0.15)), f @ Vector((0, 0, 0.25)), [(0, 1.35), (0.7, 1.42), (1, 1.2)], 32)
    p.loop("Gold", [f @ Vector((math.cos(TAU * i / 40) * 1.28, math.sin(TAU * i / 40) * 1.28, 0.26)) for i in range(40)], 0.14, 8)
    p.turned("Primary", f @ Vector((0, 0, 0.1)), f @ Vector((0, 0, 0.3)), [(0, 1.16), (1, 1.12)], 32)
    rings = []
    for i in range(29):
        k = i / 28
        a = math.radians(48 + 264 * k)
        w = 0.05 + 0.52 * math.sin(math.pi * k) ** 0.8
        o = Vector((math.cos(a) * 0.98, math.sin(a) * 0.98, 0.0))
        e = o * ((0.98 - w) / 0.98)
        rings.append(
            [
                tuple(o + Vector((0, 0, 0.26))),
                tuple(o + Vector((0, 0, 0.5))),
                tuple(e + Vector((0, 0, 0.5))),
                tuple(e + Vector((0, 0, 0.26))),
            ]
        )
    p.loft("Ivory", f, rings)
    # a brass star in the moon's mouth
    star = [
        (0.45 + math.cos(TAU * i / 8) * (0.36 if i % 2 == 0 else 0.11), math.sin(TAU * i / 8) * (0.36 if i % 2 == 0 else 0.11))
        for i in range(8)
    ]
    p.slab("Gold", f @ Matrix.Translation((0, 0, 0.26)), star, 0.18, 0.03)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        p.rivet(f, math.cos(a) * 1.28, math.sin(a) * 1.28, 0.34, 0.13)


def cap(p, side, k):
    """The broad, blunt end of rib k. Each one lies over its neighbour, and together they make the scalloped edge of an open tessen."""
    n = 14

    def edge(u):  # u runs across the end, -1 to 1
        return 0.945 + 0.058 * math.sqrt(max(0.0, 1 - u * u * 0.93))

    def at(u, v, lift):
        return rib(side, k + u * 0.55, v, lift + 0.07 * u + 0.05)

    rings = []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        top = edge(u)
        ring = [at(u, CAP + (top - CAP) * j / 4, 0.2) for j in range(5)]
        ring += [at(u, CAP + (top - CAP) * j / 4, -0.2) for j in range(4, -1, -1)]
        rings.append([tuple(v) for v in ring])
    p.loft("Secondary", FLAT, rings)
    pipe(p, "Accent", [at(-1 + 2 * i / 16, edge(-1 + 2 * i / 16), 0.05) for i in range(17)], 0.2, 8, 2)
    pipe(p, "Gold", [at(-1 + 2 * i / 8, CAP + 0.004, 0.2) for i in range(9)], 0.11, 6, 2)
    # a lacquered tongue and a brass stud on each end
    inlay = []
    for i in range(9):
        u = -0.55 + 1.1 * i / 8
        top = 0.93 + 0.034 * math.sqrt(1 - (u / 0.6) ** 2)
        inlay.append([tuple(at(u, v, lift)) for v, lift in ((0.91, 0.18), (top, 0.18), (top, 0.29), (0.91, 0.29))])
    p.loft("Primary", FLAT, inlay)
    f = on_rib(side, k, 0.93, 0.33 + 0.05)
    p.rivet(f, 0, 0, 0, 0.2)


def fan(p, side):
    for k in range(RIBS):
        guard = k in (0, RIBS - 1)
        full = 1.25 if guard else 0.6
        deep = 0.5 if guard else 0.3
        high = 0.13 if guard else 0.04  # the guard sticks lie on top of the leaf

        hand = 0.34 if guard else 0.255  # where the hand guard sits: the outer daggers have long grips

        def wide(v, full=full, hand=hand):
            # a dagger blade: a neck at the guard, a full belly and a long point that ends under the rib end
            belly = 0.8 + 0.2 * math.sin(math.pi * min(1, max(0, (v - hand) / 0.5)))
            return max(0.08, full * belly * (1 - max(0.0, (v - 0.72) / 0.2) ** 1.6))

        # the narrow iron stick under the blade, up to the rib end
        strip(p, "Secondary", side, k, 0.2, 0.93, lambda v: 0.36, lambda v: 0.26, high - 0.08)
        # the blade, flat along the fan, with its ridge
        strip(p, "Detail", side, k, hand + 0.015, 0.875, wide, lambda v, d=deep: d * 0.7, high + 0.14, n=26)
        strip(p, "Accent", side, k, hand + 0.03, 0.83, lambda v: 0.17 if guard else 0.11, lambda v: 0.16, high + 0.14 + deep * 0.33)
        # the hilt: an iron grip with a band of red silk, the whole daggers at the guard sticks have three
        a, b = rib(side, k, 0.045, high), rib(side, k, hand - 0.02, high)
        mid = rib(side, k, (hand + 0.025) / 2, high + 0.02)
        pipe(p, "Hardware", [a, mid, b], 0.27 if guard else 0.19, 8, 4)
        for v in (0.11, 0.18, 0.25) if guard else (0.15,):
            c0, c1 = rib(side, k, v, high + 0.01), rib(side, k, v + 0.022, high + 0.01)
            p.turned("Red", c0, c1, [(0, 0.24), (0.25, 0.34 if guard else 0.26), (0.75, 0.34 if guard else 0.26), (1, 0.24)], 8)
        # the hand guard and its two knobs
        f = on_rib(side, k, hand, high + 0.04)
        w = 0.82 if guard else 0.36
        p.slab("Accent", f @ Matrix.Translation((0, 0, -0.2)), box(-w, -0.17, w, 0.17, 0.1), 0.52, 0.09)
        for s in (-1, 1):
            p.turned(
                "Gold", f @ Vector((s * w * 0.9, 0, 0.05)), f @ Vector((s * (w + 0.22), 0, 0.05)), [(0, 0.11), (0.5, 0.18), (1, 0.07)], 10
            )
        if guard:
            end = rib(side, k, 0.04, high)  # the pommel
            p.turned("Gold", end, end + (end - rib(side, k, 0.09, high)).normalized() * 0.4, [(0, 0.34), (0.5, 0.42), (1, 0.12)], 12)
            for v in (0.45, 0.58, 0.71):
                p.rivet(on_rib(side, k, v, high + 0.14 + deep * 0.33 + 0.1), 0, 0, 0, 0.15)
        cap(p, side, k)
    leaf(p, side)

    # inside: two curved rails with a brass shoe at each rib, and a bowed iron brace
    for v, lift in ((0.4, -0.75), (0.78, -0.7)):
        pipe(p, "Hardware", [rib(side, k, v, lift) for k in range(RIBS)], 0.2, 8, 5)
        for k in range(RIBS):
            f = on_rib(side, k, v, lift + 0.16)
            p.slab("Accent", f, box(-0.26, -0.34, 0.26, 0.34, 0.1), 0.34, 0.06)
    for k in (1, 5):
        pipe(p, "Secondary", [rib(side, k, v / 8, -0.55 - 0.3 * math.sin(math.pi * v / 8)) for v in range(1, 8)], 0.17, 6, 3)

    # the pivot (kaname): a brass chrysanthemum boss with a bolted cap
    at = Vector((side * (radius(FOOT_Z) + 0.15), 0, FOOT_Z))
    out = Vector((side, 0, 0))
    p.turned("Hardware", at - out * 1.1, at + out * 0.42, [(0, 1.2), (0.75, 1.5), (1, 1.3)], 28)
    f = face(at + out * 0.4, (0, side, 0), (0, 0, 1), out)
    petals = [
        (
            math.cos(TAU * i / 48) * (1.18 + 0.17 * abs(math.sin(6 * TAU * i / 48))),
            math.sin(TAU * i / 48) * (1.18 + 0.17 * abs(math.sin(6 * TAU * i / 48))),
        )
        for i in range(48)
    ]
    p.slab("Accent", f, petals, 0.28, 0.09)
    p.turned("Gold", at + out * 0.6, at + out * 1.02, [(0, 0.66), (0.5, 0.62), (0.8, 0.42), (1, 0.14)], 20)
    boltring(p, at + out * 0.66, (0, 1, 0), (0, 0, side), 0.96, 8, 0.15)
    # the clevis on the foot that holds the fan
    for s in (-1, 1):
        p.slab(
            "Secondary",
            frame((side * 4.55, s * 1.45 + 0.2, -5.5), (side, 0, 0), (0, 0, 1)),
            [(-0.9, 0), (0.95, 0), (0.95, 0.85), (0.4, 1.35), (-0.5, 1.35), (-0.9, 0.9)],
            0.4,
            0.1,
        )
    # silk cords and tassels hang from the pivot
    for s in (-1, 1):
        top = at + Vector((side * 0.55, s * 0.5, -0.5))
        end = Vector((side * 5.95, s * 2.0, -6.0))
        braid_pts = [top, top + Vector((side * 0.25, s * 0.7, -0.55)), end]
        pipe(p, "Red", braid_pts, 0.14, 6, 5)
        p.turned("Accent", end + Vector((0, 0, 0.25)), end + Vector((0, 0, -0.2)), [(0, 0.16), (0.5, 0.27), (1, 0.2)], 12)
        for i in range(7):
            a2 = TAU * i / 7
            tip = end + Vector((math.cos(a2) * 0.28, math.sin(a2) * 0.28, -0.95))
            pipe(p, "Red", [end + Vector((0, 0, -0.15)), tip], lambda t: 0.09 - 0.04 * t, 5, 1)
    # the piston that pulls the fan shut
    a = Vector((side * 1.8, 0, -3.3))
    b = rib(side, RIBS // 2, 0.5, -0.8)
    p.piston(a, b, 0.42, 0.42)
    lug(p, a + Vector((0, -0.45, 0)), a + Vector((0, 0.45, 0)), 0.42)
    lug(p, b + Vector((0, -0.45, 0)), b + Vector((0, 0.45, 0)), 0.38)


def foot(p):
    octo = lambda w, c: [(-w + c, -w), (w - c, -w), (w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c)]
    p.slab("Hardware", frame((0, 0, -7), X, Y), octo(5.2, 1.9), 0.75, 0.2)
    p.slab("Primary", frame((0, 0, -6.3), X, Y), octo(5.0, 1.82), 0.62, 0.22)
    p.slab("Secondary", frame((0, 0, -5.75), X, Y), octo(4.55, 1.7), 0.45, 0.16)
    # brass corner shoes, studs and a vent on each face
    for i in range(4):
        r = Matrix.Rotation(TAU * i / 4, 4, "Z")
        f = r @ face((0, -5.0, -5.98), X, Z, (0, -1, 0))
        if i % 2 == 0:
            p.vent(f @ Matrix.Translation((0, 0, -0.02)), 2.5, 0.62, 2, "Accent")
        else:
            p.slab("Accent", f, box(-1.5, -0.27, 1.5, 0.27, 0.12), 0.16, 0.05)
            for x in (-1.05, -0.35, 0.35, 1.05):
                p.slab("Gold", f @ Matrix.Translation((x, 0, 0.14)), [(-0.2, 0), (0, -0.2), (0.2, 0), (0, 0.2)], 0.1, 0.03)
        for x in (-2.55, -2.0, 2.0, 2.55):
            p.rivet(f, x, 0, 0.02, 0.17)
        c = r @ frame((0, 0, -6.35), (1, 1, 0), (-1, 1, 0))
        p.slab("Accent", c, box(-0.95, -6.15, 0.95, -5.25, 0.25), 0.95, 0.14)
        for x in (-0.5, 0.5):
            p.bolt(c, x, -5.7, 0.95, 0.19)
    boltring(p, (0, 0, -5.32), X, Y, 3.9, 12, 0.2, 0.26)


def lamp(b, p):
    # the drum under the lamp
    zs = lambda ch, prof, n=40, q=p: q.turned(ch, (0, 0, -5.4), (0, 0, 7.0), [((z + 5.4) / 12.4, r) for z, r in prof], n)
    zs("Hardware", [(-5.35, 2.5), (-4.9, 2.55), (-4.75, 2.1), (-3.5, 1.75), (-3.3, 2.05), (-3.05, 2.0), (-2.9, 1.3)])
    for z, r in ((-4.62, 2.14), (-3.62, 1.9)):
        zs("Accent", [(z - 0.1, r - 0.1), (z - 0.06, r + 0.12), (z + 0.1, r + 0.1), (z + 0.12, r - 0.14)])
    for i in range(8):
        a = TAU * i / 8 + 0.39
        e = Vector((math.cos(a), math.sin(a), 0))
        p.slab("Primary", face(e * 2.02 + Vector((0, 0, -4.1)), (-e.y, e.x, 0), Z, e), box(-0.45, -0.42, 0.45, 0.42, 0.18), 0.2, 0.06)
        p.rivet(face(e * 2.22 + Vector((0, 0, -4.1)), (-e.y, e.x, 0), Z, e), 0, 0, 0, 0.14)
    for s in (-1, 1):  # red silk hoses from the drum into the fans
        for t in (-1, 1):
            braid(p, [(s * 1.3, t * 1.55, -4.2), (s * 2.6, t * 3.1, -4.55), (s * 4.0, t * 2.6, -4.9)], 0.17, "Accent", "Red")
    # the bowl that holds the coals
    zs(
        "Accent",
        [(-2.95, 1.1), (-2.75, 1.5), (-2.3, 2.3), (-1.75, 2.75), (-1.45, 2.8), (-1.4, 2.55), (-1.7, 2.35), (-2.1, 1.6), (-2.2, 0.6)],
    )
    zs("Hardware", [(-2.45, 2.0), (-2.3, 2.46), (-2.05, 2.62), (-1.95, 2.3)])
    for i in range(18):
        a = TAU * i / 18
        p.ball("Gold", (math.cos(a) * 2.72, math.sin(a) * 2.72, -1.85), 0.15, 8)
    ember = b.node("ember", (0, 0, 0), None, 0)
    rr = random.Random(7)
    for i in range(16):
        a, r = rr.random() * TAU, rr.random() ** 0.5 * 1.7
        ember.boulder("Glow", (math.cos(a) * r, math.sin(a) * r, -1.85 + rr.random() * 0.2), (0.34, 0.34, 0.26))
    for i in range(10):
        a, r = rr.random() * TAU, rr.random() ** 0.5 * 1.9
        p.boulder("Hardware", (math.cos(a) * r, math.sin(a) * r, -1.75), (0.36, 0.3, 0.22))
    # six curved iron posts and two brass hoops make the cage, open so that the smoke can get out
    for i in range(6):
        a = TAU * i / 6
        e = Vector((math.cos(a), math.sin(a), 0))
        pts = [e * r + Vector((0, 0, z)) for r, z in ((2.55, -1.55), (2.95, -0.4), (2.98, 1.2), (2.65, 2.5), (2.05, 3.15))]
        pipe(p, "Secondary", pts, 0.19, 8, 5)
        p.ball("Accent", pts[0], 0.34, 12)
        for q in (pts[1], pts[3]):
            p.turned("Gold", q - e * 0.3, q + e * 0.34, [(0, 0.25), (0.6, 0.3), (1, 0.12)], 10)
    for r, z in ((2.98, -0.4), (2.68, 2.5)):
        p.loop("Accent", [(math.cos(TAU * i / 48) * r, math.sin(TAU * i / 48) * r, z) for i in range(48)], 0.14, 8)

    # the roof: a six-sided lantern hat with turned-up eaves, lacquered panels and brass ridges
    def hexa(q, ch, prof, turn=0.0):
        q.loft(ch, FLAT, [[(math.cos(TAU * i / 6 + turn) * r, math.sin(TAU * i / 6 + turn) * r, z) for i in range(6)] for z, r in prof])

    hexa(p, "Hardware", [(2.95, 2.0), (3.1, 3.25), (3.32, 3.4), (3.4, 2.7)])
    hexa(p, "Primary", [(3.35, 3.0), (3.55, 2.45), (4.2, 1.25), (4.45, 1.05)])
    hexa(p, "Accent", [(4.4, 1.2), (4.62, 1.15), (4.7, 0.75)])
    for i in range(6):
        e = Vector((math.cos(TAU * i / 6), math.sin(TAU * i / 6), 0))
        pipe(
            p,
            "Accent",
            [e * r + Vector((0, 0, z)) for r, z in ((1.15, 4.45), (2.0, 3.85), (2.85, 3.43), (3.42, 3.36), (3.62, 3.72))],
            lambda t: 0.19 - 0.06 * t,
            8,
            4,
        )
        p.ball("Gold", e * 3.62 + Vector((0, 0, 3.74)), 0.2, 10)
        pipe(p, "Red", [e * 3.25 + Vector((0, 0, 3.15)), e * 3.33 + Vector((0, 0, 2.6))], 0.07, 5, 1)
        p.turned("Accent", e * 3.33 + Vector((0, 0, 2.66)), e * 3.33 + Vector((0, 0, 2.18)), [(0, 0.1), (0.3, 0.19), (1, 0.23)], 8)
        m = Vector((math.cos(TAU * (i + 0.5) / 6), math.sin(TAU * (i + 0.5) / 6), 0))
        p.slab(
            "Hardware",
            face(m * 2.0 + Vector((0, 0, 3.92)), (-m.y, m.x, 0), -m * 0.8 + Vector((0, 0, 0.6)), m * 0.6 + Vector((0, 0, 0.8))),
            box(-0.42, -0.2, 0.42, 0.2, 0.09),
            0.14,
            0.04,
        )
    # the chimney with its vent slots and the ring on top
    zs("Secondary", [(4.6, 0.8), (4.75, 0.95), (5.35, 0.9), (5.5, 1.15), (5.68, 1.05), (5.95, 0.4)])
    for i in range(8):
        a = TAU * i / 8
        e = Vector((math.cos(a), math.sin(a), 0))
        p.slab("Hardware", face(e * 0.9 + Vector((0, 0, 5.05)), (-e.y, e.x, 0), Z, e), box(-0.14, -0.22, 0.14, 0.22, 0.07), 0.1, 0.02)
    zs("Gold", [(5.9, 0.3), (6.05, 0.48), (6.2, 0.3), (6.35, 0.22)])
    p.loop("Gold", [(math.cos(TAU * i / 28) * 0.5, 0, 6.55 + math.sin(TAU * i / 28) * 0.34) for i in range(28)], 0.11, 8)


def build():
    b = Remake("WarlordCloak", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    foot(p)
    for side in (1, -1):
        fan(p, side)
    lamp(b, p)
    b.shine = dict(
        Primary=(0.45, 0.24),
        Secondary=(0.85, 0.34),
        Accent=(0.95, 0.3),
        Gold=(0.9, 0.34),
        Detail=(0.95, 0.2),
        Red=(0.05, 0.6),
        Hardware=(0.6, 0.5),
        Copper=(0.9, 0.35),
        Ivory=(0.1, 0.4),
    )
    return b
