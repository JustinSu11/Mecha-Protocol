"""Runes, rings and lines as thin flat strokes, for writing that glows. There are no pictures: each stroke is a strip of its own."""

import math
import random

import numpy as np

from kit.bones import object_from


def rune(number):
    """One rune in a square from 0 to 1: a leaning stem and three strokes between six spots. Each number has its own."""
    pick = random.Random(number * 7919 + 13)
    spots = [(0.2 + 0.6 * (i % 2), 0.08 + 0.42 * (i // 2)) for i in range(6)]
    lines = [((pick.choice((0.2, 0.8)), 0.05), (0.5, 0.95))]
    while len(lines) < 4:
        a, b = pick.sample(spots, 2)
        if (a, b) not in lines and (b, a) not in lines:
            lines.append((a, b))
    return lines


class Strokes:
    """Collects strokes on a flat page. `put` turns points of the page into points of the model."""

    def __init__(self):
        self.points, self.faces = [], []

    def strip(self, path, wide, closed=False):
        """A line through 2D points."""
        path = np.asarray(path, float)
        ahead = np.roll(path, -1, 0) - path if closed else np.gradient(path, axis=0)
        if closed:
            ahead = ahead + np.roll(ahead, 1, 0)
        ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
        side = np.column_stack([-ahead[:, 1], ahead[:, 0]]) * wide / 2
        start, n = len(self.points), len(path)
        for p, s in zip(path, side):
            self.points += [tuple(p - s), tuple(p + s)]
        for i in range(n if closed else n - 1):
            a, b = start + 2 * i, start + 2 * ((i + 1) % n)
            self.faces += [(a, b, b + 1), (a, b + 1, a + 1)]

    def circle(self, r, wide, sides=48, at=(0, 0)):
        turns = [math.tau * i / sides for i in range(sides)]
        self.strip([(at[0] + r * math.cos(a), at[1] + r * math.sin(a)) for a in turns], wide, True)

    def rune(self, number, corner, size, wide):
        """A rune whose square starts at this corner and is (wide, high) big."""
        for a, b in rune(number):
            ends = np.array([[corner[k] + p[k] * size[k] for k in (0, 1)] for p in (a, b)])
            # A little longer, so that strokes that meet close their corner.
            more = (ends[1] - ends[0]) / np.linalg.norm(ends[1] - ends[0]) * wide * 0.35
            self.strip([ends[0] - more, ends[1] + more], wide)

    def band(self, count, low, high, wide, first=0, share=0.72):
        """Runes in a ring, with their feet toward the middle."""
        step = math.tau / count
        for i in range(count):
            turn, across = -step * (i + 0.5), step * (low + high) / 2 * share
            c, s = math.cos(turn), math.sin(turn)
            for a, b in rune(first + i):
                ends = [((p[0] - 0.5) * across, low + p[1] * (high - low)) for p in (a, b)]
                self.strip([(x * c - y * s, x * s + y * c) for x, y in ends], wide)

    def object(self, channel, put, bone="Root", share=(1, 1, 1), both=False):
        """The strokes as a mesh. `both` also shows them from behind."""
        points = np.array([put(*p) for p in self.points])
        faces = list(self.faces)
        if both:
            n = len(points)
            points = np.concatenate([points, points])
            faces += [(a + n, c + n, b + n) for a, b, c in faces]
        n = len(points)
        return object_from(channel, points, faces, np.zeros((n, 1), int), np.ones((n, 1)), [bone], np.tile(np.array(share, float), (n, 1)))
