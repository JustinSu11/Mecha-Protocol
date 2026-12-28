"""Field Splint: a soldier's splinted leg, one faceted thigh shell and four armored splints strapped round the shin bone.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from parts.MilitaryLeg import *  # noqa: F403
from parts.MilitaryLeg import I4, KNEE, ANKLE, HIP, MESHES, XA  # noqa: F401
from parts.MilitaryLeg2 import buckle

GRADE = "Military"
PLAIN = 9000

SHELL = [(2.5, 22.6), (5.3, 17.0), (6.4, 10.5), (5.8, 5.2)]
SHELLW = [2.9, 4.6, 4.2, 2.9]


def mid(z):
    """y of the shin bone at a height."""
    return 1.6 + (z + 2.2) * 3.2 / 15.4


def octagon(q, ch, y, z, wx, wy, h, c=1.5):
    """A strap clamp round all the splints."""
    pts = [(-wx + c, -wy), (wx - c, -wy), (wx, -wy + c), (wx, wy - c), (wx - c, wy), (-wx + c, wy), (-wx, wy - c), (-wx, -wy + c)]
    q.loft(ch, I4, [[(x, y + v, z + dz) for x, v in pts] for dz in (-h / 2, h / 2)])


def thigh(q):
    mount(q)
    drum(q, HIP, 4.9, 2.9)
    guard(q, HIP, 2.9, 2.7, -0.45, 0.85)
    bar(q, "Hardware", (0, -1.2, 19.0), (0, 2.4, 3.6), 2.2, 1.9, 1.9, 1.5)
    side(q, "Hardware", [(-0.2, 21.0), (1.8, 21.2), (5.0, 10.6), (4.6, 5.8), (1.4, 5.8), (-0.2, 13)], -2.5, 2.5, 0.3)
    # the one heavy shell, with a gap under its top piece
    for top, low in ((22.6, 18.4), (17.6, 5.2)):
        line, w = cut(SHELL, SHELLW, top, low)
        armor(q, "Primary", line, w, 1.5, c=0.9)
        line, w = cut(SHELL, SHELLW, top - 0.3, low + 0.3)
        armor(q, "Secondary", line, [x - 0.8 for x in w], 0.9, lift=-1.3)
    y = at(SHELL, 18.0)[0] - 1.0
    cyl(q, "Detail", (-3.9, y, 18.0), (3.9, y, 18.0), 0.55)
    for x in (-1.2, 1.2):
        cyl(q, "Hardware", (x - 0.45, y, 18.0), (x + 0.45, y, 18.0), 0.82, 8)
    for s in (-1, 1):
        y0, n = at(SHELL, 18.0)
        clip_(q, (s * 2.55, y0 - 0.1, 18.15), n)
    # top piece: cover and eye
    cover(q, on(SHELL, 20.2), 3.6, 2.4, "Secondary", 2, 0.35, False)
    ring_eye(q, (0, 2.0, 22.5), (0, 0.45, 1), 0.7, (1, 0, 0))
    # the flat raised plate low on the shell
    for top, low in ((15.8, 6.6),):
        line, w = cut(SHELL, SHELLW, top, low)
        armor(q, "Secondary", line, [2.5, 2.6, 2.1][: len(w)] if len(w) == 3 else [2.4] * len(w), 0.55, lift=0.4, c=0.35)
    stencil(q, on(SHELL, 14.0, 0.4), "07", 2.2, 0.12)
    cover(q, on(SHELL, 9.6, 0.4), 3.4, 3.2, "Primary", 3, 0.35)
    slabc(q, "Accent", on(SHELL, 11.9, 0.4), 4.0, 0.55, 0.18, 0, 0.05)
    for s in (-1, 1):
        for z in (15.0, 12.6, 9.6, 7.4):
            rowz(q, SHELL, s * (3.2 if z > 8 else 2.7), (z,), 0.32)
        rowz(q, SHELL, s * 2.2, (21.6,), 0.3)
        # flanks: a dark olive side shell with a hatch on it
        side(q, "Secondary", [(-1.6, 17.0), (2.4, 17.2), (4.8, 11.0), (4.4, 6.0), (1.2, 5.6), (-1.6, 12.0)], s * 2.9, s * 4.9, 0.4)
        side(q, "Primary", [(-0.8, 15.8), (1.8, 16.0), (3.4, 11.6), (3.0, 8.2), (1.0, 8.0), (-0.8, 12.0)], s * 4.8, s * 5.4, 0.25)
        cover(q, FR((s * 5.4, 1.0, 12.4), (s, 0, 0), (0, -0.24, 1)), 2.0, 3.8, "Secondary", 3, 0.3)
        bolts(q, s * 4.9, [(-1.0, 16.4), (3.7, 12.6), (3.6, 6.9), (1.4, 6.4), (-0.9, 12.0)], 0.3)
        ring_eye(q, (s * 4.0, 0.4, 17.0), (0, -0.2, 1), 0.7)
    # behind: a crossbar, two rams, fins on the bone, hoses
    cyl(q, "Secondary", (-3.3, -4.3, 16.3), (3.3, -4.3, 16.3), 0.5, 8)
    bar(q, "Hardware", (0, -4.2, 16.3), (0, -1.0, 16.4), 1.0, 0.8)
    for s in (-1, 1):
        cyl(q, "Accent", (s * 2.9, -4.3, 16.3), (s * 3.5, -4.3, 16.3), 0.95, 8)
        ram(q, (s * 1.8, -4.4, 15.9), (s * 1.8, -1.2, 4.8), 0.75)
        hose(q, [(s * 3.0, -2.2, 18.0), (s * 3.4, -3.0, 13.4), (s * 3.0, -1.2, 8.6), (s * 2.4, 0.6, 5.4)], 0.34, (0.3, 0.65))
    cyl(q, "Primary", (-3.2, -1.2, 4.8), (3.2, -1.2, 4.8), 0.5, 8)
    bar(q, "Hardware", (0, -1.2, 4.8), (0, 1.8, 5.6), 1.4, 0.7)
    for z, y in ((14.0, -2.1), (12.4, -1.8), (10.8, -1.45), (9.2, -1.1)):
        bar(q, "Detail", (-2.6, y, z), (2.6, y, z), 0.3, 0.55)


def splint_face(q, line, half, out):
    """What sits on the front and back splints: a groove strip, bone tips and bolts."""
    l2, w = cut(line, [half] * len(line), -5.6, -9.0)
    armor(q, "Secondary", l2, [half * 0.55] * len(w), 0.4, out, c=0.2, lift=0.22)
    cover(q, on(line, -12.4, 0.0, 0.0, out), half * 1.45, 3.0, "Secondary", 3, 0.3)
    for z in (line[0][1] - 0.75, line[-1][1] + 0.75):
        slabc(q, "Accent", on(line, z, 0.0, 0.0, out), half * 1.5, 0.7, 0.18, 0, 0.05)
    for s in (-1, 1):
        rowz(q, line, s * (half - 0.55), (-3.4, -6.4, -8.4, -11.4, -13.6), 0.3, out)


def shin(q):
    drum(q, KNEE, 4.3, 2.6)
    guard(q, KNEE, 2.6, 2.6)
    bar(q, "Hardware", (0, 2.6, 0.0), (0, -2.4, -17.2), 2.0, 1.5, 1.6, 1.3)
    # the knee cap
    cap = [(6.1, 4.8), (7.4, 1.6), (6.0, -1.8)]
    armor(q, "Primary", cap, [1.6, 2.8, 2.0], 1.4, c=0.6)
    armor(q, "Secondary", [(6.9, 3.2), (7.62, 1.6), (6.9, -0.1)], [1.0, 1.7, 1.2], 0.4, c=0.25)
    for z, w in ((2.2, 2.0), (1.0, 1.5)):
        slabc(q, "Accent", on(cap, z, 0.22), w, 0.5, 0.18, 0, 0.05)
    bar(q, "Hardware", (0, 3.0, 1.6), (0, 6.2, 1.6), 1.6, 1.1)
    # four splints: front, back and both sides
    front_line = [(mid(z) + d, z) for z, d in ((-2.6, 4.2), (-9.6, 4.9), (-16.8, 4.2))]
    armor(q, "Primary", front_line, [2.0, 2.45, 2.0], 1.5, c=0.7)
    splint_face(q, front_line, 2.1, 1)
    back_line = [(mid(z) - d, z) for z, d in ((-2.6, 3.9), (-9.6, 4.6), (-16.8, 3.9))]
    armor(q, "Secondary", back_line, [2.0, 2.35, 2.0], 1.5, -1, c=0.3)
    # the back splint, the side a player sees from behind: a lighter raised panel with two framed vents, bolts down both edges
    line, w = cut(back_line, [1.1, 1.45, 1.1], -3.5, -15.4)
    armor(q, "Primary", line, w, 0.4, -1, c=0.18, lift=0.24)
    for z in (-6.4, -12.4):
        cover(q, on(back_line, z, 0.24, 0.0, -1), 1.9, 3.0, "Secondary", 3, 0.3)
    slabc(q, "Accent", on(back_line, -16.1, 0.0, 0.0, -1), 2.0, 0.55, 0.22, 0, 0.05)
    for s in (-1, 1):
        for z, x in ((-3.3, 1.55), (-6.4, 1.75), (-9.4, 1.9), (-12.4, 1.75), (-15.4, 1.55)):
            rowz(q, back_line, s * x, (z,), 0.27, -1)
    for s in (-1, 1):
        pts = [(mid(-2.6) - 1.6, -2.6), (mid(-2.6) + 1.6, -2.6), (mid(-9.6) + 2.1, -9.6), (mid(-16.8) + 1.6, -16.8), (mid(-16.8) - 1.6, -16.8), (mid(-9.6) - 2.1, -9.6)]
        side(q, "Primary", pts, s * 2.3, s * 4.6, 0.5)
        for z, ch in ((-7.2, "Secondary"), (-12.4, "Secondary")):
            y = mid(z)
            cover(q, FR((s * 4.6, y, z), (s, 0, 0), (0, 0.2, 1)), 2.2, 2.9, ch, 3, 0.3)
        for z in (-3.6, -15.8):
            side(q, "Accent", [(mid(z) - 1.2, z - 0.35), (mid(z) + 1.2, z - 0.35), (mid(z) + 1.2, z + 0.35), (mid(z) - 1.2, z + 0.35)], s * 4.5, s * 4.8, 0.1)
            bolts(q, s * 4.6, [(mid(z + 1.1), z + 1.1 if z < -10 else z - 1.0)], 0.3)
        # a slim ram in each back corner
        ram(q, (s * 2.7, mid(-2.0) - 2.9, -2.0), (s * 2.5, mid(-16.4) - 2.9, -16.4), 0.55, (0.3, 0.8))
        for z in (-2.0, -16.4):
            bar(q, "Hardware", (s * 2.6, mid(z) - 2.9, z), (s * 0.8, mid(z) - 0.4, z), 0.6, 0.55)
    # three strap clamps with buckles
    for z in (-4.9, -9.9, -15.0):
        y = mid(z)
        octagon(q, "Hardware", y, z, 3.9, 3.7, 1.05)
        out = at(front_line, z)[0]
        side(q, "Hardware", [(out - 0.4, z - 0.5), (out + 0.18, z - 0.5), (out + 0.18, z + 0.5), (out - 0.4, z + 0.5)], -2.7, 2.7, 0.1)
        slabc(q, "Accent", FR((-0.9, out + 0.18, z), (0, 1, 0), (0, 0, 1)), 1.0, 1.35, 0.22, 0, 0.06)
        bolt(q, (1.3, out + 0.18, z), (0, 1, 0), 0.3)
        for s in (-1, 1):
            bolt(q, (s * 3.4, y + 2.95, z), (s, 1, 0), 0.34)
            bolt(q, (s * 3.4, y - 2.95, z), (s, -1, 0), 0.34)


def foot(q):
    drum(q, ANKLE, 2.9, 1.8, 4, 0.8)
    guard(q, ANKLE, 1.8, 1.5, -0.55, 1.0)
    bar(q, "Hardware", (0, -2.4, -19.2), (0, -0.8, -23.2), 1.9, 1.5, 3.0, 2.2)
    # a forked sole: the heel block and two prongs
    side(q, "Hardware", [(-6.6, -25), (1.8, -25), (1.8, -23.0), (-6.4, -23.0), (-7.6, -24.2)], -4.6, 4.6, 0.4)
    side(q, "Hardware", [(-1.0, -22.4), (1.0, -22.0), (1.6, -23.2), (-1.0, -23.4)], -4.0, 4.0, 0.3)
    toe = [(0.2, -19.6), (3.6, -20.7), (7.8, -23.2)]
    for s in (-1, 1):
        side(q, "Hardware", [(1.4, -25), (7.0, -25), (7.9, -24.3), (6.8, -23.2), (1.4, -22.8)], s * 0.7, s * 4.8, 0.3)
        for y in (-4.6, -1.4, 3.4, 5.8):
            side(q, "Secondary", [(y - 0.6, -25), (y + 0.6, -25), (y + 0.8, -24.55), (y - 0.8, -24.55)], s * 0.9, s * 5.05 if y > 1 else s * 4.85, 0.15)
        armor(q, "Primary", toe, [1.7, 2.15, 1.5], 1.6, c=0.7, cx=s * 2.75)
        cover(q, on(toe, -21.7, 0.0, s * 2.75), 2.7, 2.6, "Secondary", 2, 0.3)
        slabc(q, "Accent", on(toe, -22.8, 0.0, s * 2.75), 2.9, 0.6, 0.18, 0, 0.05)
        for dx in (-1.35, 1.35):
            rowz(q, toe, s * 2.75 + dx, (-20.4,), 0.3)
        side(q, "Secondary", [(1.8, -21.8), (5.6, -23.0), (5.6, -23.8), (1.8, -23.8)], s * 4.3, s * 5.3, 0.25)
        bolts(q, s * 5.3, [(2.6, -22.8), (4.6, -23.3)], 0.3)
        # the ankle cheek and heel skirt
        side(q, "Primary", [(-4.2, -19.4), (-1.0, -18.6), (1.2, -21.8), (-4.8, -22.0)], s * 2.0, s * 3.1, 0.25)
        bolts(q, s * 3.1, [(-3.4, -21.0), (-0.6, -21.2)], 0.28)
        side(q, "Secondary", [(-6.0, -23.4), (-4.6, -21.6), (0.6, -21.4), (1.6, -23.6), (-5.4, -24.0)], s * 3.6, s * 5.3, 0.3)
        buckle(q, s * 5.3, -2.0, -22.7, s, 0.95)
        clip_(q, (s * 2.75, 1.7, -19.75), (0, 0.35, 1), (0, 1, -0.35), 0.8)
        # a ram down to each prong
        ram(q, (s * 1.0, 0.2, -18.6), (s * 2.6, 2.6, -20.4), 0.4, ())
    instep = [(-1.0, -18.2), (1.0, -19.0), (2.4, -20.2)]
    armor(q, "Primary", instep, [1.0, 1.4, 1.0], 0.8, c=0.3)
    slabc(q, "Accent", on(instep, -19.0), 2.0, 0.45, 0.16, 0, 0.05)
    heel = [(-1.0, -19.6), (-4.6, -20.6), (-7.5, -23.0)]
    armor(q, "Primary", heel, [2.6, 3.4, 2.6], 1.4, -1, c=0.6)
    cover(q, on(heel, -21.6, 0.0, 0.0, -1), 3.8, 2.4, "Secondary", 3, 0.3, False)
    for s in (-1, 1):
        rowz(q, heel, s * 2.5, (-20.5, -22.2), 0.3, -1)


def build():
    return assemble("MilitaryLeg3", thigh, shin, foot)
