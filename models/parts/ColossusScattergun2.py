"""Titan's Trumpet: a pump shotgun with one flared bronze barrel in a row of ribs, its magazine run through a flywheel pump.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ColossusScattergun import V, bearing, deck, flank
from parts.ColossusScattergun import drum as cut_drum

GRADE = "Colossus"
MUZZLE = (0, 11.9, 1.5)
PAINTS = {
    "Primary": "#7c2c25",
    "Secondary": "#2d5f52",
    "Red": "#356b57",
    "Accent": "#8f6131",
    "Gold": "#c99c48",
    "Hardware": "#17191c",
    "Detail": "#99a0a9",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Red"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffa928"
PLAIN = 9600

Z0 = 1.5
# The bell: (y, radius) from its neck to its lip.
BELL = [(7.2, 0.95), (9.0, 1.12), (10.3, 1.45), (11.55, 1.92)]
# The flywheel of the pump: its axle, on the magazine tube, and how far it reaches.
WY, WZ, WR = 3.7, -1.75, 1.95


def embers(point, _facing):
    heat = min(1, max(0, (flicker(point, 1.0) - 0.25) / 0.5))
    return 0.6 + 0.4 * heat, 0.4 + 0.6 * heat**1.6, 0.2 + 0.8 * heat**3


SHADES = {"Glow": embers}


def drum(p, ch, a, b, r, sides=12, cut=0.12):
    """A closed round piece. Only the big ones get cut edges, which keeps the far model cheap."""
    if r >= 1.2:
        cut_drum(p, ch, a, b, r, sides, cut)
    else:
        p.turned(ch, a, b, [(0, r), (1, r)], min(sides, 10 if r >= 0.8 else 8))


def round_y(p, ch, profile, z, sides=16):
    """A lathed piece along the barrel from (y, radius) points, closed into a ring if the first and last are the same."""
    y0, y1 = min(y for y, _ in profile), max(y for y, _ in profile)
    p.turned(ch, (0, y0, z), (0, y1, z), [((y - y0) / (y1 - y0), r) for y, r in profile], sides)


def band(p, ch, y0, y1, r0, r1, z=Z0, sides=12, c=0.0):
    if c < 0.1:
        round_y(p, ch, [(y0, r0), (y0, r1), (y1, r1), (y1, r0), (y0, r0)], z, sides)
    else:
        round_y(p, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0), (y0, r0)], z, sides)


def radius(y):
    for (a, r), (b, q) in zip(BELL, BELL[1:]):
        if y <= b:
            return r + (q - r) * (y - a) / (b - a)
    return BELL[-1][1]


def trumpet(k, small):
    # The slim barrel and its ribs.
    round_y(k, "Hardware", [(0.3, 0.95), (7.6, 0.95)], Z0, 12)
    for i, y in enumerate((2.1, 3.45, 4.8, 6.0)):
        band(k, "Accent" if i % 2 == 0 else "Primary", y, y + 0.75, 0.8, 1.25, sides=12)
        band(k, "Gold" if i % 2 else "Hardware", y + 0.24, y + 0.51, 1.15, 1.35, sides=12, c=0.05)
    # Two tie rods hold the ribs.
    for x in (-1.08, 1.08):
        drum(k, "Detail", (x, 0.6, Z0), (x, 7.4, Z0), 0.2, 6, 0.05)
    # The bell: bronze outside, black inside, with a gold lip, a gold waist and eight flutes.
    inner = [(y, r - 0.25) for y, r in reversed(BELL)]
    round_y(k, "Accent", BELL + inner + BELL[:1], Z0, 14)
    round_y(k, "Hardware", [(y, r - 0.22) for y, r in BELL] + [(y, r - 0.31) for y, r in reversed(BELL)] + [(BELL[0][0], BELL[0][1] - 0.22)], Z0, 14)
    band(k, "Gold", 11.25, 11.9, 1.7, 2.12, sides=14, c=0.14)
    band(k, "Gold", 9.2, 9.6, radius(9.4) - 0.12, radius(9.4) + 0.22, sides=14)
    band(k, "Primary", 6.9, 7.65, 0.85, 1.32)
    for j in range(8):
        e, t = across(TAU * j / 8 + TAU / 16)
        pts = [e * (radius(y) * 0.99 + 0.02) + V(0, y, Z0) for y in (7.7, 9.0, 10.2, 11.35)]
        k.bent("Gold", pts, [0.22, 0.25, 0.34, 0.44], 0.3, t, 0.07)
        at = e * 1.91 + V(0, 0, Z0)
        k.turned("Detail", at + V(0, 11.7, 0), at + V(0, 12.0, 0), [(0, 0.17), (0.6, 0.17), (1, 0.11)], 6)
    # The fire in the bell, half behind a cross of bars.
    round_y(k, "Glow", [(8.0, 0.15), (10.2, radius(10.2) - 0.25), (10.6, radius(10.2) - 0.27)], Z0, 16)
    round_y(k, "Glow", [(10.6, 0.55), (11.3, 0.3), (11.7, 0.05)], Z0, 10)
    for a in (0, TAU / 4):
        e, t = across(a + TAU / 8)
        r = radius(11.0) - 0.15
        k.bent("Hardware", [e * r + V(0, 10.9, Z0), e * -r + V(0, 10.9, Z0)], [0.3, 0.3], 0.3, t, 0.08)
    round_y(k, "Hardware", [(10.75, 0.5), (10.75, 0.8), (11.05, 0.8), (11.05, 0.5), (10.75, 0.5)], Z0, 12)


def magazine(k, small):
    """The tube under the barrel, from the receiver through the flywheel's hub, with the pump's ribbed forend on its front half."""
    drum(k, "Accent", (0, -5.6, WZ), (0, -0.2, WZ), 0.9, 12, 0.2)
    for y in (-5.3, -3.4, -1.5):
        drum(k, "Hardware", (0, y, WZ), (0, y + 0.5, WZ), 1.1, 12)
        k.slab("Hardware", frame((-0.35, y, -1.5), X, Y), box(0, 0, 0.7, 0.5, 0.1), 0.7, 0.08)
    drum(k, "Detail", (0, -0.4, WZ), (0, 10.3, WZ), 0.55, 10, 0.1)
    drum(k, "Primary", (0, 0.1, WZ), (0, 1.1, WZ), 0.85, 12, 0.15)
    # The forend: the hand piece of a pump gun, in thick dark rings between two brass ends.
    drum(k, "Primary", (0, 6.0, WZ), (0, 9.1, WZ), 0.82, 12, 0.15)
    for i in range(4):
        drum(k, "Hardware", (0, 6.45 + i * 0.6, WZ), (0, 6.8 + i * 0.6, WZ), 1.05, 12, 0.08)
    for y in (6.0, 8.8):
        drum(k, "Gold", (0, y, WZ), (0, y + 0.35, WZ), 1.02, 12, 0.08)
    # The end cap, and the band that ties the tube to the neck of the bell.
    drum(k, "Gold", (0, 10.1, WZ), (0, 10.75, WZ), 0.78, 12, 0.18)
    drum(k, "Hardware", (0, 9.45, WZ), (0, 9.95, WZ), 0.8, 12, 0.08)
    k.slab("Hardware", frame((-0.22, 9.45, WZ + 0.5), X, Y), box(0, 0, 0.44, 0.5, 0.08), Z0 - radius(9.7) + 0.2 - (WZ + 0.5), 0.08)


def flywheel(k, p, small):
    hub = V(0, WY, WZ)
    for s in (1, -1):
        # A rim on each side of the tube.
        k.turned("Accent", (s * 0.72, WY, WZ), (s * 1.22, WY, WZ), [(0, 1.4), (0, WR - 0.1), (0.25, WR), (1, WR - 0.1), (1, 1.4), (0, 1.4)], 16)
        drum(k, "Gold", (s * 0.6, WY, WZ), (s * 1.55, WY, WZ), 0.62, 10)
        drum(p, "Detail", (s * 1.5, WY, WZ), (s * 1.95, WY, WZ), 0.3, 8)
        for j in range(6):
            a = TAU * j / 6 + 0.25
            d = V(0, math.cos(a), math.sin(a))
            k.bent("Gold", [hub + d * 0.45 + V(s * 0.95, 0, 0), hub + d * 1.55 + V(s * 0.95, 0, 0)], [0.34, 0.34], 0.34, V(0, -d.z, d.y), 0.08)
            at = hub + d * 1.66
            k.turned("Detail", at + V(s * 1.1, 0, 0), at + V(s * 1.38, 0, 0), [(0, 0.16), (0.6, 0.16), (1, 0.11)], 6)
        # A fork holds the axle: one leg from the receiver, one from the barrel.
        for y, z in ((0.0, -0.3), (6.1, 0.55)):
            k.bent("Primary", [V(s * 1.45, y, z), V(s * 1.45, WY, WZ)], [0.55, 0.45], 0.3, (0, 0, 1), 0.08)
        k.slab("Hardware", frame((min(s * 0.5, s * 1.65), 5.85, 0.4), X, Y), box(0, 0, 1.15, 0.55, 0.1), 0.45, 0.08)
        # The rod from the wheel to the forend.
        pin = hub + V(s * 1.45, 1.15, -0.55)
        k.bent("Detail", [pin, V(s * 1.15, 6.3, WZ)], [0.4, 0.36], 0.26, (0, 0, 1), 0.07)
        drum(k, "Hardware", (s * 1.2, pin.y, pin.z), (s * 1.75, pin.y, pin.z), 0.34, 8)
        drum(k, "Hardware", (s * 0.7, 6.3, WZ), (s * 1.4, 6.3, WZ), 0.34, 8)
    # Teeth between the two rims, and the fire around the tube.
    for j in range(10):
        a = TAU * j / 10
        d = V(0, math.cos(a), math.sin(a))
        k.bent("Hardware", [hub + d * 1.45, hub + d * (WR + 0.04)], [0.45, 0.38], 1.5, V(0, -d.z, d.y), 0.08)
    k.turned("Glow", (-0.45, WY, WZ), (0.45, WY, WZ), [(0, 0.95), (1, 0.95)], 10)
    drum(k, "Hardware", (0, WY - 0.6, WZ), (0, WY + 0.6, WZ), 0.8, 10)


def shell(p, at, long=3.8, r=0.6):
    """A shell that stands in the saddle: a short brass head with its rim at the bottom, a long green case and a crimped end."""
    at, up = V(*at), V(0, 0, 1)
    p.turned("Gold", at, at + up * long * 0.25, [(0, r), (0, r * 1.14), (0.25, r * 1.14), (0.27, r), (1, r)], 8)
    p.turned("Red", at + up * long * 0.23, at + up * long * 0.93, [(0, r * 0.95), (1, r * 0.95)], 8)
    p.turned("Red", at + up * long * 0.91, at + up * long, [(0, r * 0.95), (1, r * 0.66)], 8)


def receiver(k, p, small):
    body = [(-8.7, -0.9), (-7.7, -1.5), (-0.6, -1.5), (0.4, -0.6), (0.4, 3.0), (-0.6, 3.7), (-7.5, 3.7), (-8.7, 2.8)]
    flank(k, "Hardware", -3.3, 1, body, 6.6, 0.3)
    for s in (1, -1):
        # The frame of the shell saddle, and the front cheek under the bearing.
        flank(k, "Primary", 3.15, s, [(-8.55, -0.7), (-7.7, -1.3), (-2.45, -1.3), (-2.45, 3.4), (-7.5, 3.4), (-8.55, 2.6)], 0.55, 0.2)
        flank(k, "Primary", 3.15, s, [(-2.15, -1.3), (-0.6, -1.3), (0.2, -0.5), (0.2, 2.9), (-0.6, 3.5), (-2.15, 3.5)], 0.55, 0.2)
        for i in range(4):
            shell(k, (s * 4.55, -7.55 + i * 1.45, -0.8))
        # The saddle: a bar behind the shells, and one strap across their front between two posts.
        for z in (-0.3, 2.2):
            flank(k, "Hardware", 3.6, s, box(-8.5, z - 0.3, -2.6, z + 0.3, 0.12), 0.5, 0.1)
        flank(k, "Hardware", 5.02, s, box(-8.45, 0.75, -2.55, 1.35, 0.12), 0.36, 0.1)
        for y in (-8.35, -2.65):
            flank(k, "Accent", 3.6, s, box(y - 0.22, 0.6, y + 0.22, 1.5, 0.12), 1.85, 0.12)
        for y in (-6.6, -4.4):
            at = V(s * 5.3, y, 1.05)
            k.turned("Detail", at, at + V(s * 0.28, 0, 0), [(0, 0.17), (0.6, 0.17), (1, 0.11)], 6)
    # Top and bottom: stepped armor with fire slits and vents, and three piston valves as on a trumpet.
    for q, z in ((1, 3.6), (-1, -1.4)):
        for y0, y1 in ((-8.0, -5.9), (-1.6, 0.1)):
            deck(k, "Primary", z, q, box(-2.9, y0, 2.9, y1, 0.45), 0.5, 0.18)
            for x in (-2.3, 2.3):
                for y in (y0 + 0.4, y1 - 0.4):
                    small.bolt(frame((x, y, z + q * 0.5), X, (0, q, 0)), 0, 0, 0, 0.2)
            for x in (-0.95, 0.35):
                deck(p, "Glow", z + q * 0.4, q, box(x, y0 + 0.4, x + 0.6, y1 - 0.4, 0.1), 0.22, 0.04)
        # The steps between the two plates: a vent beside the back valve, a loading port beside the front one.
        for x0, x1, y0, y1 in ((0.0, 2.9, -5.75, -3.55), (-2.9, -0.9, -3.95, -1.75)):
            k.slab("Primary", frame((0, 0, z - 0.1 if q > 0 else z - 0.32), X, Y), box(x0, y0, x1, y1, 0.3), 0.42, 0.12)
        for i in range(3):
            k.slab("Hardware", frame((0.95, -5.4 + i * 0.6, z + q * 0.28 - 0.1), X, Y), box(0, 0, 1.6, 0.3, 0.06), 0.2, 0.05)
        k.slab("Accent", frame((-2.55, -3.6, z + q * 0.3 - 0.12), X, Y), box(0, 0, 1.3, 1.5, 0.25), 0.24, 0.08)
        k.slab("Hardware", frame((-2.25, -3.35, z + q * 0.45 - 0.1), X, Y), box(0, 0, 0.7, 1.0, 0.2), 0.2, 0.05)
        for x, y in ((-1.7, -4.9), (0, -3.7), (1.7, -2.5)):
            top = 1.45 if q > 0 else 1.6
            foot = V(x, y, z - q * 0.2)
            up = V(0, 0, q)
            drum(k, "Gold", foot, foot + up * (top - 0.1), 0.62, 10)
            drum(small, "Hardware", foot, foot + up * 0.45, 0.85, 10)
            drum(k, "Accent", foot + up * (top - 0.45), foot + up * (top - 0.05), 0.76, 10)
            drum(small, "Detail", foot + up * (top - 0.1), foot + up * (top + 0.25), 0.28, 8, 0.06)
            drum(k, "Detail", foot + up * (top + 0.15), foot + up * (top + 0.45), 0.55, 8, 0.08)
        # The crooked pipe that joins the valves.
        k.horn("Accent", [V(-1.7, -4.9, z + q * 0.9), V(-0.6, -5.7, z + q * 0.75), V(1.2, -5.0, z + q * 0.65), V(1.7, -2.5, z + q * 0.6)], [0.3, 0.3, 0.3], 6)
    front(k, small)
    breech(k, small)


def front(k, small):
    """The face of the receiver: a stepped collar around the barrel's root, cheeks that carry the bearings, a port and vents."""
    drum(k, "Primary", (0, 0.2, Z0), (0, 0.95, Z0), 2.1, 14, 0.18)
    drum(k, "Gold", (0, 0.75, Z0), (0, 1.3, Z0), 1.65, 14, 0.12)
    drum(k, "Hardware", (0, 1.15, Z0), (0, 1.7, Z0), 1.25, 12, 0.1)
    for j in range(6):
        e, _ = across(TAU * j / 6)
        at = e * 1.86 + V(0, 0, Z0)
        k.turned("Detail", at + V(0, 0.9, 0), at + V(0, 1.18, 0), [(0, 0.17), (0.6, 0.17), (1, 0.11)], 6)
    for s in (1, -1):
        # The cheek runs forward under the bearing.
        flank(k, "Primary", 2.3, s, [(-0.3, -1.3), (1.0, -1.3), (2.0, -0.4), (2.0, 2.4), (1.0, 3.3), (-0.3, 3.3)], 1.25, 0.22)
        x0 = min(s * 2.45, s * 3.35)
        for z in (-0.65, 2.45):
            k.slab("Hardware", frame((x0, 1.75, z - 0.18), X, Y), box(0, 0, 0.9, 0.45, 0.08), 0.36, 0.07)
        k.slab("Accent", frame((x0, 0.35, 3.15), X, Y), box(0, 0, 0.9, 0.9, 0.2), 0.3, 0.08)
    # Over the collar a sight rib, under it the socket of the magazine.
    k.slab("Accent", frame((-0.7, 0.0, 3.4), X, Y), box(0, 0, 1.4, 0.9, 0.2), 0.45, 0.12)
    k.slab("Hardware", frame((-1.6, -0.2, -1.35), X, Y), box(0, 0, 3.2, 0.95, 0.2), 0.75, 0.15)


def breech(k, small):
    """A flat breech plate in two steps, with a latch bar across it."""
    def plate(ch, y, pts, deep):
        k.slab(ch, frame((0, y, 0), X, Z), pts, deep, 0.14)

    plate("Primary", -8.55, box(-3.2, -0.9, 3.2, 2.95, 0.8), 0.45)
    plate("Hardware", -8.9, box(-2.4, -0.45, 2.4, 2.5, 0.5), 0.4)
    plate("Gold", -9.1, box(-2.0, 0.7, 2.0, 1.35, 0.2), 0.3)
    for z in (0.05, 1.85):
        k.slab("Primary", frame((0, -9.0, z), X, Z), box(-1.7, 0, 1.7, 0.35, 0.1), 0.25, 0.06)
    for x in (-1.5, 1.5):
        drum(k, "Accent", (x, -9.25, 1.02), (x, -9.0, 1.02), 0.3, 8, 0.05)
    for x in (-2.75, 2.75):
        for z in (-0.3, 2.35):
            drum(k, "Detail", (x, -9.15, z), (x, -8.95, z), 0.22, 6, 0.05)


def build():
    b = Remake("ColossusScattergun2", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    k = b.node("keep", soft=0)
    small = b.node("small", soft=0, ornament=True)
    trumpet(k, small)
    magazine(k, small)
    flywheel(k, p, small)
    receiver(k, p, small)
    bearing(k, small, 3.4, rim="Gold")
    return b
