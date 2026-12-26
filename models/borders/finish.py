"""Puts the dark outline and the light around a rendered border: finish.py <raw> <out> [size] [glow] [line]"""
import sys, os
from PIL import Image, ImageFilter, ImageChops
import numpy as np
raw, out = sys.argv[1], sys.argv[2]
size = int(sys.argv[3]) if len(sys.argv) > 3 else 256
power = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
wide = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0075
im = Image.open(raw + '.png').convert('RGBA')
S = im.width
a = im.getchannel('A')
# The outline: grown by about 1 percent of the picture, or as `line` says, so it stays a line when small.
g = a.filter(ImageFilter.GaussianBlur(S * wide)).point(lambda v: min(255, int(max(0, v - 14) * 6)))
line = Image.new('RGBA', im.size, (12, 13, 17, 255)); line.putalpha(g)
base = Image.new('RGBA', im.size, (0, 0, 0, 0))
if os.path.exists(raw + '-glow.png') and power > 0:
    e = Image.open(raw + '-glow.png').convert('RGBA')
    k = np.asarray(e.convert('RGB')).astype(np.float32) / 255
    small = Image.fromarray((k * 255).astype(np.uint8)).resize((S // 4, S // 4), Image.BOX)
    halo = np.zeros((S // 4, S // 4, 3), np.float32)
    for r, w in ((0.012, 0.9), (0.03, 1.1), (0.065, 1.2)):
        halo += w * np.asarray(small.filter(ImageFilter.GaussianBlur(S / 4 * r))).astype(np.float32) / 255
    halo *= power
    m = halo.max(axis=2)
    col = halo / np.maximum(m, 1e-4)[..., None]
    alpha = np.clip(1 - np.exp(-1.5 * m), 0, 0.92)
    # No light may reach the edge of the picture, or a straight cut shows.
    q = S // 4; y, x = np.mgrid[0:q, 0:q]; d = np.minimum(np.minimum(x, q - 1 - x), np.minimum(y, q - 1 - y)) / (q * 0.12)
    d = np.clip(d, 0, 1); alpha *= d * d * (3 - 2 * d)
    h = np.dstack([col, alpha]); H = Image.fromarray((h * 255).astype(np.uint8), 'RGBA').resize((S, S), Image.BICUBIC)
    base = Image.alpha_composite(base, H)
    base = Image.alpha_composite(base, line)
    base = Image.alpha_composite(base, im)
    # A little of the light also falls over the metal beside it.
    near = Image.fromarray((np.clip(np.asarray(small.filter(ImageFilter.GaussianBlur(S / 4 * 0.018))).astype(np.float32) * 0.55 * power, 0, 255)).astype(np.uint8)).resize((S, S), Image.BICUBIC)
    rgb = ImageChops.screen(base.convert('RGB'), near); al = base.getchannel('A'); base = rgb.convert('RGBA'); base.putalpha(al)
else:
    base = Image.alpha_composite(base, line)
    base = Image.alpha_composite(base, im)
# Shrink with the color weighted by how solid a pixel is, so no dark or light rim comes in.
p = np.asarray(base).astype(np.float32) / 255
p[..., :3] *= p[..., 3:]
ch = [np.asarray(Image.fromarray(p[..., i]).resize((size, size), Image.LANCZOS)) for i in range(4)]
al = np.clip(ch[3], 0, 1); c = np.stack([np.clip(v / np.maximum(al, 1e-3), 0, 1) for v in ch[:3]], -1)
res = Image.fromarray((np.dstack([c, al]) * 255 + 0.5).astype(np.uint8), 'RGBA')
res.save(out)
