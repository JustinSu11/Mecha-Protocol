"""python pictures.py <folder with yard_color.png and the others>: packs the yard's pictures for make.luau. Test only."""
import base64, os, sys
import numpy as np, zstandard
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures"); SIDE = 1024  # the largest EditableImage
os.makedirs(OUT, exist_ok=True)
for name in ("yard_color", "yard_normal", "yard_rough"):
    a = Image.open(f"{sys.argv[1]}/{name}.png").convert("RGB").resize((SIDE, SIDE), Image.LANCZOS).convert("RGBA")
    raw = zstandard.ZstdCompressor(level=19).compress(np.asarray(a).tobytes())
    open(f"{OUT}/{name}.txt", "wb").write(base64.b64encode(raw))
    print(name, a.size, len(raw) // 1000, "KB")
