"""The colors of the lightning dragon and its boulders, for each point of the model.

Justin chose a dragon without pictures on 2026-12-22, so its shades, scales and cracks are in the mesh. The game multiplies the
color of a point by the paint of its channel. So the paint is the lightest color of the channel, and each point says how much
of it is left. Players still paint it: the shadows and the light edges stay.
"""

import numpy as np

# The lightest color of each channel.
PAINT = {"Primary": "#8fa6f0", "Secondary": "#f4f2f6", "Accent": "#ff9a4a", "Hardware": "#e6c8a6"}

# The colors of the film Justin approved, from dark to light.
SCALE, SCALE_EDGE = ("#070815", "#26346a"), "#7288cc"
BELLY = "#2a2c48", "#9aa6d6"
METAL, BLACK = "#262430", "#040306"
SHADES = {
    "skin": ("#0a0c1b", "#3a4b88"),
    "mane": ("#2e0d0f", "#a5351e", "#ff9a4a"),
    "mouth": ("#1a1030", "#7a68e0"),
    "cream": ("#4a4c68", "#ccd4f4"),
    "horn": ("#6a6a7c", "#e8ecff"),
    "claw": ("#cfc6a4", "#fffdf0"),
}


def linear(code):
    c = np.array([int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ramp(colors, t):
    t = np.clip(t, 0, 1)[..., None]
    if len(colors) == 2:
        return linear(colors[0]) * (1 - t) + linear(colors[1]) * t
    # The mane turns orange only at its tips.
    c = ramp(colors[:2], t[..., 0] * 1.6)
    tip = np.clip((t - 0.55) / 0.45, 0, 1)
    tip = tip * tip * (3 - 2 * tip) * 0.85
    return c * (1 - tip) + linear(colors[2]) * tip


def shade_at(kind, light, open_):
    """The color of a point: light goes from 0 to 1, and open_ is 1 out in the light and 0 in the deepest shade."""
    light, open_ = np.broadcast_arrays(np.asarray(light, float), np.asarray(open_, float))
    return ramp(SHADES[kind], light) * np.clip(open_, 0, 1)[..., None]


def on_paint(channel, colors):
    """How much of the channel's paint is left at each point."""
    return np.clip(colors / linear(PAINT[channel]), 0, 1)
