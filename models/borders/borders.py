"""The twelve level borders and the star for the levels after 120, as real metal pieces.

    pip install bpy==5.2.6 pillow numpy
    python models/borders/borders.py <folder> [numbers, such as 1,12,13]

It renders each one at 512 pixels, and finish.py makes the 256 pixel picture in docs/screens/icons from that.
"""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pieces import *

STEEL = '#8d9299'


def well(color='#0e1116'):
    ob = plate(octagon(1.05, 0.42), 0.02, 0.02, flat(color), 0.01, mirror=False)
    ob['quiet'] = True


def ring(mat, lip=None, wide=0.27, high=0.26, half=1.0):
    """The frame that all twelve share."""
    o = octagon(half, 0.4 * half)
    loop(o, [(0.0, -0.3), (0.0, high * 0.45), (0.035, high * 0.62), (0.075, high * 0.62)], lip or mat)
    loop(o, [(0.075, high * 0.5), (0.075, high * 0.8), (0.125, high), (wide - 0.05, high), (wide, high * 0.72), (wide, -0.3)], mat)


def junk():
    a = metal('#7d8288', '#d3d8de', 0.5, 0.7, '#74452a', 0.42)
    b = metal('#5c6167', '#b3b9c1', 0.55, 0.7, '#84502d', 0.52)
    c = metal('#988b7b', '#dcd4c7', 0.55, 0.6, '#73452a', 0.55)
    dark = metal('#41464c', '#8b929b', 0.55, 0.7)
    well()
    ring(a, dark, 0.22, 0.2)
    # Scrap bolted over it, no piece like the next.
    plate([(-1.34, 0.30), (-1.02, 0.36), (-0.98, 0.72), (-0.66, 1.03), (-0.72, 1.34), (-1.12, 1.28), (-1.36, 0.98)], 0.16, 0.14, b, 0.05, mirror=False, tilt=(0.12, -0.1))
    plate([(0.30, 1.30), (0.26, 0.98), (0.62, 1.0), (1.0, 0.66), (1.27, 0.70), (1.3, 0.92), (0.98, 1.34)], 0.16, 0.12, c, 0.05, mirror=False, tilt=(-0.1, -0.08))
    plate([(0.5, -1.0), (1.02, -0.55), (1.34, -0.62), (1.26, -1.02), (0.86, -1.32), (0.44, -1.27)], 0.16, 0.13, b, 0.05, mirror=False, tilt=(-0.1, 0.1))
    plate([(-0.52, -1.0), (-0.98, -0.62), (-1.28, -0.72), (-1.3, -0.95), (-0.95, -1.35), (-0.5, -1.3)], 0.16, 0.12, a, 0.05, mirror=False, tilt=(0.12, 0.1))
    plate([(-0.36, -1.02), (0.3, -1.0), (0.26, -1.36), (-0.3, -1.4)], 0.22, 0.12, c, 0.05, mirror=False, tilt=(0, -0.1))
    for at in ((-1.18, 0.96), (-0.86, 1.16), (1.1, 0.90), (0.5, 1.16), (1.12, -0.84), (0.66, -1.16), (-1.1, -0.86), (-0.16, -1.2), (0.14, -1.17)):
        bolt((at[0], at[1], 0.3), 0.062, dark, False, at[0])


def salvage():
    copper = metal('#b5713f', '#ffd2a3', 0.36, 0.85, '#5f3a22', 0.3)
    deep = metal('#8a5634', '#e8ad7a', 0.4, 0.8)
    steel = metal('#7b828b', '#dbe1e8', 0.4, 0.8)
    well()
    # Half of a big gear carries the frame.
    teeth = []
    for i in range(5, 15):
        a = 2 * math.pi * (i + 0.5) / 20
        for da, r in ((-0.1, 1.5), (-0.062, 1.76), (0.062, 1.76), (0.1, 1.5)):
            teeth.append((r * math.sin(a + da), r * math.cos(a + da) + 0.0))
    plate(teeth, -0.2, 0.2, deep, 0.035, mirror=False)
    ring(steel, deep, 0.28, 0.24)
    for s in (1, -1):
        armor([(0.48, s * 1.36), (0.52, s * 0.98), (0.98, s * 0.52), (1.36, s * 0.48), (1.36, s * 0.98), (0.98, s * 1.36)], 0.2, 0.14, copper, deep, 0.05, 0.05, 0.05, (0.1, 0.1 * s), True, False)
        bolt((0.99, s * 0.99, 0.38), 0.12, steel)
    armor([(-0.32, -0.98), (0.32, -0.98), (0.42, -1.42), (0.2, -1.66), (-0.2, -1.66), (-0.42, -1.42)], 0.24, 0.14, copper, deep, 0.05, 0.05, 0.05, (0, -0.12), False)
    bolt((0, -1.3, 0.46), 0.14, steel, False)


def street():
    green = metal('#38a35b', '#dcffe4', 0.28, 0.35, '#4d5359', 0.12)
    chrome = metal('#dfe5ec', '#ffffff', 0.16, 0.9)
    dark = metal('#33383e', '#8d949c', 0.5, 0.7)
    lamp = metal('#fff3c4', '#ffffff', 0.2, 0.0)
    well()
    # Two exhaust pipes on each side, cut at a slant.
    for dx, top in ((0.0, 0.98), (0.25, 0.62)):
        path = bezier((0.6 + dx, -1.2), (1.2 + dx, -1.2), (1.4 + dx, -0.9), (1.4 + dx, -0.35), 16) + [(1.4 + dx, top - 0.3), (1.44 + dx, top)]
        sweep(path, 0.115, 0.16, chrome, 0.02 - dx * 0.3, ROUND, angle=60)
        sweep([(1.4 + dx, top - 0.34), (1.4 + dx, top - 0.26)], 0.14, 0.19, dark, 0.02 - dx * 0.3, ROUND)
        lathe((1.445 + dx, top, 0.02 - dx * 0.3), [(0.13, 0.12), (0.13, 0.2), (0.085, 0.2), (0.075, 0.1)], dark, 18)
    ring(dark, chrome, 0.26, 0.24)
    # A bumper below and a hood above.
    armor([(0.0, -0.98), (0.55, -0.98), (1.02, -0.52), (1.32, -0.5), (1.32, -0.88), (0.8, -1.42), (0.0, -1.54)], 0.2, 0.14, green, chrome, 0.055, 0.07, 0.06, (0.04, -0.14))
    armor([(0.0, 0.98), (0.55, 0.98), (1.0, 0.53), (1.3, 0.53), (1.27, 0.8), (0.76, 1.32), (0.0, 1.38)], 0.2, 0.12, green, chrome, 0.05, 0.06, 0.05, (0.0, 0.14))
    plate([(0.0, 1.0), (0.1, 1.0), (0.1, 1.36), (0.0, 1.36)], 0.34, 0.06, chrome, 0.02)
    plate([(0.0, -1.06), (0.36, -1.06), (0.29, -1.47), (0.0, -1.5)], 0.34, 0.1, dark, 0.03)
    for i in range(3):
        plate([(0.0, -1.13 - i * 0.12), (0.29 - i * 0.012, -1.13 - i * 0.12), (0.28 - i * 0.012, -1.19 - i * 0.12), (0, -1.19 - i * 0.12)], 0.43, 0.05, chrome, 0.014)
    lathe((0.72, -1.12, 0.36), [(0.15, 0), (0.15, 0.1), (0.12, 0.12), (0.115, 0.06)], chrome, 24)
    rivet((0.72, -1.12, 0.38), 0.11, lamp)


def riot():
    blue = metal('#3278c4', '#d8ebff', 0.32, 0.4, '#23303f', 0.12)
    steel = metal('#59636e', '#cbd5df', 0.38, 0.8)
    white = metal('#e6ecf2', '#ffffff', 0.4, 0.15, '#7f8b96', 0.2)
    glass = metal('#0d1722', '#6f9cc4', 0.12, 0.6)
    well()
    # A riot shield on each side, leaning out.
    lean = lambda pts: turned(pts, -9, (1.5, -0.9))
    s = [(1.16, -0.98), (1.16, 0.82), (1.32, 1.12), (1.62, 1.16), (1.82, 0.94), (1.82, -0.52), (1.62, -1.02), (1.36, -1.26)]
    armor(lean(s), 0.0, 0.2, blue, steel, 0.075, 0.06, 0.07, (-0.28, 0.05), True, False)
    armor(lean([(1.3, 0.48), (1.7, 0.48), (1.7, 0.82), (1.3, 0.82)]), 0.18, 0.1, glass, steel, 0.035, 0.03, 0.02, (-0.28, 0), True, False)
    plate(lean([(1.25, -0.24), (1.74, 0.0), (1.74, 0.18), (1.25, -0.06)]), 0.22, 0.09, white, 0.025, tilt=(-0.28, 0))
    ring(steel, None, 0.26, 0.24)
    armor([(0.0, 0.98), (0.56, 0.98), (0.98, 0.55), (1.2, 0.58), (1.18, 0.92), (0.66, 1.36), (0.22, 1.4), (0.0, 1.56)], 0.2, 0.14, blue, steel, 0.055, 0.06, 0.06, (-0.12, 0.14))
    armor([(0.0, -0.98), (0.56, -0.98), (1.0, -0.54), (1.24, -0.6), (1.2, -1.02), (0.66, -1.42), (0.0, -1.78)], 0.22, 0.16, blue, steel, 0.06, 0.07, 0.07, (-0.12, -0.14))
    plate([(0.0, -1.24), (0.46, -1.08), (0.46, -1.26), (0.0, -1.52)], 0.52, 0.07, white, 0.025)
    bolt((0.86, 1.0, 0.36), 0.065, steel)
    bolt((0.9, -1.0, 0.4), 0.065, steel)


def military():
    olive = metal('#7a8440', '#e6ecb4', 0.45, 0.35, '#3a3d2a', 0.18)
    deep = metal('#43492c', '#a9b277', 0.45, 0.5)
    brass = metal('#e0b34a', '#fffbd9', 0.2, 0.95)
    lead = metal('#a55c33', '#ffcfa6', 0.28, 0.9)
    pale = metal('#ece8cc', '#ffffff', 0.45, 0.15, '#8d8a6d', 0.2)
    well()
    # A laurel wreath, made of cartridges.
    def shell(x, y, angle, l, z):
        d = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
        at = lambda r: (x + d[0] * r * l, y + d[1] * r * l)
        sweep([at(0), at(0.6)], 0.125 * l / 0.62, 0.15, brass, z, ROUND, angle=60)
        sweep([at(0.6), at(0.72), at(0.84), at(0.94), at(1.0)], lambda t: (0.108 * (1 - t ** 2.0) + 0.008) * l / 0.62, lambda t: 0.13 * (1 - t ** 2.0) + 0.01, lead, z, ROUND, angle=60)
        sweep([at(0.05), at(0.11)], 0.137 * l / 0.62, 0.165, deep, z, ROUND)
    for i in range(7):
        a = math.radians(-62 + i * 19.5)
        r = 1.36
        z = 0.24 - 0.028 * i
        shell(r * math.cos(a), r * math.sin(a) + 0.02, math.degrees(a) + 52, 0.66 - 0.012 * i, z)
    ring(olive, deep, 0.29, 0.34)
    armor([(0.0, 0.98), (0.46, 0.98), (0.62, 1.2), (0.42, 1.5), (0.0, 1.58)], 0.26, 0.16, olive, deep, 0.055, 0.06, 0.06, (0, 0.14))
    armor([(0.0, -0.98), (0.6, -0.98), (0.94, -1.22), (0.6, -1.6), (0.0, -1.94)], 0.28, 0.18, olive, deep, 0.06, 0.07, 0.07, (-0.1, -0.14))
    for i in range(2):
        y = -1.1 - i * 0.26
        plate([(0.0, y - 0.18), (0.48 - i * 0.1, y), (0.48 - i * 0.1, y - 0.14), (0.0, y - 0.33)], 0.62 , 0.06, pale, 0.022)
    star = [(math.sin(math.pi * i / 5) * (0.21 if i % 2 == 0 else 0.09), 1.24 + math.cos(math.pi * i / 5) * (0.21 if i % 2 == 0 else 0.09)) for i in range(10)]
    plate(star, 0.46, 0.05, pale, 0.012, mirror=False)


def siege():
    orange = metal('#e0761f', '#ffe6c2', 0.34, 0.4, '#3a332c', 0.16)
    iron = metal('#43474d', '#b7bec7', 0.38, 0.85)
    bright = metal('#9aa1aa', '#ffffff', 0.24, 0.95)
    bore = flat('#0a0b0d')
    well()
    # A mortar on each side, up and out.
    lean = math.radians(20)
    base, d = (0.98, -0.9), (math.sin(lean), math.cos(lean))
    at = lambda r, s=0: (base[0] + d[0] * r + d[1] * s, base[1] + d[1] * r - d[0] * s)
    def sleeve(r0, r1, w, m, step=0.05):
        sweep([at(r0), at(r0 + step), at(r1 - step), at(r1)], lambda t: w * (0.86 if t < 0.01 or t > 0.99 else 1), lambda t: w * 1.1 * (0.86 if t < 0.01 or t > 0.99 else 1), m, 0.0, ROUND, angle=60)
    sweep([at(0), at(2.0)], 0.27, 0.32, iron, 0.0, ROUND, angle=60)
    sleeve(0.1, 0.66, 0.36, orange)
    for r in (0.92, 1.12, 1.32):
        sleeve(r, r + 0.1, 0.315, bright, 0.03)
    sleeve(1.62, 2.34, 0.375, orange, 0.07)
    for s in (-0.16, 0.16):
        sweep([at(1.8, s), at(2.14, s)], 0.055, 0.03, bore, 0.38, BAR)['quiet'] = True
    sleeve(1.55, 1.63, 0.395, bright, 0.02)
    ring(iron, bright, 0.3, 0.34)
    armor([(0.0, 0.98), (0.52, 0.98), (0.98, 0.52), (1.2, 0.62), (1.16, 0.92), (0.72, 1.4), (0.36, 1.44), (0.26, 1.72), (0.0, 1.72)], 0.26, 0.18, orange, iron, 0.065, 0.07, 0.08, (0, 0.14))
    armor([(0.0, -0.98), (0.6, -0.98), (1.02, -0.52), (1.44, -0.6), (1.4, -1.12), (0.8, -1.62), (0.42, -1.66), (0.0, -2.0)], 0.3, 0.2, orange, iron, 0.07, 0.09, 0.1, (-0.08, -0.12))
    armor([(0.0, -1.1), (0.32, -1.14), (0.4, -1.46), (0.0, -1.82)], 0.52, 0.16, iron, bright, 0.045, 0.06, 0.07, (-0.3, -0.1))
    for p in ((0.74, -1.22), (1.16, -0.86)):
        bolt((p[0], p[1], 0.55), 0.09, bright)
    bolt((0.74, 1.08, 0.5), 0.075, bright)


HORN = [(-1, 0), (-0.85, 0.5), (-0.35, 0.95), (0.05, 1.0), (0.5, 0.62), (0.85, 0.3), (1, 0)]


def warlord():
    iron = metal('#3a3350', '#cbbcf0', 0.32, 0.85)
    violet = metal('#7038bd', '#ecd6ff', 0.28, 0.5)
    brass = metal('#b98b45', '#fff0c4', 0.24, 0.95)
    horn = metal('#5a4f78', '#f6ecff', 0.26, 0.45)
    glow = light('#a94dff', 1.7)
    stone = light('#d79bff', 1.35, '#5b10b8', 1)
    well()
    # Horns from the jaw, out and up.
    c = bezier((0.95, -0.92), (2.12, -1.0), (2.2, 0.7), (1.56, 2.1), 60)
    wide = lambda t: 0.36 * (1 - t) ** 0.62 + 0.012
    tall = lambda t: 0.44 * (1 - t) ** 0.6 + 0.02
    sweep(c, wide, tall, horn, 0.0, HORN, angle=20)
    for t in (0.2, 0.33, 0.45):
        k = int(t * 60)
        sweep([c[k], c[k + 2], c[k + 4]], wide(t) + 0.02, tall(t) + 0.03, brass, 0.0, HORN, angle=20)
    knife((0.86, 0.86), 62, 1.2, 0.15, iron, 0.05, 0.2, 0.12)
    ring(iron, glow, 0.29, 0.32)
    armor([(0.0, 0.92), (0.44, 1.02), (0.96, 0.6), (1.3, 0.8), (0.96, 1.2), (0.42, 1.34), (0.26, 1.76), (0.0, 2.06)], 0.26, 0.2, violet, brass, 0.06, 0.08, 0.1, (-0.26, 0.1))
    gem([(0, 1.06), (0.17, 1.32), (0, 1.74), (-0.17, 1.32)], 0.52, 0.2, stone, 0.35)
    armor([(0.0, -0.96), (0.56, -0.98), (1.0, -0.54), (1.34, -0.64), (1.24, -1.08), (0.72, -1.44), (0.36, -1.44), (0.0, -2.02)], 0.28, 0.2, violet, brass, 0.06, 0.08, 0.1, (-0.24, -0.1))
    gem([(0, -1.06), (0.16, -1.26), (0, -1.68), (-0.16, -1.26)], 0.54, 0.18, stone, 0.35)
    knife((0.6, -1.3), -84, 0.66, 0.11, horn, 0.14, 0.18, -0.18)
    armor([(1.02, -0.32), (1.3, -0.38), (1.38, 0), (1.3, 0.38), (1.02, 0.32)], 0.26, 0.14, iron, brass, 0.04, 0.05, 0.05, (-0.1, 0), True, False)


def colossus():
    teal = metal('#24a99c', '#dcfffa', 0.3, 0.45, '#20403f', 0.1)
    iron = metal('#36444a', '#b4d0d4', 0.36, 0.85)
    silver = metal('#93a7ab', '#ffffff', 0.24, 0.95)
    glow = light('#22e8d0', 1.8)
    stone = light('#9dfff2', 1.35, '#067f78', 1)
    well()
    # Shoulders as big as the frame.
    armor([(1.2, -0.62), (1.9, -0.76), (2.12, -0.24), (2.16, 0.86), (1.9, 1.46), (1.3, 1.62), (0.9, 1.16)], -0.08, 0.26, iron, silver, 0.05, 0.08, 0.05, (-0.2, 0.05), True, False)
    armor([(1.22, 0.62), (2.1, 0.5), (2.12, 0.86), (1.86, 1.36), (1.32, 1.5), (0.98, 1.16)], 0.18, 0.2, teal, silver, 0.05, 0.1, 0.12, (-0.3, 0.16), True, False)
    armor([(1.3, -0.56), (1.86, -0.68), (2.06, -0.24), (2.08, 0.3), (1.3, 0.42)], 0.16, 0.18, teal, silver, 0.05, 0.09, 0.1, (-0.3, -0.06), True, False)
    sweep([(1.34, 0.52), (2.12, 0.4)], 0.05, 0.05, glow, 0.16, BAR)
    ring(iron, glow, 0.28, 0.3)
    # Its fingers hold the frame.
    for i, y in enumerate((0.555, 0.185, -0.185, -0.555)):
        w = 0.16
        plate([(0.98, y - w), (1.4, y - w - 0.02), (1.4, y + w - 0.02), (0.98, y + w)], 0.32, 0.2, silver, 0.07, tilt=(0.3, 0))
        plate([(1.36, y - w - 0.02), (1.66, y - w - 0.05), (1.66, y + w - 0.05), (1.36, y + w - 0.02)], 0.36, 0.2, teal, 0.07, tilt=(-0.4, 0))
    armor([(0.0, 0.96), (0.56, 0.98), (0.9, 1.2), (0.72, 1.62), (0.38, 1.64), (0.3, 1.96), (0.0, 1.98)], 0.28, 0.2, teal, silver, 0.055, 0.09, 0.1, (-0.16, 0.16))
    gem([(-0.2, 1.18), (0.2, 1.18), (0.28, 1.4), (0.14, 1.66), (-0.14, 1.66), (-0.28, 1.4)], 0.52, 0.16, stone, 0.5)
    armor([(0.0, -0.96), (0.62, -0.98), (1.02, -0.74), (1.54, -0.88), (1.54, -1.3), (1.02, -1.76), (0.3, -1.8), (0.0, -2.0)], 0.26, 0.2, teal, silver, 0.06, 0.1, 0.12, (-0.12, -0.14))
    armor([(0.0, -1.12), (0.48, -1.12), (0.72, -1.32), (0.5, -1.6), (0.0, -1.74)], 0.5, 0.12, iron, silver, 0.035, 0.05, 0.05, (-0.1, -0.1))
    sweep([(-0.36, -1.38), (0.36, -1.38)], 0.065, 0.04, glow, 0.7, BAR, False)
    bolt((1.22, -1.16, 0.56), 0.1, silver)


def meltdown():
    char = metal('#3a302c', '#e0a67c', 0.5, 0.55, '#171110', 0.35, scale=7)
    slag = metal('#a2441c', '#ffd0a0', 0.4, 0.5, '#2a1813', 0.32, scale=7)
    lava = light('#ff6a14', 1.7)
    hot = light('#ffb93d', 2.2)
    well('#170d0a')
    # Everything sits on molten metal that shows in the cracks.
    loop(octagon(1.0, 0.4), [(0.0, 0.02), (0.05, 0.14), (0.3, 0.14), (0.36, 0.02), (0.36, -0.3)], lava)
    loop(octagon(1.0, 0.4), [(0.0, 0.0), (0.0, 0.17), (0.055, 0.17), (0.06, 0.1)], hot)
    parts = [
        ([(-0.36, 0.98), (0.06, 1.04), (0.38, 0.97), (0.5, 1.3), (0.2, 1.74), (0.06, 1.5), (-0.14, 1.66), (-0.44, 1.36)], slag, 0.3),
        ([(0.46, 1.02), (0.7, 0.9), (0.86, 0.72), (1.3, 0.96), (1.22, 1.3), (0.94, 1.36), (0.8, 1.6), (0.58, 1.36)], char, 0.22),
        ([(-0.44, 1.0), (-0.72, 0.86), (-0.92, 0.68), (-1.34, 0.9), (-1.2, 1.24), (-1.06, 1.52), (-0.86, 1.32), (-0.54, 1.4)], char, 0.26),
        ([(0.92, 0.66), (1.02, 0.24), (1.42, 0.12), (1.46, 0.5), (1.66, 0.66), (1.38, 0.88)], slag, 0.26),
        ([(-0.98, 0.62), (-1.02, 0.1), (-1.36, 0.02), (-1.62, 0.3), (-1.44, 0.52), (-1.4, 0.82)], slag, 0.22),
        ([(1.02, 0.18), (0.98, -0.44), (1.34, -0.62), (1.56, -0.3), (1.42, 0.04)], char, 0.24),
        ([(-1.02, 0.02), (-0.99, -0.5), (-1.42, -0.6), (-1.5, -0.2), (-1.4, -0.04)], char, 0.28),
        ([(0.99, -0.52), (0.58, -0.98), (0.72, -1.34), (1.1, -1.42), (1.24, -1.08), (1.46, -0.92), (1.36, -0.7)], slag, 0.3),
        ([(-1.0, -0.58), (-0.6, -0.97), (-0.64, -1.38), (-1.0, -1.4), (-1.3, -1.12), (-1.42, -0.7)], slag, 0.24),
        ([(-0.52, -0.99), (0.0, -1.04), (0.5, -0.99), (0.64, -1.36), (0.3, -1.52), (0.0, -1.94), (-0.26, -1.56), (-0.58, -1.4)], char, 0.32),
    ]
    for i, (p, m, h) in enumerate(parts):
        plate(p, 0.12, h, m, 0.09, 0.07, mirror=False, tilt=(0.14 * (1 if i % 2 else -1), 0.12 if i % 3 else -0.1))
    sweep([(-0.02, 1.1), (0.07, 1.2), (0.0, 1.32), (0.05, 1.44)], lambda t: 0.035 * (1 - 0.6 * t), 0.03, hot, 0.44, BAR, False)
    sweep([(-0.02, -1.12), (0.09, -1.28), (-0.05, -1.44), (0.0, -1.7)], lambda t: 0.055 * (1 - 0.8 * t), 0.03, hot, 0.46, BAR, False)
    sweep([(0.04, -1.24), (0.2, -1.2), (0.3, -1.28)], lambda t: 0.03 * (1 - 0.7 * t), 0.03, lava, 0.44, BAR, False)
    # Splinters fly off, hot on the side that broke.
    for x, y, r, turn, shape in ((1.86, 1.0, 0.27, 20, 0), (-1.84, 1.12, 0.25, -30, 1), (1.42, 1.62, 0.22, 60, 1), (-1.5, 1.74, 0.17, 10, 0), (1.92, 0.36, 0.17, -20, 1),
                                 (-1.98, 0.5, 0.16, 40, 0), (0.98, 1.98, 0.15, 0, 0), (-0.86, 1.98, 0.17, 50, 1), (1.88, -0.36, 0.13, 30, 0), (-1.84, -0.24, 0.15, 0, 1), (2.06, 1.52, 0.11, 0, 1), (-2.02, 1.62, 0.1, 25, 0)):
        p = [(-0.9, -0.5), (0.1, -1.0), (0.85, -0.1), (0.5, 0.95), (-0.35, 0.6)] if shape == 0 else [(-0.7, -0.8), (0.6, -0.65), (0.95, 0.4), (-0.1, 1.05), (-0.8, 0.3)]
        p = turned([(x + a * r, y + b * r) for a, b in p], turn, (x, y))
        l = math.hypot(x, y)
        plate([(a - x / l * 0.055, b - y / l * 0.055) for a, b in offset(ccw(p), 0.012)], -0.1, 0.08, lava, 0.02, mirror=False)
        plate(p, 0.0, 0.14, char if shape else slag, r * 0.34, 0.1, mirror=False)
    for x, l, w in ((-0.36, 0.5, 0.055), (0.42, 0.36, 0.05), (0.98, 0.42, 0.045), (-0.9, 0.3, 0.045)):
        y = -1.36
        sweep([(x, y), (x, y - l * 0.55), (x, y - l * 0.8), (x, y - l * 0.94), (x, y - l)], lambda t, w=w: w * (0.6 if t < 0.6 else 1.0 if t < 0.97 else 0.25), 0.1, lava, 0.1, ROUND, False, 60)


def extinction():
    bone = metal('#e6d3d6', '#ffffff', 0.42, 0.05, '#8c5a6b', 0.16)
    flesh = metal('#7d2f55', '#ffb0d2', 0.32, 0.55)
    black = metal('#2b1e28', '#c792ac', 0.36, 0.8)
    glow = light('#ff2f8f', 1.8)
    stone = light('#ff9fcb', 1.4, '#a80a52', 1)
    pit = flat('#1a0710')
    well('#140a10')
    # Ribs close around the frame from the spine below.
    for i in range(4):
        t = i / 3
        y0 = -1.4 + t * 1.55
        out = (1.82, 2.12, 2.2, 2.08)[i]
        end = (1.34 - 0.04 * i, -0.36 + t * 2.24)
        path = bezier((0.72 + 0.42 * min(1, t * 2), y0), (out + 0.05, y0 - 0.28), (out + 0.12, y0 + 0.66), end, 24)
        sweep(path, lambda t: 0.17 * (1 - t) ** 0.55 + 0.012, lambda t: 0.26 * (1 - t) ** 0.55 + 0.02, bone, 0.02 + 0.04 * i, HORN, angle=22)
    loop(octagon(1.0, 0.4), [(0.24, 0.04), (0.3, 0.1), (0.36, 0.1), (0.4, 0.02), (0.4, -0.3)], glow)
    ring(black, glow, 0.28, 0.32)
    for y in (0.6, 0.2, -0.2, -0.6):
        plate([(1.03, y - 0.13), (1.3, y - 0.15), (1.4, y), (1.3, y + 0.15), (1.03, y + 0.13)], 0.28, 0.16, flesh, 0.07, tilt=(-0.25, 0))
    # A hunter's skull above, its teeth over the frame.
    plate([(0.0, 0.9), (0.24, 0.94), (0.34, 1.12), (0.62, 1.2), (0.82, 1.46), (0.7, 1.78), (0.4, 1.98), (0.16, 1.9), (0.0, 1.96)], 0.26, 0.3, bone, 0.13, 0.1, tilt=(-0.42, 0.1))
    knife((0.66, 1.7), 58, 0.56, 0.12, bone, 0.2, 0.2, 0.14)
    for p, m, z in (([(0.14, 1.36), (0.34, 1.3), (0.56, 1.5), (0.5, 1.68), (0.24, 1.6)], pit, 0.6), ([(0.03, 1.04), (0.12, 1.06), (0.1, 1.24), (0.03, 1.3)], pit, 0.66)):
        plate(p, z, 0.03, m, 0.01)['quiet'] = True
    gem([(0.22, 1.42), (0.36, 1.4), (0.48, 1.54), (0.32, 1.56)], 0.64, 0.05, stone, 0.4, True)
    for x, l, y in ((0.1, 0.3, 0.96), (0.27, 0.36, 1.02), (0.46, 0.26, 1.16), (0.62, 0.2, 1.24)):
        sweep([(x, y), (x * 1.02, y - l * 0.5), (x * 0.98, y - l)], lambda t: 0.075 * (1 - t) + 0.008, lambda t: 0.12 * (1 - t) + 0.01, bone, 0.5)
    armor([(0.0, -0.98), (0.5, -0.98), (0.86, -1.18), (0.68, -1.6), (0.3, -1.68), (0.0, -2.06)], 0.28, 0.2, flesh, bone, 0.055, 0.08, 0.08, (-0.26, -0.08))
    for i in range(3):
        k = 0.15 - i * 0.03
        gem([(0, -1.08 - i * 0.27), (k, -1.2 - i * 0.27), (0, -1.33 - i * 0.27), (-k, -1.2 - i * 0.27)], 0.52, 0.1, stone, 0.4)


def god():
    gold = metal('#ffc53d', '#fffbe0', 0.2, 0.75)
    pale = metal('#fff4d6', '#ffffff', 0.3, 0.1)
    deep = metal('#d98f22', '#ffe9a8', 0.24, 0.8)
    glow = light('#ffb92e', 1.9)
    stone = light('#fff3c0', 1.5, '#f08a08', 1)
    well('#171107')
    # The sun stands behind the crown.
    for i in range(13):
        a = math.radians(36 + i * 9)
        r1 = 2.3 if i % 2 == 0 else 1.98
        c, q = math.cos(a), math.sin(a)
        sweep([(c * 1.2, 0.02 + q * 1.2), (c * r1, 0.02 + q * r1)], lambda t: 0.085 * (1 - t) + 0.005, 0.03, glow, -0.34, BLADE, False)
    # Wings that sweep up: long white feathers, gold ones over their roots.
    for i in range(7):
        t = i / 6
        knife((1.0, -0.78 + 1.18 * t), -24 + 78 * t, 0.82 + 0.92 * t, 0.165, pale, -0.24 + 0.05 * i, 0.12, 0.22, 0.3)
    for i in range(6):
        t = i / 5
        knife((1.02, -0.68 + 1.08 * t), -20 + 76 * t, 0.56 + 0.52 * t, 0.15, gold, 0.02 + 0.03 * i, 0.12, 0.22, 0.3)
    ring(deep, glow, 0.3, 0.38)
    armor([(0.0, 0.96), (0.5, 0.98), (0.96, 0.58), (1.24, 0.76), (0.96, 1.16), (0.74, 1.66), (0.52, 1.3), (0.3, 1.64), (0.0, 2.16)], 0.34, 0.2, gold, pale, 0.045, 0.08, 0.1, (-0.24, 0.12))
    gem([(0, 1.08), (0.2, 1.34), (0, 1.82), (-0.2, 1.34)], 0.6, 0.2, stone, 0.35)
    armor([(0.0, -0.96), (0.56, -0.98), (0.98, -0.56), (1.28, -0.74), (1.02, -1.16), (0.5, -1.44), (0.26, -1.7), (0.0, -2.1)], 0.34, 0.2, gold, pale, 0.05, 0.09, 0.1, (-0.24, -0.12))
    gem([(0, -1.06), (0.2, -1.28), (0, -1.72), (-0.2, -1.28)], 0.6, 0.2, stone, 0.35)
    armor([(1.02, -0.26), (1.28, -0.34), (1.42, 0), (1.28, 0.34), (1.02, 0.26)], 0.36, 0.14, gold, pale, 0.035, 0.06, 0.06, (-0.2, 0), True, False)


def calamity():
    black = metal('#463c46', '#ffd3cc', 0.3, 0.75)
    red = metal('#d5181f', '#ffd0c2', 0.24, 0.45, '#3a0a0d', 0.06)
    steel = metal('#a59da8', '#ffffff', 0.18, 0.95)
    glow = light('#ff1f16', 1.9)
    stone = light('#ff9a78', 1.5, '#c00006', 1)
    well('#19070a')
    # Wings of three great blades, a barb on each, burning along the lower edge.
    for i, (x, y, ang, l, w) in enumerate(((0.92, -0.8, -26, 1.16, 0.56), (1.0, -0.12, 10, 1.32, 0.62), (0.86, 0.5, 44, 1.92, 0.7))):
        a = math.radians(ang)
        put = lambda u, v: (x + u * l * math.cos(a) - v * w * math.sin(a), y + u * l * math.sin(a) + v * w * math.cos(a))
        shape = [(0, -0.5), (0.4, -0.6), (0.74, -0.34), (1.0, 0.62), (0.72, 0.3), (0.6, 0.86), (0.48, 0.44), (0, 0.5)]
        z = -0.22 + 0.1 * i
        dx, dy = 0.055 * math.sin(a), -0.055 * math.cos(a)
        plate([(px + dx, py + dy) for px, py in (put(u, v) for u, v in shape)], z - 0.06, 0.06, glow, 0.02)
        armor([put(u, v) for u, v in shape], z, 0.1, black, steel, 0.04, 0.055, 0.08, (-0.14, 0.1), True, False)
        plate([put(u, v) for u, v in ((0.3, -0.06), (0.52, -0.1), (0.7, 0.08), (0.5, 0.04), (0.3, 0.04))], z + 0.24, 0.05, glow, 0.012)
    # Light that breaks out above, behind the crown.
    for ang, r1 in ((90, 0), (74, 2.0), (62, 1.8)):
        if r1:
            a = math.radians(ang)
            sweep([(1.2 * math.cos(a), 1.2 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))], lambda t: 0.1 * (1 - t) + 0.005, 0.03, glow, -0.3, BLADE)
    ring(black, glow, 0.31, 0.4)
    # The crown.
    for x, top, w in ((0.0, 2.36, 0.22), (0.4, 1.96, 0.15)):
        sweep([(x, 1.1), (x * 1.06, 1.4), (x * 1.2, top)], lambda t, w=w: w * (1 - t ** 1.7) + 0.006, lambda t: 0.24 * (1 - t) + 0.02, steel, 0.26, BLADE, x > 0)
    armor([(0.0, 0.94), (0.46, 1.0), (0.96, 0.56), (1.4, 0.78), (1.08, 1.2), (0.52, 1.34), (0.28, 1.62), (0.0, 1.8)], 0.38, 0.22, red, steel, 0.05, 0.09, 0.12, (-0.3, 0.12))
    gem([(0, 0.99), (0.25, 1.22), (0.14, 1.48), (0, 1.62), (-0.14, 1.48), (-0.25, 1.22)], 0.7, 0.22, stone, 0.35)
    knife((0.52, -1.3), -68, 0.78, 0.15, steel, 0.16, 0.2, -0.2)
    armor([(0.0, -0.94), (0.5, -1.0), (0.98, -0.56), (1.42, -0.78), (1.1, -1.22), (0.6, -1.38), (0.36, -1.62), (0.0, -2.18)], 0.38, 0.22, red, steel, 0.05, 0.09, 0.12, (-0.3, -0.12))
    gem([(0, -1.02), (0.22, -1.24), (0, -1.86), (-0.22, -1.24)], 0.7, 0.2, stone, 0.35)
    armor([(1.02, -0.34), (1.36, -0.42), (1.52, 0), (1.36, 0.42), (1.02, 0.34)], 0.42, 0.18, red, steel, 0.045, 0.07, 0.07, (-0.25, 0), True, False)


def star():
    gold = metal('#ffc53d', '#fff1b8', 0.5, 0.35)
    deep = metal('#b86f16', '#ffdf96', 0.26, 0.85)
    p = [(math.sin(math.pi * i / 5) * (2.0 if i % 2 == 0 else 0.92), math.cos(math.pi * i / 5) * (2.0 if i % 2 == 0 else 0.92)) for i in range(10)]
    plate(p, 0.0, 0.3, deep, 0.16, mirror=False)
    q = [(x * 0.74, y * 0.74) for x, y in p]
    gem(q, 0.26, 0.42, gold, 0.02)


ORDER = [junk, salvage, street, riot, military, siege, warlord, colossus, meltdown, extinction, god, calamity, star]

if __name__ == '__main__':
    folder = os.path.abspath(sys.argv[1])
    os.makedirs(folder, exist_ok=True)
    for i in [int(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(1, 14):
        reset()
        ORDER[i - 1]()
        name = 'star' if i == 13 else f'border-{i}'
        shoot(f'{folder}/raw-{name}', 512, 24)
        subprocess.run([sys.executable, f'{HERE}/finish.py', f'{folder}/raw-{name}', f'{folder}/{name}.png', '256'], check=True)
