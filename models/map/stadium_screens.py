"""Draws the four pictures of the arena's big screens: python3 stadium_screens.py <folder>

Writes <folder>/screen1.png to screen4.png, 1,024 by 1,024 pixels, which are uploaded as StadiumScreen1 to StadiumScreen4. The
mechs in them are rendered into <folder>/mechs by stadium_mechs.py, if they are not there yet. It needs bpy, numpy and Pillow.

A screen of the stadium is twice as wide as it is high, and its picture is square. So everything is drawn 2,048 by 1,024 and
then squeezed, and looks right on the screen. They are seen from thousands of studs, so they are built like the boards of an
arena show: one big thing each, a thick light outline around it, few words and strong colors.
"""

import json
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import stadium_mechs

W, H = 2048, 1024
WHITE, INK, GOLD = (255, 252, 240), (22, 14, 40), (255, 208, 40)
# The first of these that the computer has.
FONTS = ("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", "DejaVuSans-BoldOblique.ttf", "arialbi.ttf")


def font(size):
    for name in FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise SystemExit("No bold italic font found: add one to FONTS")


def gradient(inner, outer, at):
    """A round glow of `inner` at `at`, fading to `outer`."""
    glow = Image.radial_gradient("L").resize((W * 2, W * 2)).crop((W - at[0], W - at[1], 2 * W - at[0], W - at[1] + H))
    return Image.composite(Image.new("RGB", (W, H), outer), Image.new("RGB", (W, H), inner), glow).convert("RGBA")


def layer(draw_on, alpha=255):
    """Draw with `draw_on(pen)` on a see-through sheet of its own."""
    sheet = Image.new("RGBA", (W, H))
    draw_on(ImageDraw.Draw(sheet))
    if alpha < 255:
        sheet.putalpha(sheet.getchannel("A").point(lambda a: a * alpha // 255))
    return sheet


def rays(img, at, color, alpha, count=14):
    def draw(pen):
        for i in range(count):
            a, b = (2 * math.pi * (i + k) / count for k in (0, 0.45))
            pen.polygon([at, *((at[0] + 3000 * math.cos(t), at[1] + 3000 * math.sin(t)) for t in (a, b))], fill=color)

    img.alpha_composite(layer(draw, alpha))


def dots(img, color, alpha, across):
    """A fade of halftone dots, thick at one side and gone at the other. `across(x)` says how thick, from 0 to 1."""

    def draw(pen):
        for row in range(0, H + 40, 40):
            for x in range((row // 40 % 2) * 20, W + 40, 40):
                r = 17 * max(0, min(1, across(x)))
                if r > 1.5:
                    pen.ellipse((x - r, row - r, x + r, row + r), fill=color)

    img.alpha_composite(layer(draw, alpha))


def words(img, at, text, size, fill=WHITE, edge=INK, anchor="mm", thick=None):
    """Big words with a thick outline and a drop shadow."""
    thick = thick or max(8, size // 14)
    face = font(size)
    shadow = (at[0] + size // 16, at[1] + size // 16)
    img.alpha_composite(layer(lambda pen: pen.text(shadow, text, edge, face, anchor, stroke_width=thick, stroke_fill=edge), 170))
    ImageDraw.Draw(img).text(at, text, fill, face, anchor, stroke_width=thick, stroke_fill=edge)


def grown(alpha, by):
    """The shape, wider by `by` pixels all around, with a smooth edge."""
    return alpha.filter(ImageFilter.GaussianBlur(by / 1.6)).point(lambda a: max(0, min(255, (a - 14) * 14)))


def mech(folder, name, high=None, wide=None, turn=0):
    """A rendered mech, cut to its outline, with a thick light rim and a dark one around that. And where its barrels end."""
    picture = Image.open(os.path.join(folder, f"{name}.png")).convert("RGBA")
    with open(os.path.join(folder, f"{name}.json")) as file:
        ends = [(x * picture.width, y * picture.height) for x, y in json.load(file)]
    if turn:
        a = math.radians(turn)
        cx, cy = picture.width / 2, picture.height / 2
        picture = picture.rotate(turn, Image.BICUBIC, expand=True)
        ends = [
            (
                picture.width / 2 + (x - cx) * math.cos(a) + (y - cy) * math.sin(a),
                picture.height / 2 - (x - cx) * math.sin(a) + (y - cy) * math.cos(a),
            )
            for x, y in ends
        ]
    box = picture.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    picture = picture.crop(box)
    ends = [(x - box[0], y - box[1]) for x, y in ends]
    k = min(high / picture.height if high else 99, wide / picture.width if wide else 99)
    picture = picture.resize((round(picture.width * k), round(picture.height * k)), Image.LANCZOS)
    ends = [(x * k, y * k) for x, y in ends]
    pad = 40
    out = Image.new("RGBA", (picture.width + 2 * pad, picture.height + 2 * pad))
    out.paste(picture, (pad, pad))
    alpha = out.getchannel("A")
    rim = Image.new("RGBA", out.size, INK)
    rim.putalpha(grown(alpha, 26))
    light = Image.new("RGBA", out.size, WHITE)
    light.putalpha(grown(alpha, 15))
    rim.alpha_composite(light)
    rim.alpha_composite(out)
    return rim, [(x + pad, y + pad) for x, y in ends]


def place(img, cut, middle, foot):
    """Put a mech with its middle at x and its foot at y, over a soft shadow. Returns where its corner is."""
    at = (round(middle - cut.width / 2), round(foot - cut.height + 40))
    shadow = Image.new("RGBA", img.size)
    shadow.paste((10, 4, 24, 150), (at[0] + 36, at[1] + 30), cut.getchannel("A"))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    over = Image.new("RGBA", img.size)
    over.paste(cut, at)
    img.alpha_composite(over)
    return at


def star(pen, at, r, inner, points, fill, turn=0.0):
    pen.polygon(
        [
            (
                at[0] + (r if i % 2 == 0 else inner) * math.cos(turn + math.pi * i / points),
                at[1] + (r if i % 2 == 0 else inner) * math.sin(turn + math.pi * i / points),
            )
            for i in range(2 * points)
        ],
        fill=fill,
    )


def blast(img, at, r, seed):
    """A flash: an orange burst, a yellow one inside it and a white core, over its own glow."""
    turn = random.Random(seed).random() * 3
    glow = layer(lambda pen: pen.ellipse((at[0] - r * 1.3, at[1] - r * 1.3, at[0] + r * 1.3, at[1] + r * 1.3), fill=(255, 150, 30, 210)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r / 3)))

    def draw(pen):
        star(pen, at, r * 1.12, r * 0.52, 11, INK, turn)
        star(pen, at, r, r * 0.46, 11, (255, 110, 20), turn)
        star(pen, at, r * 0.74, r * 0.34, 9, GOLD, turn + 0.4)
        star(pen, at, r * 0.42, r * 0.25, 7, WHITE, turn)

    img.alpha_composite(layer(draw))


def shot(img, start, to):
    """A tracer from a barrel to where it goes, thick at its head."""
    dx, dy = to[0] - start[0], to[1] - start[1]
    long = math.hypot(dx, dy)
    nx, ny = -dy / long, dx / long

    def beam(pen, wide, fill):
        pen.polygon(
            [(start[0] + nx * wide * 0.3, start[1] + ny * wide * 0.3), (to[0] + nx * wide, to[1] + ny * wide),
             (to[0] - nx * wide, to[1] - ny * wide), (start[0] - nx * wide * 0.3, start[1] - ny * wide * 0.3)],
            fill=fill,
        )  # fmt: skip

    for wide, fill in ((46, INK), (36, (255, 90, 20)), (22, GOLD), (9, WHITE)):
        img.alpha_composite(layer(lambda pen: beam(pen, wide, fill)))


def portrait(cuts):
    img = gradient((90, 235, 255), (14, 40, 130), (1420, 520))
    rays(img, (1420, 520), (255, 255, 255), 46)
    dots(img, (8, 20, 80), 150, lambda x: 1 - x / 1100)
    ImageDraw.Draw(img).polygon([(0, 770), (860, 770), (780, 1024), (0, 1024)], fill=INK)
    ImageDraw.Draw(img).polygon([(0, 790), (832, 790), (822, 822), (0, 822)], fill=GOLD)
    words(img, (430, 420), "07", 640, GOLD, INK)
    words(img, (400, 918), "PILOT", 150, WHITE, INK)
    cut, _ = mech(cuts, "hero", high=880, wide=1200)
    place(img, cut, 1440, 984)
    return img


def fight(cuts):
    img = gradient((255, 236, 90), (190, 26, 30), (1000, 560))
    rays(img, (1000, 560), (255, 120, 20), 130, 18)
    dots(img, (110, 0, 40), 150, lambda x: abs(x - 1024) / 900 - 0.35)
    cut, ends = mech(cuts, "crab", high=830, wide=1250, turn=-7)
    at = place(img, cut, 1090, 1010)
    # The gun at its front fires to the left, the mortar behind it flashes, and a shot from the other side hits it.
    gun, mortar = sorted((x + at[0], y + at[1]) for x, y in ends)[:2]
    shot(img, gun, (-90, gun[1] + 110))
    blast(img, gun, 185, 0)
    blast(img, mortar, 115, 1)
    shot(img, (1700, 560), (2150, 330))
    blast(img, (1680, 560), 200, 7)
    blast(img, (1800, 820), 110, 9)
    bits = random.Random(3)

    def debris(pen):
        for _ in range(38):
            x, y, r = 1680 + bits.gauss(0, 190), 560 + bits.gauss(0, 200), bits.uniform(8, 26)
            star(pen, (x, y), r, r * 0.5, 3, bits.choice((INK, INK, GOLD, WHITE)), bits.random() * 6)

    img.alpha_composite(layer(debris))
    words(img, (80, 160), "FIGHT!", 250, WHITE, INK, "lm")
    return img


def versus(cuts):
    img = gradient((255, 96, 200), (80, 14, 110), (470, 520))
    right = gradient((80, 240, 255), (10, 60, 140), (1580, 520))
    rays(img, (470, 520), (255, 255, 255), 30)
    rays(right, (1580, 520), (255, 255, 255), 30)
    half = Image.new("L", (W, H))
    ImageDraw.Draw(half).polygon([(1170, 0), (W, 0), (W, H), (880, H)], fill=255)
    img.paste(right, (0, 0), half)
    cut, _ = mech(cuts, "tank", high=850, wide=840)
    place(img, cut, 460, 970)
    cut, _ = mech(cuts, "flyer", high=850, wide=880)
    place(img, cut, 1590, 800)
    pen = ImageDraw.Draw(img)
    pen.polygon([(1140, -20), (1220, -20), (930, 1044), (850, 1044)], fill=INK)
    pen.polygon([(1160, -20), (1200, -20), (910, 1044), (870, 1044)], fill=WHITE)
    badge = layer(lambda pen: (star(pen, (1024, 512), 330, 235, 12, INK), star(pen, (1024, 512), 300, 215, 12, GOLD)))
    img.alpha_composite(badge)
    words(img, (1014, 512), "VS", 290, WHITE, INK, thick=24)
    return img


def board(cuts):
    """Ranks, bars and icons. No pilot's name and no number that somebody could take for a score of this match."""
    img = gradient((70, 56, 160), (14, 10, 50), (1024, 420))
    dots(img, (0, 200, 255), 70, lambda x: x / 1500 - 0.3)
    pen = ImageDraw.Draw(img)
    pen.polygon([(0, 0), (W, 0), (W, 215), (0, 245)], fill=GOLD)
    pen.polygon([(0, 245), (W, 215), (W, 247), (0, 277)], fill=(255, 90, 40))
    words(img, (1024, 122), "TOP MECHS", 172, WHITE, INK)
    rows = (
        ("hero", 0.96, GOLD, (232, 50, 50)),
        ("crab", 0.72, (60, 224, 255), (44, 96, 200)),
        ("tank", 0.5, (130, 255, 110), (50, 150, 80)),
    )
    for i, (name, share, color, back) in enumerate(rows):
        y = 300 + i * 236
        pen.polygon([(90, y), (1990, y), (1950, y + 208), (50, y + 208)], fill=WHITE)
        pen.polygon([(106, y + 14), (1970, y + 14), (1938, y + 194), (74, y + 194)], fill=INK)
        pen.polygon([(106, y + 14), (400, y + 14), (368, y + 194), (74, y + 194)], fill=color)
        words(img, (236, y + 104), str(i + 1), 160, WHITE, INK)
        pen.polygon([(420, y + 14), (744, y + 14), (712, y + 194), (388, y + 194)], fill=back)
        cut, _ = mech(cuts, name, high=190, wide=300)
        place(img, cut, 566, y + 196)
        end = 790 + 940 * share
        for k in range(12):  # the bar, in blocks
            x = 790 + k * 80
            lit = x < end
            pen.polygon([(x + 22, y + 56), (x + 86, y + 56), (x + 64, y + 152), (x, y + 152)], fill=color if lit else (60, 52, 92))
            if lit:
                pen.polygon([(x + 22, y + 56), (x + 86, y + 56), (x + 81, y + 78), (x + 17, y + 78)], fill=WHITE)
        star(pen, (1838, y + 104), 78, 34, 5, color, -math.pi / 2)
    return img


def draw(out):
    cuts = os.path.join(out, "mechs")
    stadium_mechs.main(cuts)
    for i, picture in enumerate((portrait, fight, versus, board), 1):
        img = picture(cuts).convert("RGB")
        # A dark inner edge, so the picture stands off the screen's yellow frame.
        frame = Image.new("L", img.size, 255)
        ImageDraw.Draw(frame).rectangle((10, 20, W - 11, H - 21), fill=0)
        img = ImageChops.composite(Image.new("RGB", img.size, INK), img, frame)
        img.resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, f"screen{i}.png"), optimize=True)


if __name__ == "__main__":
    draw(sys.argv[1])
