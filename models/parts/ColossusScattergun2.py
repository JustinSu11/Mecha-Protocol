"""Titan's Trumpet: one flared bronze barrel in a row of thick ribs, with a pump underneath as big as a flywheel.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ColossusScattergun import V, bearing, cartridge, deck, drum, flank

GRADE = "Colossus"
MUZZLE = (0, 11.9, 1.5)
PAINTS = {
    "Primary": "#9c3628",
    "Secondary": "#2f7a66",
    "Red": "#2f8a70",
    "Accent": "#bd7430",
    "Gold": "#ebb445",
    "Hardware": "#17191c",
    "Detail": "#a7adb5",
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
BELL = [(7.2, 1.5), (8.4, 1.62), (9.4, 1.95), (10.3, 2.45), (11.0, 2.95), (11.55, 3.3)]
# The flywheel of the pump: its axle and how far it reaches.
WY, WZ, WR = 4.7, -2.55, 2.4


def embers(point, _facing):
    heat = min(1, max(0, (flicker(point, 1.0) - 0.25) / 0.5))
    return 0.6 + 0.4 * heat, 0.4 + 0.6 * heat**1.6, 0.2 + 0.8 * heat**3


SHADES = {"Glow": embers}


def round_y(p, ch, profile, z, sides=16):
    """A lathed piece along the barrel from (y, radius) points, closed into a ring if the first and last are the same."""
    y0, y1 = min(y for y, _ in profile), max(y for y, _ in profile)
    p.turned(ch, (0, y0, z), (0, y1, z), [((y - y0) / (y1 - y0), r) for y, r in profile], sides)


def band(p, ch, y0, y1, r0, r1, z=Z0, sides=14, c=0.12):
    round_y(p, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0), (y0, r0)], z, sides)


def radius(y):
    for (a, r), (b, q) in zip(BELL, BELL[1:]):
        if y <= b:
            return r + (q - r) * (y - a) / (b - a)
    return BELL[-1][1]


def trumpet(k, small):
    # The barrel and its thick ribs.
    round_y(k, "Hardware", [(0.6, 1.25), (7.6, 1.25)], Z0, 12)
    for i, y in enumerate((1.5, 2.95, 4.4, 5.85)):
        band(k, "Accent" if i % 2 == 0 else "Primary", y, y + 0.85, 1.15, 1.92)
        band(k, "Gold" if i % 2 else "Hardware", y + 0.27, y + 0.58, 1.8, 2.05, c=0.06)
        for j in range(6):
            e, t = across(TAU * j / 6 + 0.52)
            small.bolt(face(e * 2.06 + V(0, y + 0.42, Z0), t, Y, e), 0, 0, 0, 0.13)
    # Four tie rods hold the ribs.
    for j in range(4):
        e, _ = across(TAU * j / 4 + TAU / 8)
        drum(k, "Detail", e * 1.72 + V(0, 0.8, Z0), e * 1.72 + V(0, 7.4, Z0), 0.24, 6, 0.06)
    # The bell: bronze outside, black inside, with a gold lip, a gold waist and eight flutes.
    outer = BELL
    inner = [(y, r - 0.3) for y, r in reversed(BELL)]
    round_y(k, "Accent", outer + inner + outer[:1], Z0, 16)
    round_y(k, "Hardware", [(y, r - 0.27) for y, r in BELL] + [(y, r - 0.36) for y, r in reversed(BELL)] + [(BELL[0][0], BELL[0][1] - 0.27)], Z0, 16)
    band(k, "Gold", 11.25, 11.9, 3.0, 3.55, sides=16, c=0.18)
    band(k, "Gold", 9.2, 9.65, radius(9.4) - 0.15, radius(9.4) + 0.3, sides=16)
    band(k, "Primary", 6.9, 7.75, 1.2, 2.05, sides=14)
    for j in range(8):
        e, t = across(TAU * j / 8 + TAU / 16)
        pts = [e * (radius(y) * 0.99 + 0.02) + V(0, y, Z0) for y in (7.7, 9.0, 10.2, 11.35)]
        k.bent("Gold", pts, [0.3, 0.34, 0.48, 0.62], 0.3, t, 0.08)
    for j in range(16):
        e, t = across(TAU * j / 16)
        small.bolt(face(e * 3.3 + V(0, 11.9, Z0), e, t, Y), 0, 0, 0, 0.13)
    # The fire in the bell, half behind a cross of bars.
    round_y(k, "Glow", [(8.0, 0.2), (10.2, radius(10.2) - 0.3), (10.6, radius(10.2) - 0.32)], Z0, 16)
    round_y(k, "Glow", [(10.6, 0.8), (11.3, 0.4), (11.7, 0.05)], Z0, 10)
    for a in (0, TAU / 4):
        e, t = across(a + TAU / 8)
        r = radius(11.0) - 0.2
        k.bent("Hardware", [e * r + V(0, 10.9, Z0), e * -r + V(0, 10.9, Z0)], [0.3, 0.3], 0.3, t, 0.08)
    round_y(k, "Hardware", [(10.75, 1.0), (10.75, 1.35), (11.05, 1.35), (11.05, 1.0), (10.75, 1.0)], Z0, 12)


def flywheel(k, p, small):
    hub = V(0, WY, WZ)
    for s in (1, -1):
        # The rim on each side of the wheel.
        k.turned("Accent", (s * 0.35, WY, WZ), (s * 0.95, WY, WZ), [(0, 1.75), (0, WR - 0.1), (0.25, WR), (1, WR - 0.12), (1, 1.75), (0, 1.75)], 16)
        drum(k, "Gold", (s * 0.4, WY, WZ), (s * 1.3, WY, WZ), 0.72, 10)
        drum(p, "Detail", (s * 1.2, WY, WZ), (s * 1.75, WY, WZ), 0.34, 8)
        for j in range(6):
            a = TAU * j / 6 + 0.25
            d = V(0, math.cos(a), math.sin(a))
            k.bent("Gold", [hub + d * 0.55 + V(s * 0.65, 0, 0), hub + d * 1.95 + V(s * 0.65, 0, 0)], [0.36, 0.36], 0.34, V(0, -d.z, d.y), 0.08)
            small.bolt(frame(hub + d * 2.05 + V(s * 0.96, 0, 0), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)
        # A fork holds the axle: one leg from the receiver, one from the barrel.
        for y, z in ((0.5, -0.2), (6.9, 0.3)):
            k.bent("Primary", [V(s * 1.5, y, z), V(s * 1.5, WY, WZ)], [0.75, 0.6], 0.34, (1, 0, 0) if False else (0, 0, 1), 0.1)
        drum(k, "Primary", (s * 1.3, WY, WZ), (s * 1.68, WY, WZ), 0.62, 10)
        k.slab("Hardware", frame((s * 1.5 - 0.3, 6.45, 0.0), X, Y), box(0, 0, 0.6, 0.9, 0.12), 0.6, 0.1)
    # Teeth and the fire in the hub between the two rims.
    for j in range(12):
        a = TAU * j / 12
        d = V(0, math.cos(a), math.sin(a))
        k.bent("Hardware", [hub + d * 1.8, hub + d * (WR + 0.04)], [0.5, 0.42], 0.72, V(0, -d.z, d.y), 0.08)
    k.turned("Glow", (-0.3, WY, WZ), (0.3, WY, WZ), [(0, 1.15), (1, 1.15)], 10)
    # The pump: a cylinder under the receiver, and the rod that the wheel drives.
    pin = V(0, WY - 1.2, WZ - 0.25)
    drum(k, "Accent", (0, -5.4, -2.0), (0, -0.6, -2.0), 0.95, 12, 0.2)
    for y in (-5.2, -3.3, -1.4):
        drum(k, "Hardware", (0, y, -2.0), (0, y + 0.5, -2.0), 1.18, 12)
        k.slab("Hardware", frame((-0.35, y, -1.45), X, Y), box(0, 0, 0.7, 0.5, 0.1), 0.6, 0.08)
    drum(k, "Detail", (0, -0.8, -2.0), (0, 1.5, -2.2), 0.42, 8)
    for s in (1, -1):
        k.bent("Detail", [V(s * 1.15, 1.3, -2.2), V(s * 1.15, pin.y, pin.z)], [0.45, 0.4], 0.3, (0, 0, 1), 0.08)
        drum(k, "Hardware", (s * 0.9, pin.y, pin.z), (s * 1.45, pin.y, pin.z), 0.4, 8)
    drum(k, "Hardware", (-1.4, 1.35, -2.2), (1.4, 1.35, -2.2), 0.36, 8)


def receiver(k, p, small):
    body = [(-8.8, -0.9), (-7.8, -1.5), (0.1, -1.5), (1.1, -0.6), (1.1, 3.0), (0.1, 3.7), (-7.6, 3.7), (-8.8, 2.8)]
    flank(k, "Hardware", -3.3, 1, body, 6.6, 0.3)
    for s in (1, -1):
        # The frame of the shell saddle, and the front cheek under the bearing.
        flank(k, "Primary", 3.15, s, [(-8.6, -0.7), (-7.8, -1.3), (-2.3, -1.3), (-2.3, 3.4), (-7.6, 3.4), (-8.6, 2.6)], 0.55, 0.2)
        flank(k, "Primary", 3.15, s, [(-2.0, -1.3), (0.1, -1.3), (0.9, -0.5), (0.9, 2.9), (0.1, 3.5), (-2.0, 3.5)], 0.55, 0.2)
        x = 4.55
        for i in range(4):
            y = -7.55 + i * 1.45
            cartridge(k, (s * x, y, 2.9), (0, 0, -1), 0.6, 3.8)
        for z in (2.2, 0.0):
            flank(k, "Hardware", 3.6, s, box(-8.5, z - 0.35, -2.4, z + 0.35, 0.15), 0.75, 0.12)
            for y in (-8.25, -6.83, -5.38, -3.93, -2.65):
                small.bolt(frame((s * 4.36, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.17)
        for y in (-8.45, -2.45):
            flank(k, "Accent", 3.6, s, box(y - 0.3, -1.2, y + 0.3, 3.3, 0.15), 1.1, 0.15)
    # Top and bottom: armor with fire slits, and three piston valves as on a trumpet.
    for q, z in ((1, 3.6), (-1, -1.4)):
        for y0, y1 in ((-8.0, -5.9), (-1.6, 0.6)):
            deck(k, "Primary", z, q, box(-2.9, y0, 2.9, y1, 0.45), 0.5, 0.18)
            for x in (-2.3, 2.3):
                for y in (y0 + 0.4, y1 - 0.4):
                    small.bolt(frame((x, y, z + q * 0.5), X, (0, q, 0)), 0, 0, 0, 0.2)
            for x in (-0.95, 0.35):
                deck(p, "Glow", z + q * 0.4, q, box(x, y0 + 0.45, x + 0.6, y1 - 0.45, 0.1), 0.22, 0.04)
        for x, y in ((-1.7, -4.9), (0, -3.7), (1.7, -2.5)):
            top = 1.45 if q > 0 else 1.6
            foot = V(x, y, z - q * 0.2)
            up = V(0, 0, q)
            drum(k, "Gold", foot, foot + up * (top - 0.1), 0.62, 10)
            drum(k, "Hardware", foot, foot + up * 0.45, 0.85, 10)
            drum(k, "Accent", foot + up * (top - 0.45), foot + up * (top - 0.05), 0.76, 10)
            drum(p, "Detail", foot + up * (top - 0.1), foot + up * (top + 0.25), 0.28, 8, 0.06)
            drum(k, "Detail", foot + up * (top + 0.15), foot + up * (top + 0.45), 0.55, 8, 0.08)
        # The crooked pipe that joins the valves.
        k.horn("Accent", [V(-1.7, -4.9, z + q * 0.9), V(-0.6, -5.7, z + q * 0.7), V(1.2, -5.0, z + q * 0.55), V(1.7, -2.5, z + q * 0.6)], [0.3, 0.3, 0.3], 6)
        drum(k, "Hardware", (1.35, -4.6, z - q * 0.1), (1.35, -4.6, z + q * 0.75), 0.42, 8)
    # The back end: the mouthpiece of the horn.
    zb = 1.2
    drum(k, "Primary", (0, -9.3, zb), (0, -8.6, zb), 2.3, 14, 0.2)
    drum(k, "Gold", (0, -9.6, zb), (0, -9.2, zb), 1.75, 14)
    round_y(k, "Accent", [(-11.0, 0.75), (-10.3, 0.62), (-9.5, 1.1)], zb, 12)
    round_y(k, "Gold", [(-12.0, 1.35), (-11.75, 1.55), (-11.3, 1.3), (-10.85, 0.8)], zb, 14)
    drum(k, "Hardware", (0, -10.55, zb), (0, -10.1, zb), 0.9, 12)
    for s in (1, -1):
        k.horn("Detail", [V(s * 1.7, -8.8, zb - 0.3), V(s * 2.0, -10.2, zb - 0.2), V(s * 0.6, -10.4, zb)], [0.3, 0.3, 0.3], 6)


def build():
    b = Remake("ColossusScattergun2", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    k = b.node("keep", soft=0)
    small = b.node("small", soft=0, ornament=True)
    trumpet(k, small)
    flywheel(k, p, small)
    receiver(k, p, small)
    bearing(k, small, 3.4)
    return b
