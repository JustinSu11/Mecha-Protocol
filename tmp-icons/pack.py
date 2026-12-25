"""Packs the 4 resource icons into MechaResources.rbxmx, and an empty place to run it in: python pack.py <docs/screens/icons>. Needs pillow, numpy, zstandard."""
import base64, pathlib, sys
import numpy as np, zstandard
from PIL import Image

HERE = pathlib.Path(__file__).parent
NAMES = {"Scrap": "scrap", "ScrapPile": "scrap-pile", "ScrapHeap": "scrap-heap", "Xp": "xp"}


def bleed(a):
    """Gives see-through pixels the color of their nearest neighbor, so that Roblox draws no dark edge when it scales the picture."""
    rgb, known = a[..., :3].astype(np.float32), a[..., 3] > 0
    while not known.all():
        total, count = np.zeros_like(rgb), np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(known, (dy, dx), (0, 1)).astype(np.float32)
            total += np.roll(rgb, (dy, dx), (0, 1)) * k[..., None]
            count += k
        new = ~known & (count > 0)
        rgb[new] = total[new] / count[new][:, None]
        known |= new
    return np.dstack([rgb.round().astype(np.uint8), a[..., 3]])


def item(kind, name, source=None, inside=""):
    text = f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>' if source else ""
    return f'<Item class="{kind}"><Properties><string name="Name">{name}</string>{text}</Properties>{inside}</Item>'


icons = ""
for name, file in NAMES.items():
    a = np.array(Image.open(pathlib.Path(sys.argv[1]) / f"{file}.png").convert("RGBA"))
    assert a.shape[0] == a.shape[1], file
    data = base64.b64encode(zstandard.ZstdCompressor(19).compress(bleed(a).tobytes())).decode()
    icons += item("ModuleScript", name, f'return {{ size = {a.shape[0]}, data = "{data}" }}')
main = (HERE / "main.luau").read_text(encoding="utf8")
out = item("Folder", "MechaResources", inside=item("Script", "Main", main) + item("Folder", "Icons", inside=icons))
(HERE / "MechaResources.rbxmx").write_text(f'<roblox version="4">{out}</roblox>', encoding="utf8")
mark = item("ServerStorage", "ServerStorage", inside=item("Folder", "MechaResourcesUpload"))
(HERE / "icons-upload.rbxlx").write_text(f'<roblox version="4">{mark}</roblox>', encoding="utf8")
(HERE / "names.txt").write_text("\n".join(NAMES) + "\n")
print(len(NAMES), "pictures", len(out) // 1024, "KB")
