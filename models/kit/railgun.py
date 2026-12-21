"""What the railguns share: two rails with a dark conductor in each, and the scope of the long ones. The gap between two rails
stays at least 2.2 studs high, also between the clamps."""

from kit.weapon import flip, right

SCOPE = [(0, 0.6), (0.02, 0.8), (0.14, 0.8), (0.17, 0.58), (0.3, 0.58), (0.31, 0.7), (0.4, 0.7), (0.41, 0.56)]
SCOPE += [(0.66, 0.56), (0.68, 0.68), (0.74, 0.68), (0.78, 0.86), (0.97, 0.86), (1, 0.8), (1, 0.68), (0.96, 0.66), (0.96, 0.08)]


def rails(p, channel, outline, half, strip="Glow", y0=6.0, y1=22.0):
    """The two rails of a railgun, from the outline of the upper one as (y, z). The inner faces carry a dark conductor with a
    thin strip of light. The gap between them stays at least 2.2 studs high."""
    for s in (1, -1):
        p.slab(channel, right(-half), flip(outline, s), 2 * half, 0.18, both=True)
        conductor(p, s, min(b for _, b in outline), half * 0.62, strip, y0, y1)


def conductor(p, s, z, half, strip="Glow", y0=6.0, y1=22.0):
    p.slab("Hardware", right(-half), flip([(y0, z - 0.05), (y1, z - 0.05), (y1, z + 0.4), (y0, z + 0.4)], s), 2 * half, 0.05, both=True)
    p.slab(strip, right(-half * 0.3), flip([(y0 + 0.5, z - 0.1), (y1 - 0.5, z - 0.1), (y1 - 0.5, z + 0.1), (y0 + 0.5, z + 0.1)], s), half * 0.6, 0.03, both=True)


def scope(p, z, y0=-13.6, y1=-1.4, channel="Accent", lens="Glow"):
    """The scope that tells a long rail apart. It lies above the gun, with the front lens at y1."""
    p.turned(channel, (0, y0, z), (0, y1, z), SCOPE, 20)
    p.turned(lens, (0, y1 - 0.5, z), (0, y1 - 0.12, z), [(0, 0.6), (1, 0.6)], 16)
