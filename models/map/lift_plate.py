"""Draws the plate that a mech stands on when a lift brings it up into the arena: python3 lift_plate.py <file.png>
With two more files it also draws the sand that the wind left on it: python3 lift_plate.py <file.png> <sand1.png> <sand2.png>

2,048 pixels show 360 studs. It is a pair of blast doors: a frame with bolts, tread on the plates, a ring with spokes around the
place where the lift's number stands (lift_plates.luau writes it), and teeth where the two doors meet. The ring and the spokes are
what Robocraft's round spawn pads have; everything else is ours. It is dark, because a pale plate is the brightest thing on the
map from above, and Roblox's daylight makes it about twice as bright as it is here.

Ten plates with the same clean marks were the strongest pattern of the whole arena from the air (2026-12-26). So the steel is a
quarter darker than it was, its yellow marks are not, and its pale lines are narrow and only half as bright. The sand lies on it in
pictures of its own, which lift_plates.luau turns and mixes: the first one lies in the corners and leaves every number free, and the
second one buries a third of a lift that nobody uses.
"""

import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SIDE, STUDS = 2048, 360
y, x = (np.mgrid[0:SIDE, 0:SIDE] + 0.5) / SIDE * STUDS - STUDS / 2
STEEL, LIGHT, YELLOW, BLACK, DUST = (np.array(c) / 255 for c in ((50, 55, 61), (90, 132, 141), (168, 122, 34), (24, 25, 27), (112, 87, 60)))
# The sand on a lift. It is darker than the sand around it (lift_frame in wrecks.py), because the picture on the plate shows paler
# than the same color on the ground: from the air the drifts in its corners were the brightest spots of the arena.
SAND = np.array((120, 88, 56)) / 255


def soft(size, seed):
    """Noise around 0 with a spread of 1 and blobs of `size` studs."""
    few = np.random.default_rng(seed).standard_normal([int(STUDS / size) + 4] * 2)
    big = ndimage.zoom(few, SIDE / (len(few) - 3), order=3)[:SIDE, :SIDE]
    return (big - big.mean()) / big.std()


def edge(far, wide=0.35):
    """1 inside a shape and 0 outside of it, for how far each pixel is from its border."""
    return np.clip(0.5 - far / wide, 0, 1)


def box(cx, cy, wide, high, round_=2.0):
    dx, dy = np.abs(x - cx) - wide / 2 + round_, np.abs(y - cy) - high / 2 + round_
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - round_


def main(path):
    square, around = np.maximum(np.abs(x), np.abs(y)), np.hypot(x, y)
    high = np.zeros((SIDE, SIDE))
    color = np.broadcast_to(STEEL, (SIDE, SIDE, 3)).copy()
    paint = lambda where, tone: color.__setitem__(slice(None), color * (1 - where[..., None]) + tone * where[..., None])
    pick = np.random.default_rng(5)

    # Eight plates on each door, each a little lighter or darker, with tread on them.
    tread = np.abs((x + y) / 3.4 % 1 - 0.5) + np.abs((x - y) / 3.4 % 1 - 0.5) * 2.6
    bars = np.where(
        ((x + y) // 3.4 + (x - y) // 3.4) % 2 == 0, tread, np.abs((x - y) / 3.4 % 1 - 0.5) + np.abs((x + y) / 3.4 % 1 - 0.5) * 2.6
    )
    for i in range(4):
        for j in range(4):
            plate = box((i - 1.5) * 78, (j - 1.5) * 78, 75.5, 75.5, 3)
            color *= 1 + (edge(plate) * pick.uniform(-0.12, 0.1))[..., None]
            high += edge(plate, 1.2) * 1.4
            high += edge(plate + 5) * edge(bars - 0.34, 0.16) * 0.5 * (around > 86)
            for a in (-1, 1):
                for b in (-1, 1):
                    bolt = np.hypot(x - (i - 1.5) * 78 - a * 34, y - (j - 1.5) * 78 - b * 34)
                    high += edge(bolt - 1.5, 0.8) * 1.0

    # The ring with its spokes, and the smooth round plate inside of it.
    angle = np.degrees(np.arctan2(y, x))
    ring = np.abs(around - 78) - 7
    high = np.where(around < 71, 1.6 - edge(np.abs(around - 62) - 0.6, 1.2) * 1.2, high)
    paint(edge(ring), STEEL * 0.62)
    high += edge(ring, 1.2) * 1.2
    paint(edge(np.abs(around - 78) - 1.4) * (np.abs((angle + 7.5) % 15 - 7.5) > 1.2), LIGHT)
    for turned in range(45, 360, 90):
        a = np.radians(turned)
        along, across = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a)
        spoke = np.maximum(np.abs(along - 140) - 54, np.abs(across) - 11)
        paint(edge(spoke) * (square < 158), STEEL * 0.72)
        high += edge(spoke, 1.2) * 1.6 * (square < 158)
        # Three bold arrowheads, each line 6 studs wide, so they are still sharp from a cockpit.
        for middle in (108, 131, 154):
            arrow = np.maximum(np.abs(along - middle + np.abs(across) * 0.8) - 3.6, np.abs(across) - 9)
            paint(edge(arrow), YELLOW)

    # The two doors meet in teeth.
    tooth = 9 * np.clip(np.abs((y / 30) % 2 - 1) * 3 - 1, 0, 1) - 4.5
    split = np.abs(x - tooth) * (around > 71) + 99 * (around <= 71)
    for where, tone in ((edge(split - 13) * (((x + y) / 24 % 1) > 0.5), YELLOW), (edge(split - 1.3), BLACK * 0.4)):
        paint(where * (square < 158), tone)
    high -= edge(split - 1.3, 1.0) * 4 * (square < 158)

    # The frame: a lit strip, stripes at the corners, and large bolts.
    frame = 158 - square
    paint(edge(frame), STEEL * 0.8)
    high += edge(frame, 1.5) * 2.4
    corner = edge(-np.minimum(np.abs(x), np.abs(y)) + 122)
    paint(edge(np.abs(square - 169) - 6.5) * corner, YELLOW)
    paint(edge(np.abs(square - 169) - 6.5) * corner * (((x + y * np.sign(x * y)) / 18 % 1) > 0.5), BLACK)
    strip = np.abs(square - 164) - 1.5
    paint(edge(strip) * (1 - corner), LIGHT)
    for a in (-1, 1):
        for b in (-1, 1):
            bolt = np.hypot(x - a * 150, y - b * 150)
            paint(edge(bolt - 7), STEEL * 1.15)
            high += edge(bolt - 7, 1.5) * 2 - edge(np.abs(bolt - 3.4) - 0.5, 0.8) * 1.2

    # Wear: the light catches edges, dirt sits beside them, feet rubbed the middle bright, and sand lies in the corners.
    far = ndimage.gaussian_filter(high, 9)
    shape = high - far
    lit = (np.roll(high, -2, 0) - np.roll(high, 2, 0) + np.roll(high, -2, 1) - np.roll(high, 2, 1)) * 0.16
    color *= np.clip(1 + shape * 0.3 - lit, 0.35, 1.7)[..., None]
    color *= (1 + soft(40, 1) * 0.05 + soft(9, 2) * 0.05 + soft(1.4, 3) * 0.035)[..., None]
    chips = (np.abs(shape) > 0.5) & (soft(2.2, 4) + soft(17, 5) * 0.7 > 1.1)
    paint(ndimage.gaussian_filter(chips.astype(float), 0.8) * 0.5, STEEL * 1.75)
    sand = np.clip((soft(46, 6) * 0.5 + soft(11, 7) * 0.35 + (square / 180) ** 6 * 1.3 - np.clip(shape, -1, 1) * 0.5 - 1.15) * 1.4, 0, 0.4)
    paint(sand, DUST)
    picture = Image.fromarray((np.clip(color, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    picture.save(path)


def drifts(path, seed, share, free):
    """Sand on `share` of the plate, as a picture that is clear everywhere else. It came over the edges in tongues along the wind,
    thick against the frame and thin at its ends, where the tread shows through. With `free` it stays away from the four spots
    where a number can stand, and from the ring."""
    square, around = np.maximum(np.abs(x), np.abs(y)), np.hypot(x, y)
    a = np.radians(24 + seed * 31)
    along, across = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a)
    # Tongues: noise that is three times as long along the wind as across it.
    few = np.random.default_rng(seed).standard_normal((40, 40))
    long = ndimage.map_coordinates(ndimage.gaussian_filter(few, 0.8), [along / 44 + 20, across / 15 + 20], order=3, mode="wrap")
    heap = (square / 180) ** 3 * 1.5 + long / long.std() * 0.42 + soft(60, seed + 1) * 0.38 + soft(9, seed + 2) * 0.12
    heap += (along / 180) * (0.5 if free else 0.85)
    if free:
        for cx, cy in ((110, 0), (-110, 0), (0, 110), (0, -110)):
            heap -= 2.2 * np.clip(1.45 - np.hypot(x - cx, y - cy) / 52, 0, 1)
        heap -= 2.0 * np.clip((96 - around) / 20, 0, 1)
    heap -= np.quantile(heap, 1 - share)
    # It thins out over 10 to 20 studs into single grains, so nothing looks cut out.
    thick = np.clip(heap / 0.7 + 0.16, 0, 1)
    alpha = np.clip(thick * 1.7 + soft(0.8, seed + 3) * 0.17 * (thick < 0.8), 0, 1) * np.clip(thick * 2.6, 0, 1)
    ripple = np.sin(along * 0.62 + soft(26, seed + 4) * 1.6) * np.clip(heap - 0.25, 0, 1)
    slope = ndimage.gaussian_filter(heap, 5)
    lit = np.clip((np.roll(slope, 9, 0) - slope) * 2.2, -0.16, 0.16)
    color = SAND * (1 + soft(30, seed + 5) * 0.03 + soft(2, seed + 6) * 0.03 + ripple * 0.05 + lit)[..., None]
    print(path, f"{(alpha > 0.5).mean():.0%} of the plate")
    rgba = np.dstack([np.clip(color, 0, 1), alpha])
    Image.fromarray((rgba * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(path)


if __name__ == "__main__":
    main(sys.argv[1])
    for number, name in enumerate(sys.argv[2:4]):
        drifts(name, 11 + number * 6, (0.15, 0.31)[number], number == 0)
