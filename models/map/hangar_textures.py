"""Draws the hangar's three shared materials, which tile both ways: python hangar_textures.py <out folder>

deck: floor slabs, 64 studs per tile. wall: bolted armor plates, 96 studs. steel: painted metal for beams, posts and
props, 48 studs. The scale is for a 100-stud mech: Roblox's own materials repeat every few studs, which reads as noise
from a cockpit. References: docs/maps/hangar.md.

Every color map is solid and light, because Roblox multiplies it by the color of the part, so walls and beams keep their
colors. Never draw see-through places: they need the Overlay mode of a MaterialVariant, which was a Studio beta in 2026.
Where it is ignored, the dark dirt under those places shows and the walls turn nearly black.
"""

import sys

import numpy as np
from textures import N, color, mix, noise, normals, save, step

y, x = np.mgrid[0:N, 0:N].astype(float)
# Bare is what the color of the part tints. Worn steel is white, so it stays a little brighter than the part.
BARE, STEEL, GRIME = color("f6f5f2"), color("ffffff"), color("1c1a18")


def seam(at, every):
    """Distance in pixels to the nearest seam."""
    return np.abs((at + every / 2) % every - every / 2)


def flat(c):
    return np.ones((N, N, 3)) * c


def finish(folder, name, height, strength, layers, rough, metal):
    """layers: (color, how much of it shows), painted over each other on top of BARE."""
    picture = flat(BARE)
    for c, amount in layers:
        picture = mix(picture, flat(c), np.clip(amount, 0, 1))
    save(folder, name + "_color", picture)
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
    """Big quiet plates. Rows of ribs, runs of dirt and blotches were tried in the game, and read as stacked stone."""
    big, mid, fine = noise(31, 1, 4), noise(32, 8, 40), noise(33, 60, 420)
    # Two plates side by side, 48 studs wide and 96 high, each with a thin joint across it at its own height.
    left = x % N < 512
    across = np.where(left, seam(y - 330, N), seam(y - 700, N))
    d = np.minimum(np.minimum(seam(x, 512), seam(y, N)), across)
    gap, lip = 1 - step(2, 4, d), step(4, 5, d) * (1 - step(5, 9, d))
    # Bolts only along the upright joints, 8 studs apart.
    bolts = np.hypot(np.abs(seam(x, 512) - 16), seam(y - 43, 85.333))
    bolt, under = 1 - step(4, 6, bolts), step(5, 6, bolts) * (1 - step(6, 10, bolts))
    # An access hatch with cut corners on one plate.
    hx, hy = np.abs(x - 256), np.abs(y - 610)
    hatch = np.maximum(np.maximum(hx - 120, hy - 78), (hx + hy - 176) * 0.7)
    rim = (1 - step(3, 5, np.abs(hatch))) * 0.7
    # Plates are not all the same age. Dust lies under each joint and fades out softly.
    age = np.where(left, np.where((y > 330) & (y < N), 0.0, 1.0), np.where(y > 700, 0.7, 0.35))
    dust = 1 - step(0, 90, np.where(left, (y - 330) % N, (y - 700) % N))
    height = -5 * np.maximum(gap, rim) + 3 * bolt + fine * 0.12
    layers = [
        (GRIME, 0.03 + 0.07 * age + 0.05 * (0.5 - big) + 0.02 * (0.5 - fine)),
        (GRIME, 0.07 * dust + 0.25 * under),
        (STEEL, 0.35 * lip * step(0.45, 0.6, mid)),
        (GRIME, 0.7 * np.maximum(gap, rim)),
    ]
    rough = 0.6 + 0.08 * (big - 0.5) + 0.05 * age + 0.2 * gap
    finish(folder, "wall", height, 0.24, layers, rough, np.clip(0.15 + 0.4 * lip, 0, 1))


def steel(folder):
    """Clean paint, because the beams have their own bolts and edges as shape. Scattered chips read as granite, and long
    joints with a brushed grain made the yellow crane read as wooden planks."""
    big, fine = noise(41, 1, 4), noise(43, 60, 420)
    # Short thin scratches in every direction, few enough that no grain shows.
    r = np.random.default_rng(45)
    scratch = np.zeros((N, N))
    for _ in range(26):
        at, turn, half = r.uniform(0, N, 2), r.uniform(0, np.pi), r.uniform(8, 26)
        dx, dy = (x - at[0] + N / 2) % N - N / 2, (y - at[1] + N / 2) % N - N / 2
        along, off = dx * np.cos(turn) + dy * np.sin(turn), dx * np.sin(turn) - dy * np.cos(turn)
        scratch = np.maximum(scratch, (1 - step(0.8, 2, np.abs(off))) * (1 - step(half * 0.5, half, np.abs(along))))
    height = fine * 0.12 - scratch
    layers = [(GRIME, 0.05 + 0.10 * (0.5 - big) + 0.02 * (0.5 - fine)), (STEEL, 0.4 * scratch)]
    rough = 0.45 + 0.15 * (big - 0.5)
    finish(folder, "steel", height, 0.24, layers, rough, np.clip(0.3 + 0.4 * scratch, 0, 1))


if __name__ == "__main__":
    for draw in (deck, wall, steel):
        draw(sys.argv[1])
