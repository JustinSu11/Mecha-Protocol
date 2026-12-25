"""Puttee: a soldier's wrapped leg, stacked olive armor bands buckled front to back over a dark frame and two rams.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from parts.MilitaryLeg import *  # noqa: F403
from parts.MilitaryLeg import CH, I4, KNEE, ANKLE, HIP, MESHES, XA  # noqa: F401

GRADE = "Military"
PLAIN = 9000


def plan(q, ch, levels, front=True):
    """One half of a band: levels of (z, half width, split y, outer y), from the top down."""
    rings = []
    for z, w, ym, yo in levels:
        d = 1 if front else -1
        c = min(1.5, w * 0.4, abs(yo - ym) * 0.6)
        pts = [(-w, ym), (-w, yo - d * c), (-w + c, yo), (w - c, yo), (w, yo - d * c), (w, ym)]
        rings.append([(x, y, z) for x, y in pts])
    q.loft(ch, I4, rings)


def band(q, ch, top, low, w0, w1, ym0, ym1, f0, f1, b0, b1, gap=0.45):
    """A wrap of armor: a front and a back shell with a gap between them, widest at its lower lip."""
    h = top - low
    z = (top, top - h * 0.35, low + 0.5, low)
    w = (w0 - 0.45, w0, w1, w1 - 0.4)
    ym = [ym0 + (ym1 - ym0) * t for t in (0, 0.35, 0.86, 1)]
    ft = (f0 - 0.6, f0, f1, f1 - 0.45)
    bk = (b0 + 0.5, b0, b1, b1 + 0.4)
    plan(q, ch, [(z[i], w[i], ym[i] + gap, ft[i]) for i in range(4)])
    plan(q, ch, [(z[i], w[i] - 0.25, ym[i] - gap, bk[i]) for i in range(4)], False)


def buckle(q, x, y, z, s, w=1.0):
    """The strap that buckles the two shells together across the gap."""
    f = FR((x, y, z), (s, 0, 0), (0, 0, 1))
    slabc(q, "Secondary", f, 2.8 * w, 1.1 * w, 0.22, 0.25, 0.08)
    slabc(q, "Accent", f @ Matrix.Translation((-0.35 * w, 0, 0.2)), 0.8 * w, 1.3 * w, 0.22, 0, 0.06)
    for u in (-1.0, 0.9):
        bolt(q, f @ V(u * w, 0, 0.22), (s, 0, 0), 0.26)


def lip(q, z, w, y, ch="Accent", h=0.55):
    """A bone or dark strip on the lower lip of a band."""
    side(q, ch, [(y - 0.3, z - h / 2), (y + 0.22, z - h / 2), (y + 0.22, z + h / 2), (y - 0.3, z + h / 2)], -w, w, 0.1)


def front_bolts(q, w, rows):
    for y, z in rows:
        for x in (-w, w):
            bolt(q, (x, y - 0.05, z), (0, 1, 0), 0.32)


def flank(q, s, y, z, top, low, w0, w1):
    """A frame on the flat flank of a band (see `band` for top, low, w0, w1): u across, v up."""
    h = top - low
    za, zb = top - h * 0.35, low + 0.5
    x = w0 + (w1 - w0) * (za - z) / (za - zb) if z <= za else w0 - 0.45 * (z - za) / (top - za)
    lean = (w1 - w0) / (za - zb) if z <= za else 0.45 / (top - za)
    return FR(V(s * x, y, z), V(s, 0, lean).normalized(), (0, 0, 1))


def slope(top, low, f0, f1, z):
    """The front of a thigh shell at height z (see `band`): its y there, and the frame normal that lies on it."""
    za, zb = top - (top - low) * 0.35, low + 0.5
    k = (f1 - f0) / (za - zb)
    return f0 + (za - z) * k, (0, 1, k)


def front(z, sink=0.0):
    """A frame flat on the thigh shell that holds height z, `sink` into it."""
    shells = ((22.4, 16.8, 4.6, 5.9), (16.4, 10.9, 5.5, 6.6), (10.5, 4.6, 6.3, 7.4))
    y, n = slope(*next(a for a in shells if a[1] <= z <= a[0]), z)
    return FR((0, y - sink, z), n, (0, 0, 1))


def thigh(q):
    mount(q)
    drum(q, HIP, 4.9, 2.9)
    guard(q, HIP, 2.9, 2.7, -0.45, 0.85)
    bar(q, "Hardware", (0, -0.6, 19.0), (0, 2.9, 3.6), 2.6, 1.3, 2.2, 1.1)
    side(q, "Hardware", [(-0.8, 21.4), (2.0, 21.4), (5.4, 5.4), (2.6, 5.0), (0.0, 14)], -2.6, 2.6, 0.3)
    #     ch, top, low, w0, w1, split top/low, front mid/low, back mid/low
    band(q, "Primary", 22.4, 16.8, 4.4, 5.3, -0.4, 0.4, 4.6, 5.9, -2.6, -2.2)
    band(q, "Secondary", 16.4, 10.9, 4.0, 4.9, 0.4, 1.4, 5.5, 6.6, -1.6, -0.9)
    band(q, "Primary", 10.5, 4.6, 3.6, 4.5, 1.4, 2.4, 6.3, 7.4, -0.8, 0.2)
    lip(q, 17.45, 3.4, 5.85)
    lip(q, 5.3, 2.8, 7.3)
    # top band: a ribbed cover; middle: a stencil plate; low: a hatch
    cover(q, front(20.0, 0.12), 5.6, 3.0, "Secondary", 3, 0.45, False)
    slabc(q, "Primary", front(13.5, 0.15), 5.4, 3.3, 0.35)
    stencil(q, front(13.5, 0.15), "12", 2.2, 0.4)
    cover(q, front(7.9, 0.12), 4.6, 3.0, "Secondary", 3, 0.4)
    for x, zs in ((3.35, (20.7, 18.4)), (3.15, (14.8, 12.2)), (2.65, (9.0, 6.6))):
        for z in zs:
            f = front(z, 0.02)
            for sx in (-x, x):
                bolt(q, f @ V(sx, 0, 0), f.to_3x3() @ V(0, 0, 1), 0.32)
    # the flanks: a vent on the top wrap, a hatch on the middle one, a stencil on the low one, bolts along each lower lip
    for s in (-1, 1):
        f = flank(q, s, 2.35, 20.2, 22.4, 16.8, 4.4, 5.3)
        cover(q, f, 2.0, 2.0, "Secondary", 3, 0.3)
        f = flank(q, s, 3.75, 13.6, 16.4, 10.9, 4.0, 4.9)
        slabc(q, "Hardware", f, 2.56, 3.16, 0.16, 0, 0.05)
        slabc(q, "Primary", f, 2.2, 2.8, 0.4)
        slabc(q, "Accent", f @ Matrix.Translation((0, -0.6, 0.34)), 1.2, 0.45, 0.2, 0, 0.05)
        for u, v in ((-0.7, 0.95), (0.7, 0.95)):
            bolt(q, f @ V(u, v, 0.4), f.to_3x3() @ V(0, 0, 1), 0.24)
        f = flank(q, s, 4.65, 7.7, 10.5, 4.6, 3.6, 4.5)
        slabc(q, "Hardware", f, 2.5, 2.4, 0.3, 0.3)
        stencil(q, f, "12", 1.3, 0.3)
        for y, z, a in ((1.9, 17.6, (22.4, 16.8, 4.4, 5.3)), (3.2, 17.6, (22.4, 16.8, 4.4, 5.3)), (3.0, 11.6, (16.4, 10.9, 4.0, 4.9)),
                        (4.4, 11.6, (16.4, 10.9, 4.0, 4.9)), (4.0, 5.4, (10.5, 4.6, 3.6, 4.5)), (5.3, 5.4, (10.5, 4.6, 3.6, 4.5))):
            f = flank(q, s, y, z, *a)
            bolt(q, f @ V(0, 0, 0), f.to_3x3() @ V(0, 0, 1), 0.28)
    for s in (-1, 1):
        buckle(q, s * 5.0, 2.45, 18.4, s, 0.85)
        buckle(q, s * 4.6, 1.1, 12.9, s)
        buckle(q, s * 4.2, 2.1, 6.9, s)
    ring_eye(q, (0, 2.6, 22.3), (0, 0.2, 1), 0.7, (1, 0, 0))
    # behind: a back cover on the top wrap, two rams, fins and hoses
    cover(q, FR((0, -2.42, 19.4), (0, -1, -0.127), (0, 0, 1)), 4.4, 2.8, "Secondary", 2, 0.35)
    cyl(q, "Secondary", (-3.3, -3.9, 16.2), (3.3, -3.9, 16.2), 0.5, 8)
    bar(q, "Hardware", (0, -3.8, 16.2), (0, -1.0, 16.6), 1.0, 0.7)
    for s in (-1, 1):
        cyl(q, "Accent", (s * 2.9, -3.9, 16.2), (s * 3.5, -3.9, 16.2), 0.95, 8)
        ram(q, (s * 1.7, -4.0, 15.8), (s * 1.7, -1.1, 4.2), 0.72, (0.16, 0.4, 0.82))
        hose(q, [(s * 3.0, -2.0, 17.6), (s * 3.4, -2.8, 13.4), (s * 3.0, -1.0, 8.6), (s * 2.4, 0.4, 5.2)], 0.34, (0.3, 0.65))
    cyl(q, "Primary", (-3.2, -1.1, 4.2), (3.2, -1.1, 4.2), 0.5, 8)
    bar(q, "Hardware", (0, -1.1, 4.2), (0, 1.6, 4.4), 1.4, 0.7)


def shin(q):
    drum(q, KNEE, 4.3, 2.6)
    guard(q, KNEE, 2.6, 2.6)
    bar(q, "Hardware", (0, 2.6, 0.0), (0, -2.4, -17.0), 2.4, 1.6, 2.0, 1.4)
    side(q, "Hardware", [(3.2, -2.2), (4.0, -4.0), (1.0, -16.8), (-3.6, -16.6), (-2.0, -3.0)], -2.4, 2.4, 0.3)
    # the knee cap: a faceted guard with a dark panel and bone bars
    cap = [(6.1, 4.8), (7.4, 1.6), (6.2, -1.9)]
    armor(q, "Primary", cap, [1.8, 3.0, 2.2], 1.4, c=0.6)
    armor(q, "Secondary", [(6.9, 3.2), (7.62, 1.6), (6.95, -0.2)], [1.1, 1.8, 1.3], 0.4, c=0.25)
    for z, w in ((2.0, 2.2), (0.8, 1.7)):
        slabc(q, "Accent", on(cap, z, 0.22), w, 0.5, 0.18, 0, 0.05)
    for x in (-2.1, 2.1):
        bolt(q, (x, 7.3, 1.6), (0, 1, 0), 0.32)
    # five wraps down to the ankle
    for i in range(5):
        top = -2.1 - i * 2.95
        low = top - 2.6
        y = 2.3 - i * 0.66
        k = (0.9, 1.0, 0.98, 0.93, 0.86)[i]
        ch = "Secondary" if i % 2 else "Primary"
        band(q, ch, top, low, 4.3 * k, 5.2 * k, y - 1.4, y - 1.7, y + 3.3 * k, y + 3.6 * k, y - 4.5 - 0.5 * k, y - 4.9 - 0.4 * k)
        mid = (top + low) / 2
        for s in (-1, 1):
            bolt(q, (s * 2.9 * k, y + 3.4 * k, mid), (0, 1, 0), 0.32)
        if i == 3:  # the second wrap carries the number instead
            lip(q, low + 0.65, 2.2 * k, y + 3.55 * k)
        elif i != 1:
            f = FR((0, y + 3.45 * k, mid), (0, 1, 0.1), (0, 0, 1))
            slabc(q, "Secondary", f, 3.6, 1.4, 0.8, 0.3, lift=-0.5)
            for x in (-0.8, 0, 0.8):
                slabc(q, "Detail", f @ Matrix.Translation((x, 0, 0.26)), 0.45, 0.8, 0.14, 0, 0.04)
        for s in (-1, 1):
            buckle(q, s * (5.2 * k - 0.35), y - 1.55, mid - 0.2, s, 0.85)
        # the back shells, on both sides of the ram: vents, hatches and bone bars in turn
        back = y - 4.5 - 0.5 * k
        for x in (-2.15 * k, 2.15 * k):
            f = FR((x, back - 0.08, mid - 0.1), (0, -1, 0), (0, 0, 1))
            if i in (0, 3):
                for dz in (-0.4, 0.4):
                    slabc(q, "Hardware", f @ Matrix.Translation((0, dz, 0)), 1.9, 0.42, 0.32, 0, 0.06)
            elif i in (1, 4):
                slabc(q, "Primary" if i == 1 else "Secondary", f, 2.0, 1.6, 0.4, 0.3)
                for u in (-0.6, 0.6):
                    bolt(q, f @ V(u, 0, 0.4), (0, -1, 0), 0.26)
            else:
                slabc(q, "Hardware", f, 2.1, 1.3, 0.26, 0, 0.05)
                slabc(q, "Accent", f @ Matrix.Translation((0, 0, 0.24)), 1.6, 0.5, 0.2, 0, 0.05)
    # the ram behind the shin: a lug out of the knee drum at the top, one into the heel at the bottom
    bar(q, "Hardware", (0, 0.8, 0.4), (0, -3.2, -0.6), 0.9, 0.7)
    ram(q, (0, -3.2, -0.6), (0, -7.0, -19.0), 0.6, (0.14, 0.3, 0.45, 0.84))
    # a stencil on the second wrap, a lifting eye, hoses down the gap
    f = FR((0, 5.15, -6.45), (0, 1, 0), (0, 0, 1))
    slabc(q, "Hardware", f, 4.0, 2.2, 1.1, 0.3, lift=-0.8)  # deep, so that it sits in the round of the shell
    stencil(q, f, "05", 1.7, 0.4)
    for s in (-1, 1):
        hose(q, [(s * 2.6, 1.6, -1.4), (s * 3.7, -0.4, -6.0), (s * 3.5, -1.6, -11.5), (s * 2.6, -2.4, -16.8)], 0.36, (0.3, 0.62))


def foot(q):
    drum(q, ANKLE, 2.9, 1.8, 4, 0.8)
    guard(q, ANKLE, 1.8, 1.5, -0.55, 1.0)
    bar(q, "Hardware", (0, -2.4, -19.2), (0, -0.8, -23.2), 1.9, 1.5, 3.0, 2.2)
    for y in (-5.0, -1.7, 1.7, 5.0):
        side(q, "Secondary", [(y - 0.8, -25), (y + 0.8, -25), (y + 1.0, -24.6), (y - 1.0, -24.6)], -4.4, 4.4, 0.15)
    side(q, "Hardware", [(-6.6, -24.75), (6.6, -24.75), (7.7, -24.1), (6.4, -23.0), (-6.4, -23.0), (-7.6, -24.1)], -5.0, 5.0, 0.4)
    # one blunt toe cap, and two wraps over the instep
    toe = [(4.2, -21.0), (6.0, -21.7), (7.9, -23.3)]
    armor(q, "Primary", toe, [4.5, 5.2, 4.7], 1.3, c=0.7)
    cover(q, on(toe, -22.1), 4.8, 1.7, "Secondary", 3, 0.3, False)
    for s in (-1, 1):
        rowz(q, toe, s * 3.7, (-21.6, -22.9), 0.32)
    for line, w, ch in (([(2.1, -19.7), (4.6, -21.0), (5.2, -21.7)], [3.6, 4.4, 4.4], "Secondary"), ([(-0.4, -18.5), (2.4, -19.7), (3.0, -20.4)], [2.8, 3.6, 3.6], "Primary")):
        armor(q, ch, line, w, 1.6, c=0.55)
        z = line[1][1] + 0.05
        for s in (-1, 1):
            rowz(q, line, s * (w[1] - 0.9), (z + 0.45,), 0.32)
        slabc(q, "Accent", on(line, z + 0.55), 2.8, 0.45, 0.16, 0, 0.05)
    bar(q, "Hardware", (0, -7.0, -19.0), (0, -5.4, -21.6), 0.9, 0.75)
    heel = [(-1.0, -19.6), (-4.6, -20.6), (-7.5, -23.0)]
    armor(q, "Primary", heel, [3.0, 3.8, 3.0], 1.4, -1, c=0.6)
    cover(q, on(heel, -21.6, 0.0, 0.0, -1), 4.2, 2.4, "Secondary", 3, 0.3, False)
    for s in (-1, 1):
        rowz(q, heel, s * 2.8, (-20.5, -22.2), 0.3, -1)
        side(q, "Secondary", [(-5.8, -23.5), (-4.4, -21.7), (2.6, -21.4), (6.2, -23.3), (5.8, -24.0), (-5.2, -24.0)], s * 4.3, s * 5.7, 0.3)
        buckle(q, s * 5.7, -0.6, -22.7, s, 0.95)
        bolts(q, s * 5.7, [(-4.0, -23.0), (3.6, -22.9)], 0.3)
        side(q, "Primary", [(-3.8, -19.4), (-1.0, -18.6), (0.8, -21.6), (-4.4, -21.8)], s * 2.0, s * 3.0, 0.25)
        bolts(q, s * 3.0, [(-3.2, -21.0), (-0.6, -21.0)], 0.28)
        ring_eye(q, (s * 4.0, 2.6, -21.1), (0, 0.2, 1), 0.65)


def build():
    return assemble("MilitaryLeg2", thigh, shin, foot)
