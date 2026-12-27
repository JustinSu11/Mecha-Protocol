"""Grades the pictures for Roblox, so that they look there like the quick pictures that the critics chose. python3 grade.py writes grade.json.

The quick tool's curve was fitted to today's colors. Studio showed on 12-27 that light sand comes out three times as light as the curve says
and deep red rock much darker. So one view (hero) was taken with the new pictures at four strengths. All of its colors lie on one curve:
MEASURED, from the color of the picture in full sun to what the screen shows, both linear. grade() turns a color of the quick tool into the color that
the picture needs in Roblox for the same look: once for sunny ground, once for rock, which stands steep and
gets SHADE as much light, in the sun and out of it."""

import json
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
MEASURED = [
    (0.0014, 0.0052), (0.0023, 0.0091), (0.0039, 0.0185), (0.0061, 0.027), (0.0077, 0.046), (0.0102, 0.061), (0.0170, 0.140), (0.0200, 0.198),
    (0.0315, 0.277), (0.0500, 0.385), (0.0740, 0.485), (0.0840, 0.521), (0.1110, 0.578), (0.1230, 0.638), (0.1680, 0.730), (0.2050, 0.799),
    (0.4100, 0.965), (1.0, 0.999),
]
SHADE = 0.115
# What eleven views with the first grade still missed against the quick pictures, as the middle of four of them: the ground was too dark and too
# red, the rock twice as light.
# Measured again in those pictures: rock in the sun was as light (165 to 177 of 255) as the sand (152 to 168), so cover melted into the floor. Now
# it aims at about 138, redder, and at 70 in the shade. The sand gets a little more of its pink back.
# A critic then found lit rock (186, 114, 104) too close in hue to the sand (208, 151, 162), so the rock goes further to orange.
AFTER = dict(ground=(1.4, 1.6, 1.48), rock=(0.29, 0.27, 0.173))
STEPS = np.linspace(0, 1, 129) ** 2


def needed(shown):
    x, y = np.log(np.array(MEASURED)).T
    return np.exp(np.interp(np.log(np.maximum(shown, 1e-4)), y, x))


def grade(table, a):
    return np.stack([np.interp(a[..., c], STEPS, np.array(table)[:, c]) for c in range(3)], -1)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "look"))
    os.chdir(HERE.parent / "look")
    from stage import curve, load

    q = np.array(json.load(open("fit.json")))
    v = load("dry_dock", "hero")
    sunny = v.S.mean(2) > np.median(v.S[v.mask("ground")].mean(1)) * 0.7
    ground = v.mask("ground") & ~v.over & (v.N[..., 2] > 0.95) & (v.far < 900) & sunny
    arch = np.zeros(v.shape, bool)
    arch[215:440, 420:800] = True
    arch &= (v.far < 1500) & ~v.mask("ground") & (np.abs(v.N[..., 2]) < 0.6)
    out = {}
    for name, m, light in (("ground", ground, 1), ("rock", arch, SHADE)):
        S, A, far = (np.median(a[m], 0) for a in (v.S, v.A, v.far))
        # The curve has a haze that Roblox doesn't show on dark rock, so the rock counts as if it stood nearer than the arch does.
        far = min(far, 500)
        print(name, int(m.sum()), S.round(2), A.round(2), round(float(far)))
        shown = curve(q, np.repeat(STEPS[:, None], 3, 1).clip(1e-4), np.tile(S, (len(STEPS), 1)), np.tile(A, (len(STEPS), 1)), np.full(len(STEPS), far))
        out[name] = np.clip(needed(shown) / light * AFTER[name], 0, 1).round(5).tolist()
    (HERE / "grade.json").write_text(json.dumps(out))
    for name, colors in (
        ("ground", dict(sand=(0.41, 0.111, 0.168), salt=(0.569, 0.425, 0.398), gravel=(0.225, 0.068, 0.085))),
        ("rock", dict(red=(0.392, 0.089, 0.069), dark=(0.212, 0.047, 0.045), pale=(0.716, 0.376, 0.262))),
    ):
        for n, c in colors.items():
            print(name, n, c, "->", grade(out[name], np.array(c)).round(3).tolist())
