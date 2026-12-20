"""Patched Frame: the Salvage frame. Folded struts and car springs, under sheets of scrap that are riveted or welded on."""

from kit.block import FACES, fold, on, quarter, shock, skeleton
from kit.kit import Part

GRADE = "Salvage"


def build():
    p = Part("SalvageFrame", (20, 20, 20), seed=641)
    skeleton(p)
    for n, face in enumerate(FACES):
        for s in (1, -1):
            fold(p, "Accent", on(face, 7.2, 0, s * 5.9), 14.6, 8, 0.75)
        # Two sheets on each face, never in the same corners.
        for k, turn in enumerate((n % 4, (n + 2 + n // 3) % 4)):
            p.slab("Primary", on(face, 8.5, turn), p.chipped(quarter(0.4 + 0.5 * k, 8.8, 1.0 + k), 2), 0.75, 0.2)
            p.patch("Accent", on(face, 9.2, turn), 6.2, 5.6, 2.6, 2.0, 0.2 - 0.5 * k, k == 0)
        p.patch("Primary", on(face, 9.0, (n + 1) % 4), 8.2, 0.4, 1.7, 3.6, 0.06, n % 2 == 0)
    for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        shock(p, (x * 5.2, y * 5.2, -7.9), (x * 5.2, y * 5.2, 7.9), 1.0, 9)
    return p
