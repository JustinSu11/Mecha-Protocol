"""Cutthroat: a midnight-steel leg with a black-steel wolf's head on its knee that holds a great silver crescent blade in its jaws.

The crescent is a saif's curve (https://www.metmuseum.org/art/collection/search?q=saif), the head a grey wolf's
(https://en.wikipedia.org/wiki/Wolf). The bent mech leg follows the digitigrade legs of Phantom Brigade
(https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online
(https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18),
sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.WarlordLeg import (ANKLE, HIP, KNEE, MESHES, Xv, Yv, Zv, blade, collar, cords, core, disc, drum, fire, hose, make, plate,
                              ram, rivet_, rod, stud, turned, STEPS)

GRADE = "Warlord"
PAINTS = dict(
    Primary="#2f3b6e",  # midnight steel
    Secondary="#24242d",  # black steel
    Accent="#c6ccd9",  # silver
    Hardware="#121318",
    Detail="#5d6371",
    Glow="#5a50ff",
)
GLOW = "#5a50ff"
PLAIN = 10500


def violet(point):
    return [(0.03, 0.01, 0.2), (0.08, 0.05, 0.55), (0.2, 0.14, 0.95), (0.4, 0.3, 1.0), (0.75, 0.7, 1.0)], fire(point)[1]


SHADES = {f"Glow.{cap}": lit(GLOW, violet) for cap in ("Thigh", "Shin", "Foot")}
V = Vector


def fang(p, root, way, long, r, ch="Accent", bend=(0, 0, 0)):
    root, way = V(root), V(way).normalized()
    mid = root + way * long * 0.55 + V(bend) * 0.3
    pipe(p.far, ch, [root, mid, root + way * long + V(bend)], lambda t: max(0.04, r * (1 - t)), 5, 1)


def pelt(p, place, u, v, a, b, thick, ridge, lift):
    """A pointed lock of fur in steel, lying on a lame: a silver one with a midnight one on it. The far model has it too."""
    def surf(q):
        return thick + ridge * max(0, 1 - abs(q) / 0.78)

    for ch, grow, up in (("Accent", 0.07, lift * 0.45), ("Primary", 0.0, lift)):
        rings = []
        for dv, k in ((-b - grow, 0.06), (-b * 0.15, 1.0), (b + grow, 0.82)):
            half = a * k + grow
            rings.append([tuple(place(q, v + dv, d)) for q, d in ((u - half, thick - 0.55), (u - half, surf(u - half) + up), (u, surf(u) + up + 0.12),
                                                                  (u + half, surf(u + half) + up), (u + half, thick - 0.55))])
        p.far.loft(ch, FLAT, rings)


def thigh(p):
    drum(p, HIP, 2.5, 3.2)
    core(p, [(0, 0.3, 17.4), (0, 1.5, 13.0), (0, 2.3, 8.4), (0, 2.6, 4.0)], [1.5, 2.3, 2.2, 1.2], 5)

    # The front: a narrow keel of four lames, each with a silver edge along its spine.
    for i, (at, up, w, h, shape) in enumerate((
        ((0, 3.0, 20.1), (0, -0.5, 1), 4.4, 4.4, [0.75, 1.0, 0.9, 0.55]),
        ((0, 4.3, 16.1), (0, -0.26, 1), 6.0, 4.4, [0.8, 1.0, 1.0, 0.82]),
        ((0, 4.7, 11.8), (0, -0.08, 1), 5.4, 4.4, [0.75, 0.95, 1.0, 0.9]),
        ((0, 4.5, 8.5), (0, 0.04, 1), 4.0, 2.9, [0.35, 0.7, 0.95, 1.0]),
    )):
        out = V((0, up[2], -up[1]))
        place = plate(p, "Primary", at, up, out, w, h, shape, 0.5, 0.8, rivets=False, ridge=1.0)
        for side_ in (-1, 1):
            pelt(p, place, side_ * 0.47, 0.34, 0.27, 0.46, 0.8, 1.0, 0.55)
            pelt(p, place, side_ * 0.47, -0.3, 0.23, 0.42, 0.8, 1.0, 0.36)
            stud(p, place(side_ * 0.47, 0.5, 1.55), out, 0.34)
            stud(p, place(side_ * 0.82, -0.62, 0.72), out, 0.3)
        blade(p, "Accent", [place(0, -0.98, 1.9), place(0, 0, 2.05), place(0, 0.85, 1.8)], [0.2, 0.42, 0.1], 0.3, Xv, None)
    for z, y in ((18.0, 2.0), (13.9, 3.0), (9.9, 3.2)):
        turned(p, "Hardware", (-2.3, y, z), (2.3, y, z), [(0, 0.45), (0.04, 0.6), (0.96, 0.6), (1, 0.45)], 6, 16)

    # Flanks: black wing plates with silver daggers, and the two curved struts behind them.
    for s in (-1, 1):
        out = Xv * s
        guard = plate(p, "Primary", (s * 3.5, -0.8, 17.0), Zv - Yv * 0.12, out, 6.4, 9.0, [0.08, 0.45, 0.8, 1.0, 0.7], 0.1, 0.75, "Accent", True, 0.35)
        disc(p, (s * 4.6, HIP.y, HIP.z), out, 1.5, bolts=6)
        for u, v in ((-0.72, 0.55), (0.72, 0.55), (-0.45, -0.66), (0.45, -0.66)):
            stud(p, guard(u, v, 0.72), out, 0.4)
        for u, long in ((-0.5, 2.8), (0.05, 3.8), (0.6, 2.8)):
            top = guard(u, -0.12, 1.15)
            blade(p, "Accent", [top, top + V((0, -0.3, -long * 0.55)), top + V((-s * 0.3, -0.9, -long))], [0.42, 0.36, 0.04], 0.25, out, None)
        low = plate(p, "Secondary", (s * 3.3, 1.0, 9.4), Zv + Yv * 0.22, out, 3.8, 6.0, [0.2, 0.7, 1.0, 0.85], 0.15, 0.65, "Accent", True, 0.3, 0.3)
        cords(p, low, 0.2, 0.75, (-0.4, 0.4), 0.65)
        strut = [(s * 2.3, -2.4, 18.0), (s * 3.0, -3.5, 14.0), (s * 2.7, -2.4, 9.0), (s * 2.0, 0.4, 3.6)]
        pipe(p.far, "Hardware", strut, 0.72, 5, 2)
        pipe(p.trim, "Hardware", strut, 0.8, 14, 6)
        for i in range(1, 6):
            a, b = V(strut[min(i // 2, 2)]), V(strut[min(i // 2, 2) + 1])
            collar(p, a.lerp(b, 0.25 + 0.5 * (i % 2)), b - a, 1.05, 0.35)
        hose(p, [(s * 1.4, -2.6, 18.6), (s * 1.6, -3.6, 12.6), (s * 1.3, -2.2, 6.8), (s * 1.5, 0.2, 3.0)], 0.3)
        rod(p, (s * 2.4, 0.4, 11.0), (s * 3.5, 0.9, 10.4), 0.4, clamps=False)
        rod(p, (s * 2.2, 0.0, 17.4), (s * 3.7, -0.6, 17.0), 0.45, clamps=False)

    # The back: a black spine of three small lames, and the ram.
    for at, up, w, h in (((0, -3.6, 17.8), (0, 0.16, 1), 3.8, 4.2), ((0, -3.9, 13.4), (0, -0.04, 1), 3.4, 4.0)):
        out = V((0, -up[2], up[1]))
        place = plate(p, "Secondary", at, up, out, w, h, [0.4, 1.0, 0.8], 0.4, 0.7, ridge=0.55)
        fang(p, place(0, 0.1, 1.1), (0, -0.5, -1), 2.6, 0.5)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 1.0, 2.6, 0)), place(s * 0.4, 0, 0.1), 0.35, clamps=False)
    turned(p, "Detail", (-2.0, -4.0, 10.4), (2.0, -4.0, 10.4), [(0, 0.55), (0.08, 0.8), (0.92, 0.8), (1, 0.55)], 8, 18)
    for s in (-1, 1):
        ram(p, (s * 1.1, -4.0, 10.4), (s * 1.1, -0.8, 3.4), 0.65)
    turned(p, "Detail", (-2.3, -0.8, 3.4), (2.3, -0.8, 3.4), [(0, 0.5), (0.08, 0.7), (0.92, 0.7), (1, 0.5)], 8, 18)
    rod(p, (0, -3.8, 10.8), (0, -1.6, 12.6), 0.6, clamps=False)


def rings_y(q, ch, rows):
    """A loft along y: (y, half width, top z, bottom z, z of the sides)."""
    rings = []
    for y, w, top, low, mid in rows:
        rings.append([(-w * 0.7, y, low), (-w, y, mid), (-w * 0.75, y, mid + (top - mid) * 0.75), (0, y, top),
                      (w * 0.75, y, mid + (top - mid) * 0.75), (w, y, mid), (w * 0.7, y, low), (0, y, low - 0.1)])
    q.loft(ch, FLAT, rings)


def wolf(p):
    """The head, drawn small and grown about the middle of its skull: far enough to the sides to show past the knee's bosses."""
    centre = V((0, 4.6, 2.0))
    grow = Matrix.Translation(centre) @ Matrix.Diagonal((1.35, 1.0, 1.2, 1)) @ Matrix.Translation(-centre)
    with p.far.placed(grow), p.trim.placed(grow), p.main.placed(grow):
        head(p)


def head(p):
    # Skull, brow and the long muzzle that hangs forward and down.
    rings_y(p.main, "Primary", [(2.6, 2.3, 4.4, -0.2, 1.8), (4.0, 2.9, 5.3, 0.3, 2.4), (5.2, 2.4, 4.8, 0.3, 2.0),
                                (6.0, 1.5, 3.4, -0.2, 1.3), (7.2, 1.05, 2.4, -0.7, 0.6), (7.9, 0.7, 1.5, -0.5, 0.4)])
    spun(p.far, "Hardware", (0, 7.6, 0.9), (0, 7.98, 0.75), [(0, 0.62), (1, 0.4)], 8)  # the nose
    for s in (-1, 1):
        # A silver line over the muzzle, the eye and its brow.
        blade(p, "Accent", [(s * 0.55, 7.6, 2.0), (s * 1.0, 6.1, 3.5), (s * 2.3, 5.2, 4.7), (s * 3.3, 3.2, 5.4)], [0.18, 0.4, 0.5, 0.05], 0.35, (s, 0.3, 0), None)
        out = V((s * 0.82, 0.55, 0.15)).normalized()
        e = V((s * 2.25, 5.35, 2.7))
        turned(p, "Hardware", e - out * 0.5, e + out * 0.35, [(0, 1.0), (1, 0.85)], 10, 24)
        turned(p, "Glow", e + out * 0.2, e + out * 0.7, [(0, 0.6), (0.6, 0.5), (1, 0.15)], 8, 18)
        # Ears.
        blade(p, "Primary", [(s * 2.2, 3.6, 4.2), (s * 2.8, 2.8, 6.0), (s * 3.1, 1.6, 8.0)], [1.1, 0.75, 0.04], 0.45, (s * 0.6, 0.8, 0), "Accent", 1)
        # The ruff: locks of steel that stream back from the cheek.
        for k, (z, tip) in enumerate(((3.9, (0.0, 5.0)), (3.2, (-0.9, 3.4)), (-0.9, (0.2, -2.6)))):
            blade(p, "Accent" if k == 1 else "Secondary", [(s * 2.4, 3.8, z), (s * (3.2 - k * 0.1), 2.2, z - 0.1), (s * 3.4, tip[0], tip[1])], [0.75, 0.6, 0.04], 0.35, Xv * s, None)
        # Upper fangs.
        for y, long in ((7.2, 1.8), (5.6, 1.4)):
            fang(p, (s * (0.75 if y > 7 else 1.0), y, -0.2 if y > 6 else 0.4), (s * 0.12, -0.15, -1), long, 0.5)
        # The lower jaw and its teeth.
        pipe(p.far, "Secondary", [(s * 2.0, 3.0, 0.6), (s * 1.6, 4.4, -2.0), (s * 1.0, 6.2, -2.9)], lambda t: 0.75 - 0.35 * t, 6, 2)
        for y, z, long in ((5.8, -2.45, 1.5), (4.4, -1.6, 1.1)):
            fang(p, (s * 1.15, y, z), (-s * 0.05, 0.1, 1), long, 0.46)
        rod(p, KNEE + V((s * 1.4, 0, 1.0)), (s * 1.6, 3.6, 2.2), 0.45, clamps=False)
    rivet_(p, (0, 4.4, 5.3), (0, 0.3, 1), 0.5)


def shin(p):
    drum(p, KNEE, 2.2, 3.15)
    wolf(p)
    core(p, [(0, 1.4, -3.4), (0, 0.8, -7.0), (0, -0.6, -11.6), (0, -1.9, -15.6)], [1.3, 2.0, 1.8, 1.0], 13)

    # The crescent: one blade from the brow up past the thigh, one from between the jaws down to the ankle.
    blade(p, "Accent", [(0, 5.2, 4.6), (0, 5.9, 6.4), (0, 5.2, 8.2), (0, 3.4, 10.4)], [0.75, 0.85, 0.6, 0.04], 0.55, Xv, None, 3)
    main = [(0, 4.4, -0.6), (0, 6.2, -3.4), (0, 6.45, -7.0), (0, 5.2, -11.4), (0, 2.8, -15.0), (0, 0.2, -17.6)]
    path = blade(p, "Accent", main, [0.7, 1.3, 1.55, 1.35, 0.9, 0.3], 0.6, Xv, None, 3)
    # Its black back edge, and collars where the shin holds it.
    heart, back = V((0, 0.5, -8.0)), []
    for i in range(2, len(path) - 1, 2):
        n = Xv.cross(path[i + 1] - path[i - 1]).normalized()
        if n.dot(heart - path[i]) < 0:
            n = -n
        x = i / (len(path) - 1) * 5
        k = min(int(x), 4)
        wides = (0.7, 1.3, 1.55, 1.35, 0.9, 0.3)
        back.append(path[i] + n * (wides[k] + (wides[k + 1] - wides[k]) * (x - k)) * 0.95)
    pipe(p.far, "Secondary", back, 0.4, 4, 1)
    for z, y in ((-6.6, 6.55), (-12.6, 4.45)):
        turned(p, "Hardware", (-0.95, y, z), (0.95, y, z), [(0, 0.6), (0.1, 0.8), (0.9, 0.8), (1, 0.6)], 8, 20)
        for s in (-1, 1):
            disc(p, (s * 0.85, y, z), (s, 0, 0), 0.6, bolts=5)
        rod(p, (0, y - 0.4, z), (0, 1.4 - max(-z - 6, 0) * 0.3, z + 0.3), 0.55, clamps=False)

    for s in (-1, 1):
        a, b = KNEE + V((s * 2.4, -0.8, -1.4)), ANKLE + V((s * 2.1, 0.2, 1.4))
        spun(p.far, "Hardware", a, b, [(0, 0.7), (1, 0.7)], 6)
        for t in (0.22, 0.5, 0.78):
            collar(p, a.lerp(b, t), b - a, 1.0)
        hose(p, [(s * 1.5, 0.0, -0.4), (s * 1.9, -2.0, -5.4), (s * 1.7, -3.0, -11.0), (s * 1.3, -3.0, -16.4)], 0.32)
        # Narrow keeled greaves on the flanks, with a silver dagger down each.
        out = Xv * s
        side = plate(p, "Primary", (s * 2.9, 1.5, -8.0), Zv + Yv * 0.32, out, 3.8, 9.0, [0.15, 0.55, 0.85, 1.0, 0.7], 0.2, 0.7, "Accent", True, 0.5, 0.35)
        blade(p, "Accent", [side(0, 0.85, 1.35), side(0, 0, 1.45), side(0, -0.95, 1.0)], [0.2, 0.55, 0.04], 0.28, out, None)
        cords(p, side, 0.2, 0.65, (-0.6, 0.6), 0.7)
        for t in (0.5, -0.4):
            rod(p, on_shin(0.45 - t * 0.3) + Xv * s * 2.0, side(0, t, 0.1), 0.35, clamps=False)

    # The calf: black lames with silver hooks.
    for at, up, w, h in (((0, -2.9, -5.6), (0, 0.3, 1), 4.6, 5.2), ((0, -3.6, -10.6), (0, -0.05, 1), 4.0, 4.6)):
        out = V((0, -up[2], up[1]))
        place = plate(p, "Secondary", at, up, out, w, h, [0.35, 0.8, 1.0, 0.7], 0.5, 0.7, ridge=0.6)
        cords(p, place, -0.8, -0.3, (-0.5, 0.5), 0.7)
        fang(p, place(0, 0.3, 1.2), (0, -0.6, -1), 3.0, 0.55, bend=(0, -0.2, 0.3))
        for s in (-1, 1):
            rod(p, V(at) + V((s * 1.2, 2.4, 0)), place(s * 0.4, 0, 0.1), 0.35, clamps=False)

    turned(p, "Detail", (-1.9, -3.8, -12.8), (1.9, -3.8, -12.8), [(0, 0.55), (0.08, 0.8), (0.92, 0.8), (1, 0.55)], 8, 18)
    for s in (-1, 1):
        ram(p, (s * 1.05, -3.8, -12.8), (s * 1.05, -4.2, -17.8), 0.58)
    turned(p, "Detail", (-1.7, -4.2, -17.8), (1.7, -4.2, -17.8), [(0, 0.5), (0.08, 0.68), (0.92, 0.68), (1, 0.5)], 8, 18)
    spun(p.far, "Hardware", (0, -4.2, -17.8), (0, -2.6, -18.5), [(0, 0.7), (1, 0.7)], 6)
    spun(p.far, "Hardware", (0, -1.2, -12.0), (0, -3.8, -12.8), [(0, 0.6), (1, 0.6)], 6)


def on_shin(t):
    return KNEE.lerp(ANKLE, t)


def foot(p):
    drum(p, ANKLE, 1.85, 2.9)
    core(p, [(0, -1.6, -20.0), (0, 0.2, -21.6), (0, 2.2, -22.8)], [1.1, 1.5, 0.8], 19)
    # The long blade of a foot: a black sole, three keeled lames and a silver point.
    p.far.loft("Hardware", FLAT, [[(-w, y, -25), (w, y, -25), (w * 0.8, y, top), (-w * 0.8, y, top)]
                                  for y, w, top in ((-2.6, 1.5, -23.0), (0.6, 2.3, -23.1), (4.2, 1.7, -23.6), (6.2, 0.9, -24.1))])
    for at, up, w, h in (((0, 0.2, -21.3), (0, -0.85, 0.5), 4.6, 3.8), ((0, 3.3, -22.9), (0, -0.93, 0.36), 3.8, 3.8)):
        out = V((0, -up[1], up[2])) if False else V((0, up[2], -up[1]))
        place = plate(p, "Primary", at, up, out, w, h, [0.6, 1.0, 0.85], 0.55, 0.6, "Accent", True, 0.5, 0.25)
        cords(p, place, -0.5, 0.5, (-0.55, 0.55), 0.6)
    blade(p, "Accent", [(0, 4.4, -23.0), (0, 6.3, -23.7), (0, 7.9, -24.7)], [0.85, 0.6, 0.05], 0.8, Xv, None)
    for s in (-1, 1):
        f = face((s * 2.0, -1.0, -22.0), (0, -s, 0), Z, (s, 0, 0))
        p.main.slab("Secondary", f, [(-2.2, -1.4), (-0.4, -2.2), (2.2, -1.6), (1.2, 1.4), (-0.9, 1.6)], 0.7, 0.18)
        disc(p, (s * 2.65, -0.9, -22.0), Xv * s, 0.85, bolts=6)
        # A side blade on each flank, and its arm.
        rod(p, (s * 2.4, -0.2, -22.6), (s * 4.2, 0.6, -23.2), 0.6, clamps=False)
        blade(p, "Accent", [(s * 4.3, -1.6, -22.6), (s * 4.7, 1.8, -23.2), (s * 4.5, 4.8, -24.8)], [0.75, 0.75, 0.05], 0.45, (s, 0, 0.3), None)
        disc(p, (s * 4.45, 0.4, -23.0), Xv * s, 0.7, bolts=5)
    # The thin high heel.
    pipe(p.far, "Hardware", [(0, -3.2, -20.2), (0, -5.2, -21.6), (0, -6.2, -23.0)], 0.8, 6, 1)
    blade(p, "Accent", [(0, -4.4, -20.6), (0, -6.2, -22.2), (0, -6.9, -25.0)], [0.8, 0.65, 0.05], 0.55, Xv, None)
    turned(p, "Secondary", (-1.2, -5.6, -22.0), (1.2, -5.6, -22.0), [(0, 0.55), (0.1, 0.75), (0.9, 0.75), (1, 0.55)], 8, 18)


def build():
    return make("WarlordLeg2", (thigh, shin, foot), PAINTS, "Accent")
