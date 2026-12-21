"""Draws the hangar's three shared materials, which tile both ways: python hangar_textures.py <out folder>

deck: floor slabs, 64 studs per tile. wall: bolted armor panels, 48 studs. steel: painted metal for beams, posts and
props, 24 studs. The scale is for a 100-stud mech: Roblox's own materials repeat every few studs, which reads as noise
from a cockpit. Alpha is the tint mask of the Overlay mode, as in textures.py: 0 shows the color of the part, 1 shows
the dirt, rust and bare steel drawn here. References: docs/maps/hangar.md.
"""

import sys

import numpy as np
from textures import N, color, mix, noise, normals, save, step

y, x = np.mgrid[0:N, 0:N].astype(float)
STEEL, RUST, GRIME = color("8b8d8c"), color("6e4126"), color("1c1a18")


def seam(at, every):
    """Distance in pixels to the nearest seam."""
    return np.abs((at + every / 2) % every - every / 2)


def flat(c):
    return np.ones((N, N, 3)) * c


def finish(folder, name, height, strength, layers, rough, metal):
    """layers: (color, how much of it shows), painted over each other on top of the part's own color."""
    base, alpha = flat(layers[0][0]), np.zeros((N, N))
    for c, amount in layers:
        amount = np.clip(amount, 0, 1)
        out = amount + alpha * (1 - amount)
        base = mix(base, flat(c), np.where(out > 0, amount / np.maximum(out, 1e-6), 0))
        alpha = out
    save(folder, name + "_color", np.dstack([base, alpha]))
    save(folder, name + "_normal", normals(height, strength))
    save(folder, name + "_rough", rough)
    save(folder, name + "_metal", metal)


def deck(folder):
    big, mid, fine = noise(21, 2, 7), noise(22, 8, 40), noise(23, 60, 420)
    # Four slabs of 32 studs in a plain grid, like the poured floor of a real hangar.
    d = np.minimum(seam(y, 512), seam(x, 512))
    gap, lip = 1 - step(2, 4, d), step(3, 5, d) * (1 - step(6, 11, d))
    # Each slab is a slightly different age.
    slab = np.random.default_rng(24).uniform(0, 1, (2, 2))[(y // 512).astype(int), (x // 512).astype(int)]
    # Lifting sockets in the corners of the slabs.
    socket = np.hypot(seam(x, 512) - 44, seam(y, 512) - 44)
    ring, hole = (1 - step(13, 15, socket)) * step(8, 10, socket), 1 - step(8, 10, socket)
    stain = step(0.5, 0.85, big * 0.8 + mid * 0.25)
    # Scuffs run both ways, as mech feet and carts turn.
    scuff = np.maximum(step(0.66, 0.8, noise(25, 4, 200, stretch=0.08)), step(0.68, 0.82, noise(26, 4, 200, stretch=9)))
    worn = lip * step(0.42, 0.6, mid)
    height = -7 * gap - 5 * hole + 2 * ring + mid * 0.7 + fine * 0.35 - scuff * 0.5
    layers = [
        (GRIME, 0.10 + 0.16 * slab + 0.22 * (0.5 - mid) + 0.1 * (0.5 - fine)),
        (GRIME, 0.26 * stain),
        (STEEL, 0.16 * scuff + 0.7 * worn + 0.8 * ring),
        (GRIME, 0.92 * np.maximum(gap, hole)),
    ]
    rough = 0.55 + 0.16 * (mid - 0.5) + 0.12 * slab - 0.24 * stain + 0.12 * scuff + 0.3 * gap
    finish(folder, "deck", height, 0.2, layers, rough, np.clip(0.1 + 0.7 * np.maximum(worn, ring), 0, 1))


def wall(folder):
    big, mid, fine = noise(31, 2, 7), noise(32, 8, 40), noise(33, 60, 420)
    # Runs of dirt: columns of their own strength that fade down each panel from the seam over it.
    column = noise(34, 6, 90)[0][None, :] * np.ones((N, 1))
    fall = 1 - ((y - 928) % N) / 800
    # One tall armor panel and one low band of ribs over it; the panels are 24 studs wide.
    band = (y >= 704) & (y < 928)
    dx, dy = seam(x, 512), np.minimum(np.minimum(np.abs(y - 704), np.abs(y - 928)), np.minimum(y, N - y) + 1000)
    d = np.where(band, dy, np.minimum(dx, dy))
    gap, lip = 1 - step(3, 6, d), step(5, 7, d) * (1 - step(8, 14, d))
    # A raised inner plate with cut corners on each panel.
    px, py = np.abs(x % 512 - 256), np.abs((y - 928) % N - 400)
    inner = np.maximum(np.maximum(px - 196, py - 340), (px + py - 470) * 0.7)
    raised = 1 - step(-8, 0, inner)
    edge = step(-14, -8, inner) * (1 - step(-6, 0, inner)) * ~band
    wave = seam(x, 64) / 32
    ribs = step(0.35, 0.6, wave) * band * step(18, 30, dy)
    bolts = np.hypot(seam(x - 28, 456 + 56) * 1.0, seam(y - 928 - 56, 128))
    bolts = np.minimum(bolts, np.hypot(seam(x + 28, 512), seam(y - 928 - 56, 128)))
    bolt = (1 - step(9, 11, bolts)) * ~band
    under = step(10, 11, bolts) * (1 - step(12, 18, bolts)) * ~band
    streak = step(0.52, 0.8, column) * np.clip(fall, 0, 1) ** 1.3 * ~band
    chip = np.maximum(np.maximum(lip, edge), bolt * 0.7) * step(0.45, 0.62, mid)
    height = 6 * raised * ~band + 7 * ribs + 5 * bolt - 7 * gap + mid * 0.8 + fine * 0.3
    layers = [
        (GRIME, 0.08 + 0.2 * (0.5 - mid) + 0.18 * (0.5 - big) + 0.08 * (0.5 - fine)),
        (GRIME, 0.34 * streak),
        (RUST, 0.35 * streak * step(0.72, 0.86, column) + 0.5 * under * step(0.4, 0.6, mid)),
        (GRIME, 0.3 * band * (1 - ribs) + 0.35 * under),
        (STEEL, 0.75 * chip),
        (GRIME, 0.9 * gap),
    ]
    rough = 0.6 + 0.15 * (mid - 0.5) + 0.14 * streak - 0.22 * chip + 0.25 * gap
    finish(folder, "wall", height, 0.24, layers, rough, np.clip(0.25 + 0.6 * chip - 0.2 * streak, 0, 1))


def steel(folder):
    """No loose chips: scattered over a beam they read as granite. Paint only wears off along the plate joints."""
    big, mid, fine = noise(41, 2, 8), noise(42, 8, 50), noise(43, 60, 420)
    brush = noise(44, 4, 300, stretch=12)
    d = seam(y, 1024)
    gap, lip = 1 - step(4, 7, d), step(6, 9, d) * (1 - step(12, 40, d + 30 * mid))
    # A double row of bolts on both sides of the joint between two plates.
    bolts = np.hypot(seam(x - 64, 128), np.abs(seam(y, 1024) - 58))
    bolt, under = 1 - step(15, 18, bolts), step(17, 18, bolts) * (1 - step(19, 28, bolts))
    strap = 1 - step(112, 116, seam(y, 1024))
    worn = lip * step(0.4, 0.6, mid)
    height = mid * 0.6 + fine * 0.25 + 4 * strap + 6 * bolt - 6 * gap
    layers = [
        (GRIME, 0.1 + 0.3 * (0.5 - big) + 0.12 * (0.5 - brush)),
        (RUST, 0.4 * under + 0.25 * lip * step(0.5, 0.7, big)),
        (GRIME, 0.35 * (step(112, 114, seam(y, 1024)) * (1 - step(114, 130, seam(y, 1024))))),
        (STEEL, 0.6 * worn + 0.35 * bolt * step(0.45, 0.6, mid)),
        (GRIME, 0.85 * gap),
    ]
    rough = 0.48 + 0.2 * (big - 0.5) + 0.12 * (brush - 0.5) + 0.2 * under
    finish(folder, "steel", height, 0.24, layers, rough, np.clip(0.4 + 0.45 * worn - 0.2 * under, 0, 1))


if __name__ == "__main__":
    for draw in (deck, wall, steel):
        draw(sys.argv[1])
