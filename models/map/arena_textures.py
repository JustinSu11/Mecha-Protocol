"""Draws the arena's own materials, which tile both ways: python arena_textures.py <out folder>

Roblox's stock Rock, CorrodedMetal and Ground repeat every few studs, so from a cockpit 100 studs up they read as a fine
speckle, like the studs of a brick. These repeat every 40 to 64 studs instead, as the hangar's do (hangar_textures.py).

rust: scrap plate with rust blooms and runs, for the metal of the modules. rock: broken stone in layers, for heaps,
slabs and cliffs. dirt: packed dirt for the terrain. Alpha of a color map is the tint mask of
Roblox's Overlay mode: 0 shows the color of the part, 1 shows what is drawn here, so the modules keep their colors.
"""

import sys

import numpy as np
from textures import N, color, mix, noise, normals, save, step

y, x = np.mgrid[0:N, 0:N].astype(float)
RUST, DEEP, GRIME, STEEL = color("7a4425"), color("4a2614"), color("1c1a18"), color("8b8d8c")


def seam(at, every):
    return np.abs((at + every / 2) % every - every / 2)


def layered(folder, name, height, strength, layers, rough, metal=None):
    """layers: (color, how much of it shows), painted over each other on top of the part's own color."""
    base, alpha = np.ones((N, N, 3)) * layers[0][0], np.zeros((N, N))
    for c, amount in layers:
        amount = np.clip(amount, 0, 1)
        out = amount + alpha * (1 - amount)
        base = mix(base, np.ones((N, N, 3)) * c, np.where(out > 0, amount / np.maximum(out, 1e-6), 0))
        alpha = out
    save(folder, name + "_color", np.dstack([base, alpha]))
    save(folder, name + "_normal", normals(height, strength))
    save(folder, name + "_rough", np.clip(rough, 0, 1))
    if metal is not None:
        save(folder, name + "_metal", np.clip(metal, 0, 1))


def rust(folder):
    """Big blooms and runs, never even speckle: speckle is what made the stock CorrodedMetal look like studs."""
    big, mid, fine = noise(51, 2, 6), noise(52, 6, 30), noise(53, 60, 420)
    runs = noise(54, 3, 80, stretch=0.12)
    # Two plates welded together in each tile, so the eye finds a seam instead of a repeat.
    d = seam(y, 512)
    weld = 1 - step(3, 8, d)
    bead = step(2, 4, d) * (1 - step(6, 12, d))
    bloom = step(0.56, 0.76, big * 0.7 + mid * 0.45)
    deep = step(0.7, 0.85, big * 0.6 + mid * 0.5)
    run = step(0.55, 0.75, runs) * (0.4 + 0.6 * big)
    pits = step(0.7, 0.8, fine) * bloom
    height = mid * 1.0 + fine * 0.35 - pits * 1.2 + bead * 3 - weld * 2 + bloom * 0.8
    layers = [
        (GRIME, 0.12 + 0.22 * (0.5 - mid) + 0.1 * (0.5 - fine)),
        (RUST, 0.75 * bloom + 0.45 * run),
        (DEEP, 0.7 * deep + 0.3 * pits),
        (STEEL, 0.5 * bead * step(0.4, 0.6, mid)),
        (GRIME, 0.6 * weld),
    ]
    rough = 0.55 + 0.3 * bloom - 0.2 * bead + 0.1 * (fine - 0.5)
    metal = 0.55 - 0.5 * bloom + 0.3 * bead
    layered(folder, "rust", height, 0.2, layers, rough, metal)


def rock(folder):
    """Stone in tilted layers with cracks, so slabs and heaps read as broken rock at mech size."""
    big, mid, fine = noise(61, 2, 6), noise(62, 8, 40), noise(63, 80, 420)
    strata = np.sin((y + 90 * big + 30 * mid) / N * 2 * np.pi * 5)
    band = step(0.6, 0.95, strata)
    # Few long cracks, broken up, so they never read as contour lines.
    crack = (1 - step(0.003, 0.012, np.abs(noise(64, 2, 9) - 0.5))) * step(0.45, 0.6, noise(65, 3, 12))
    chunk = step(0.58, 0.72, mid)
    height = 6 * big + 3 * mid + fine * 1.2 + 1.5 * band - 3 * crack + 1.2 * chunk
    tone = 0.82 + 0.16 * (big - 0.5) + 0.2 * (mid - 0.5) + 0.12 * (fine - 0.5) - 0.12 * band
    layers = [
        (GRIME, np.clip(0.9 - tone, 0, 1)),
        (color("6b5a48"), 0.25 * band),
        (GRIME, 0.4 * crack),
    ]
    rough = 0.85 + 0.1 * (fine - 0.5) - 0.1 * band
    layered(folder, "rock", height, 0.14, layers, rough)
    # The terrain can't show a color through a picture, so its rock is painted on light stone and has no alpha. Terrain
    # multiplies it by its own material color, as with the dirt. The layers are fainter and the cracks are gone, because
    # both read as stripes and hairs on open ground.
    ground = np.ones((N, N, 3)) * color("d8d2ca")
    for c, amount in [layers[0], (layers[1][0], 0.4 * layers[1][1])]:
        ground = mix(ground, np.ones((N, N, 3)) * c, np.clip(amount, 0, 1))
    save(folder, "rock_ground_color", ground)


def dirt(folder):
    """Packed dirt with clods and gravel a few studs across. Light and nearly grey, because terrain multiplies a texture
    by its own material color, so the ground keeps the colors the map gives it."""
    big, mid, fine = noise(71, 2, 6), noise(72, 8, 30), noise(73, 40, 160)
    clod = step(0.6, 0.72, mid)
    gravel = step(0.7, 0.78, fine) * (1 - clod)
    height = 8 * big + 6 * mid + 3 * clod + 2 * gravel + 1.5 * fine
    tone = 0.86 + 0.12 * (big - 0.5) + 0.1 * (mid - 0.5) - 0.06 * clod + 0.05 * gravel
    base = np.ones((N, N, 3)) * tone[..., None] * np.array([1.0, 0.98, 0.95])
    base = mix(base, np.ones((N, N, 3)) * color("c9a58a"), 0.18 * step(0.6, 0.85, noise(74, 2, 6)))
    save(folder, "dirt_color", base)
    save(folder, "dirt_normal", normals(height, 0.12))
    save(folder, "dirt_rough", np.full((N, N), 0.95) - 0.1 * gravel)


if __name__ == "__main__":
    out = sys.argv[1]
    rust(out)
    rock(out)
    dirt(out)
