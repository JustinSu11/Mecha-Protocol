"""The pictures of the three looks, as bright as the realistic ones on average, and the plugin: pack.py <out.rbxmx>"""
import sys, pathlib, numpy as np
from PIL import Image
from multiprocessing import Pool
F, H = "/tmp/lab/cliff/final/Ground", "/tmp/lab/paint/"
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
enc = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055)
load = lambda p: np.asarray(Image.open(p).convert("RGB").resize((1024, 1024), Image.LANCZOS), "f4") / 255
def as_bright(p, like):
    # more range from cool shade to warm light first, so that the brighter picture doesn't turn flat
    a = load(p); light = a.mean(2, keepdims=True); lo, hi = np.percentile(light[::4, ::4], [1, 99]); wide = np.clip((light - lo) / (hi - lo), 0, 1); wide = .5 * wide + .5 * wide * wide * (3 - 2 * wide)
    deep = .16 if "cliff" in p else .40; a = lin(np.clip(a * (deep + (1 - deep) * wide) / light, 0, 1)); goal = lin(load(like)).mean() * .95; low, high = .2, 3.0
    for _ in range(24):
        mid = (low + high) / 2; low, high = (mid, high) if (a ** mid).mean() > goal else (low, mid)
    print(p, "exponent", round(mid, 2), "mean", round(float((a ** mid).mean()), 3)); return enc(a ** mid)
def softer(p, strong):
    n = load(p) * 2 - 1; n[..., :2] *= strong; n /= np.linalg.norm(n, axis=2, keepdims=True); return n / 2 + .5
def text(job):
    import base64, zstandard
    name, how, p, extra = job; a = {"as": lambda: load(p), "bright": lambda: as_bright(p, extra), "soft": lambda: softer(p, extra)}[how]()
    a = (np.clip(a, 0, 1) * 255).round().astype(np.uint8) & (0xFC if how == "as" else 0xF8 if how == "bright" else 0xFC); Image.fromarray(a).save(f"/tmp/lab/paint/rbx/{name}.png")
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]); return name, base64.b64encode(zstandard.ZstdCompressor(level=12).compress(a.tobytes())).decode()
JOBS = [("color", "as", F + "CliffColor.png", 0), ("normal", "as", F + "CliffNormal.png", 0), ("earth", "as", F + "EarthColor.png", 0), ("earthnormal", "as", F + "EarthNormal.png", 0),
        ("overrock", "bright", H + "cliff_b.png", F + "CliffColor.png"), ("softrock", "soft", F + "CliffNormal.png", .45), ("overearth", "bright", H + "earth_b.png", F + "EarthColor.png"),
        ("softearth", "soft", F + "EarthNormal.png", .45), ("paintrock", "bright", H + "cliff_c.png", F + "CliffColor.png"), ("paintearth", "bright", H + "earth_c.png", F + "EarthColor.png")]
L = 199000
def item(kind, name, children="", source=None, value=None):
    props = f'<string name="Name">{name}</string>'
    if source is not None: props += f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>'
    if value is not None: props += f'<string name="Value"><![CDATA[{value}]]></string>'
    return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'
if __name__ == "__main__":
    body = item("Script", "Main", source=pathlib.Path("/tmp/lab/paint/rbx/Sheet.luau").read_text())
    with Pool(3) as pool:
        for name, t in pool.imap(text, JOBS): body += item("Folder", name, "".join(item("StringValue", str(i // L + 1), value=t[i:i + L]) for i in range(0, len(t), L)))
    out = pathlib.Path(sys.argv[1]); out.write_text(f'<roblox version="4">{item("Folder", "MechaMapSheet", body)}</roblox>'); print(out.stat().st_size // 1000, "KB")
