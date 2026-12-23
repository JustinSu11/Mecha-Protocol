"""Skies as colors of points, for mirrors that show another world. There are no pictures: a picture's detail comes from cutting
the glass finer where its color changes."""

import math

import numpy as np


def _hash(p, k):
    x = np.sin(p @ np.array([127.1, 311.7, 74.7]) + k * 53.3) * 43758.5453
    return x - np.floor(x)


def _noise(p):
    i = np.floor(p)
    f = p - i
    f = f * f * (3 - 2 * f)
    total = np.zeros(len(p))
    for corner in np.ndindex(2, 2, 2):
        c = np.array(corner)
        total += np.prod(np.where(c, f, 1 - f), axis=1) * _hash(i + c, 0)
    return total


def clouds(x, y, z=0.0):
    """Soft noise in four sizes, from about 0.2 to 0.8."""
    p = np.stack([x, y, np.broadcast_to(z, len(x))], 1).astype(float)
    return sum(_noise(p * 2**k + k * 7.3) * 0.5**k for k in range(4)) / 1.875


def _step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _mix(a, b, t):
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t[:, None]


def _light(color, much):
    return np.asarray(color) * much[:, None]


def moon(q):
    """A cold moon over green northern lights: what the whole mirror shows."""
    x, y = q.T
    c = _mix((0.002, 0.006, 0.017), (0.018, 0.034, 0.07), _step(0.3, 0.7, clouds(x * 1.8, y * 1.8)))
    far = np.hypot(x + 0.10, y - 0.12)
    c = c + _light((0.30, 0.48, 0.34), np.exp(-np.maximum(0, far - 0.25) * 14) * 0.24)
    low = -0.45 + 0.10 * np.sin(x * 7.0 + 0.6)
    curtain = _step(low - 0.03, low + 0.05, y) * np.exp(-(y - low) * 4.6) * np.maximum(0, 1.9 * clouds(x * 15, y * 1.1, 5) - 0.22)
    c = c + _light((0.12, 0.62, 0.24), curtain * _step(0.2, -0.25, y))
    face = _light((0.84, 0.97, 0.86), 0.1 + 1.45 * clouds(x * 9 + 3, y * 9, 1) ** 1.2)
    on = _step(0.254, 0.246, far)
    return c * (1 - on[:, None]) + face * on[:, None]


def lights(q):
    """Northern lights up close: two folded curtains of tall rays, pink along the lower edge, green above it and violet at the top."""
    x, y = q.T
    c = _mix((0.002, 0.008, 0.026), (0.008, 0.035, 0.07), _step(0.3, 0.7, clouds(x * 1.8, y * 1.8, 7)))
    for low, tall, much, k in ((0.02, 3.0, 0.6, 3), (-0.34, 2.4, 1.15, 0)):
        edge = low + 0.13 * np.sin(x * 4.2 + k) + 0.05 * np.sin(x * 9.5 + 2 * k)
        up = y - edge
        rays = np.maximum(0, 2.3 * clouds(x * 9 + 2 * k, y * 0.7, 5 + k) - 0.45)
        light = _step(-0.05, 0.03, up) * np.exp(-np.maximum(0, up) * tall) * rays * much
        shade = _mix((0.05, 0.85, 0.30), (0.26, 0.10, 0.70), _step(0.25, 0.7, up))
        shade = _mix((0.60, 0.08, 0.34), (0, 0, 0), _step(0.0, 0.12, up)) + shade * _step(0.0, 0.09, up)[:, None]
        c = c + shade * light[:, None]
    return c


def stars(q):
    x, y = q.T
    r, a = np.hypot(x, y), np.arctan2(y, x)
    c = _mix((0.006, 0.008, 0.04), (0.21, 0.07, 0.43), _step(0.25, 0.75, clouds(x * 1.5, y * 1.5, 3)))
    c = c + _light((0.45, 0.6, 1.0), np.exp(-r * 3.4) * (0.4 + 0.6 * (0.5 + 0.5 * np.sin(a * 2 + r * 11)) ** 2))
    for size in (6.0, 9.0):
        cell = np.floor(q * size)
        p = np.column_stack([cell, np.full(len(q), size)])
        spot = np.stack([_hash(p, 1), _hash(p, 2)], 1) * 0.6 + 0.2
        c = c + _light((0.9, 0.95, 1.0), (_hash(p, 3) > 0.5) * np.exp(-np.linalg.norm(q * size - cell - spot, axis=1) * 15) * 1.7)
    return c


def storm(q):
    x, y = q.T
    c = _mix((0.012, 0.022, 0.05), (0.2, 0.3, 0.44), _step(0.25, 0.75, clouds(x * 1.9, y * 1.9, 4)))
    bolt = x + 0.5 * (clouds(y * 3, y * 0, 1) - 0.5) + 0.04 * np.sin(y * 24)
    return c + _light((0.6, 0.8, 1.0), np.exp(-np.abs(bolt) * 30) + 0.3 * np.exp(-np.abs(bolt) * 5))


def dusk(q):
    x, y = q.T
    c = _mix((1.0, 0.42, 0.09), (0.10, 0.09, 0.27), _step(-0.55, 0.75, y))
    c = c + (np.array([0.95, 0.24, 0.10]) - c) * (_step(0.45, 0.75, clouds(x * 1.6, y * 5, 6)) * 0.8)[:, None]
    return c + _light((1.0, 0.8, 0.4), np.exp(-np.hypot(x, y + 0.25) * 6))


def day(q):
    x, y = q.T
    c = _mix((0.42, 0.66, 0.86), (0.06, 0.20, 0.46), _step(-0.6, 0.8, y))
    c = c + (0.95 - c) * (_step(0.5, 0.75, clouds(x * 1.9, y * 1.9, 4)) * 0.85)[:, None]
    zx, zy = x - 0.05, y - 0.12
    on = _step(0.255, 0.245, np.hypot(zx, zy))
    c = c * (1 - on[:, None]) + _light((0.80, 0.62, 0.42), (0.55 + 0.7 * _step(-0.3, 0.3, zx + zy)) * on)
    around = np.hypot(zx * 0.8 + zy * 0.35, zy * 2.6 - zx * 0.9)
    return c + _light((0.6, 0.5, 0.4), _step(0.05, 0.0, np.abs(around - 0.42)) * (1 - on * (zy > 0)))


def glass(outline, middle, look, error, smallest):
    """A flat piece of glass, cut finer where the color changes. outline is a counterclockwise list of 2D points, `look` gives the
    colors of 2D points. Returns triangles of 2D points and their colors."""
    done, colors = [], []
    todo = np.array([(middle, a, b) for a, b in zip(outline, [*outline[1:], outline[0]])], float)
    while len(todo):
        shade = np.clip(look(todo.reshape(-1, 2)), 0, 1).reshape(-1, 3, 3)
        inside = np.stack([todo.mean(1), (todo[:, 0] + todo[:, 1]) / 2, (todo[:, 1] + todo[:, 2]) / 2, (todo[:, 2] + todo[:, 0]) / 2], 1)
        real = np.clip(look(inside.reshape(-1, 2)), 0, 1).reshape(-1, 4, 3)
        guess = np.stack([shade.mean(1), (shade[:, 0] + shade[:, 1]) / 2, (shade[:, 1] + shade[:, 2]) / 2, (shade[:, 2] + shade[:, 0]) / 2], 1)
        # The eye sees differences in the dark better.
        off = np.abs(real**0.5 - guess**0.5).max((1, 2))
        sides = np.linalg.norm(todo - np.roll(todo, 1, axis=1), axis=2)
        cut = (off > error) & (sides.max(1) > smallest)
        done.append(todo[~cut])
        colors.append(shade[~cut])
        todo, sides = todo[cut], sides[cut]
        if len(todo):
            # The longest side is cut in half, so the pieces never get thin.
            at = sides.argmax(1)
            row = np.arange(len(todo))
            b, a, c = todo[row, at], todo[row, (at + 2) % 3], todo[row, (at + 1) % 3]
            half = (a + b) / 2
            todo = np.concatenate([np.stack([a, half, c], 1), np.stack([half, b, c], 1)])
    return np.concatenate(done), np.concatenate(colors)
