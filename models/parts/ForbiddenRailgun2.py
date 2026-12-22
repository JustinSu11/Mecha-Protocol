"""The rails come apart into cubes that hang in the air, as if part of the gun were missing."""

from kit.railgun import Railgun, block, rail

GRADE = "Forbidden"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2b2433", "#5a5266", "#3ad0e0", "#17191c", "#4b5056")
GLOW = "#ff4ad8"


def build():
    p = Railgun("ForbiddenRailgun2", 12)
    p.frame(-20, "plate")
    with p.group("Core lines"):
        for s in (1, -1):
            rail(p, s, 21.8, "Glow")
            block(p, "Glow", [(-19.0, 0.8, *sorted((s * 1.7, s * 2.9))), (21.0, 0.6, *sorted((s * 1.7, s * 2.6)))], 0.3)
    with p.group("Hanging cubes"):
        n = 0
        for s in (1, -1):
            y = -22.8 if s > 0 else -17.0
            while y < 21.5:
                long = (3.6, 2.2, 4.4, 2.8, 3.2)[n % 5]
                size = 2.3 - max(y, 0) * 0.045 - (0.5 if n % 3 == 1 else 0)
                shift = (0, 0.7, -0.5, 0.35, -0.8)[n % 5] * (0.4 if y > 14 else 1)
                low = 1.7 + (0.35 if n % 2 else 0)
                top = min(low + size * 1.35, 4.9)
                end = min(y + long, 23.6)
                block(p, "Secondary" if n % 4 == 3 else "Primary", [(y, size, *sorted((s * low, s * top))), (end, size, *sorted((s * low, s * top)))], 0.12, shift)
                y = end + 0.55
                n += 1
    with p.group("Cyan cubes"):
        for x, y, z, r in ((3.6, 7.0, 3.6, 0.6), (-3.4, 12.6, 3.2, 0.5), (3.2, -9.0, 4.2, 0.7), (-3.6, -14.0, -3.0, 0.65), (3.0, 16.0, -2.8, 0.45), (-3.3, -20.6, 3.6, 0.55)):
            block(p, "Accent", [(y - r, r, z - r, z + r), (y + r, r, z - r, z + r)], 0.1, x)
    return p
