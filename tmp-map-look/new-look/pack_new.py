"""Packs the new look of a map for NewLook.luau: python3 pack_new.py <look.json> <bake_rocks.py's folder> <ground_tiles.py's folder>
<rocks.json,own.json> <out.rbxmx>. After new_map.py, which puts the new kinds of ground into the map itself."""

import base64
import json
import os
import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import zstandard
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "look"))
from grade import AFTER, grade  # noqa: E402
from looks import BASE, enc, hx, lin  # noqa: E402
from round2 import look2  # noqa: E402

PAGE, GAP, LETTERS = 1024, 4, 190_000
# A point of the picture covers at least about this many studs, or a small face of a cliff takes as much memory as the arch.
FINE = 0.45
STUDS = 240
# Which picture each material of the ground shows, and its color: 1 leaves the picture as it is.
GROUND = dict(
    Sand=("sand", 1),
    Ground=("dry", (0.8, 0.74, 0.66)),
    Snow=("salt", 1),
    Sandstone=("rim", 1),
    Cobblestone=("gravel", 1),
    # Grayer than sand and rock, so a road is told by its color too and not only by how dark it is.
    Mud=("road", (0.27, 0.45, 0.39)),
    Salt=("road", (0.24, 0.41, 0.35)),
    # The yards of the places: brown and darker than a road, so that they can be told from it from the air.
    Asphalt=("road", (0.27, 0.27, 0.19)),
    LeafyGrass=("sand", 0.6),
)
# The rocks of the ground, with the color of the look's rock that each has. The picture's own light is about 0.72.
CLIFFS = dict(Rock=0, Slate=1, Basalt=2, Limestone=2)
# The pictures as Roblox needs them (grade.py), for sunny ground and for rock.
GRADE = json.loads((HERE / "grade.json").read_text())
# The terrain under the sheets keeps today's uploaded pictures. The color that the sand needs there comes from the bare terrain of the first try, and
# the light of a color grows with its square (12-27).
# Salt is nearly white: what makes the sand less red would make it green. So it only gets lighter.
BY = np.array(AFTER["ground"])
SALT = dict(salt=np.array([1.3, 1.3, 1.3]) / BY, rim=np.array([1.3, 1.5, 1.4]) / BY)
MEANS = pathlib.Path(os.environ.get("ARENAS_OUT", "/home/user/w/build") + "/pictures")
UNDER = dict(Sand="Sand", Ground="Gravel", Mud="Road", Salt="Road", Snow="Crust", Sandstone="Crust")
UNDER_SAND = np.array([0.21, 0.111, 0.12])
# What today's sand would need as a picture for the look that it has on the terrain: its own material makes it darker.
TODAY_SAND = np.array([0.127, 0.036, 0.043])
# The color of today's rock, which the stones that keep their mesh have.
TODAY = dict(rock="#d2827c")
# How much light the uploaded picture of rock leaves of a color.
ROCK_TEXTURE = 0.7


def packed(raw):
    text = base64.b64encode(zstandard.ZstdCompressor(level=17).compress(raw)).decode()
    return [text[i : i + LETTERS] for i in range(0, len(text), LETTERS)]


def pixels(a, blue=0xFC):
    """The three colors one after the other, in steps of 4. The blue of a normal map says little, so it takes steps of 16."""
    return packed(np.ascontiguousarray((a & np.array([0xFC, 0xFC, blue], "u1")).transpose(2, 0, 1)).tobytes())


def pair(color, normal):
    return pixels(color), pixels(normal, 0xF0)


def shape(p, n, uv):
    """Corners that are the same in everything count once. Blender's x, y, z are Roblox's x, -z, y."""
    p, n = p[:, [0, 2, 1]] * [1, 1, -1], n[:, [0, 2, 1]] * [1, 1, -1]
    q = np.c_[np.round(p * 64) / 64, np.round(n * 128) / 128, np.round(uv * 8192) / 8192].astype("<f4")
    known, at = np.unique(q, axis=0, return_inverse=True)
    faces = at.reshape(-1, 3)
    assert len(known) < 20000 and len(faces) < 20000, (len(known), len(faces))
    return packed(np.array([len(known), len(faces)], "<u4").tobytes() + known.tobytes() + faces.astype("<u2").tobytes())


def graded(picture, which, more=1):
    """In steps of 256 for each channel, because a table is quick."""
    levels = lin(np.arange(256)[:, None].repeat(3, 1) / 255)
    table = np.uint8(enc(np.clip(grade(GRADE[which], levels) * more, 0, 1)) * 255 + 0.5)
    a = np.asarray(picture)
    return Image.fromarray(np.stack([table[a[..., c], c] for c in range(3)], -1))


def pages(job):
    """The planes of a rock on pages of 1,024, the most that an EditableImage can have. Each page is a mesh of its own."""
    name, folder = job
    z = np.load(f"{folder}/{name}.npz")
    both = [Image.open(f"{folder}/{name}{end}.png").convert("RGB") for end in ("", "-normal")]
    both[0] = graded(both[0], "rock")
    v, n, region = z["v"][z["t"]], z["n"], z["region"]
    uv = z["uv"].astype("f8").copy()
    uv[..., 1] = 1 - uv[..., 1]
    size = both[0].width
    q = uv * size
    a, b = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    real = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1).sum()
    texel = (real / np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()) ** 0.5
    if size > PAGE and texel < FINE:
        both, size = [im.resize((PAGE, PAGE), Image.LANCZOS) for im in both], PAGE
    both = [np.asarray(im) for im in both]
    if size <= PAGE:
        mesh = shape(v.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2))
        return name, [(name, size, *pair(*both), mesh)], texel
    uv *= size
    # A mesh is at most 2,048 studs wide, so a very large rock is cut in the middle.
    middle = v.mean(1)[:, 0]
    side = middle > v[..., 0].mean() if np.ptp(v.reshape(-1, 3), axis=0).max() > 2000 else np.zeros(len(v), bool)
    count, boxes = np.bincount(region), {}
    for r in np.unique(region):
        p = uv[region == r].reshape(-1, 2)
        boxes[r] = np.floor(p.min(0)).astype(int) - GAP, np.ceil(p.max(0)).astype(int) + GAP, bool(side[region == r].mean() > 0.5)
    sheets, spot = [], {}
    for r in sorted(boxes, key=lambda r: -(boxes[r][1] - boxes[r][0])[1]):
        w, h = boxes[r][1] - boxes[r][0]
        k = min(1, (PAGE - 1) / max(w, h))
        w, h = int(np.ceil(w * k)), int(np.ceil(h * k))
        for i, (half, load, shelves) in enumerate(sheets):
            if half != boxes[r][2] or load[0] + count[r] > 13000:
                continue
            row = next((s for s in shelves if s[1] >= h and s[2] + w <= PAGE), None)
            used = sum(s[1] for s in shelves)
            if row is None and used + h <= PAGE:
                row = [used, h, 0]
                shelves.append(row)
            if row is not None:
                break
        else:
            row, i = [0, h, 0], len(sheets)
            sheets.append((boxes[r][2], [0], [row]))
        spot[r] = i, row[2], row[0], k
        row[2] += w
        sheets[i][1][0] += count[r]
    out = []
    for i in range(len(sheets)):
        new, mine = uv.copy(), np.zeros(len(v), bool)
        made = [np.full((PAGE, PAGE, 3), fill, "u1") for fill in ((0, 0, 0), (128, 128, 255))]
        for r, (page, x, y, k) in spot.items():
            if page != i:
                continue
            lo, hi, _ = boxes[r]
            rows, columns = (np.clip(np.arange(lo[d], hi[d]), 0, size - 1) for d in (1, 0))
            for picture, whole in zip(made, both):
                cut = whole[np.ix_(rows, columns)]
                if k < 1:
                    to = int(np.ceil(cut.shape[1] * k)), int(np.ceil(cut.shape[0] * k))
                    cut = np.asarray(Image.fromarray(cut).resize(to, Image.LANCZOS))
                cut = cut[: PAGE - y, : PAGE - x]
                picture[y : y + cut.shape[0], x : x + cut.shape[1]] = cut
            f = region == r
            mine |= f
            new[f] = (uv[f] - lo) * k + [x, y]
        f = np.nonzero(mine)[0]
        mesh = shape(v[f].reshape(-1, 3), n[f].reshape(-1, 3), new[f].reshape(-1, 2) / PAGE)
        out.append((f"{name}_{i}", PAGE, *pair(*made), mesh))
    return name, out, texel


def tile(job):
    """The cliffs' picture is gray and gets its color from the layers, so it stays as it is."""
    name, folder = job
    color, bumps = (Image.open(f"{folder}/{name}{end}.png").convert("RGB") for end in ("", "-normal"))
    color = np.asarray(color if name == "cliff" else graded(color, "ground", SALT.get(name, 1)))
    return name, *pair(color, np.asarray(bumps)), lin(color / 255).reshape(-1, 3).mean(0)


def item(kind, name, children="", source=None, value=None):
    props = f'<string name="Name">{name}</string>'
    if source is not None:
        props += f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>'
    if value is not None:
        props += f'<string name="Value"><![CDATA[{value}]]></string>'
    return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'


def long(name, parts):
    return item("Folder", name, "".join(item("StringValue", str(i + 1), value=part) for i, part in enumerate(parts)))


def main(look, rocks, tiles, lists, out):
    k = {**BASE, **look2(json.loads(pathlib.Path(look).read_text()))}
    about = {}
    for path in lists.split(","):
        about |= json.loads(pathlib.Path(path).read_text())
    names = [f.stem for f in sorted(pathlib.Path(rocks).glob("*.npz"))]
    used = sorted({tile for tile, _ in GROUND.values()} | {"cliff"})
    with Pool(4) as pool:
        done = pool.map(pages, [(n, rocks) for n in names], chunksize=1)
        made = pool.map(tile, [(n, tiles) for n in used])
    body, models = [], ""
    three = lambda q: "{ " + ", ".join(f"{float(v):.4f}" for v in q) + " }"
    vector = lambda q: "Vector3.new(" + ", ".join(f"{v:.3f}" for v in q) + ")"
    for name, sheets, _ in done:
        for piece, _, color, bumps, mesh in sheets:
            body += [long(f"image_{piece}", color), long(f"bumps_{piece}", bumps), long(f"mesh_{piece}", mesh)]
        first, _, _, _, size, middle = about[name]["parts"][0]
        parts = ", ".join(f'["{q[0]}"] = true' for q in about[name]["parts"])
        cut = ", ".join(f'{{ "{q[0]}", {q[1]} }}' for q in sheets)
        models += f'\t\t{name} = {{ mesh = "{first}", size = {vector(size)}, middle = {vector(middle)}, '
        models += f"names = {{ {parts} }}, pages = {{ {cut} }} }},\n"
    for name, color, bumps, _ in made:
        body += [long(f"tile_{name}", color), long(f"tilebumps_{name}", bumps)]
    pal = [hx(h) for h in k["rock"]]
    means = {name: mean for name, _, _, mean in made}
    ground = {m: (t, np.ones(3) * light) for m, (t, light) in GROUND.items()}
    # Closer to each other than on the rocks: the layers of the terrain are cells of 4 studs, and a strong step shows them as blocks.
    soft = np.mean(pal, 0) + 0.5 * (np.array(pal) - np.mean(pal, 0))
    ground |= {m: ("cliff", np.minimum(grade(GRADE["rock"], soft[i]) / 0.72, 1)) for m, i in CLIFFS.items()}
    old = {t: lin(np.asarray(Image.open(MEANS / f"Ground{t}Color.png").convert("RGB")) / 255).reshape(-1, 3).mean(0) for t in ("Sand", "Gravel", "Road", "Crust", "Rock")}
    lines = ""
    for m, (t, c) in ground.items():
        own = means[t] * c
        # A cliff stands steep and gets less light, on the terrain as well.
        under = own / means["sand"] * old["Sand"] / old[UNDER.get(m, "Rock" if m in CLIFFS else "Gravel")]
        under = np.minimum(UNDER_SAND * under**0.5, 1)
        lines += f'\t\t{m} = {{ tile = "{t}", color = {three(c)}, mean = {three(own)}, under = {three(under)} }},\n'
    stone = grade(GRADE["rock"], np.mean(pal, 0) * 0.85) / (hx(TODAY["rock"]) * ROCK_TEXTURE)
    sand = means["sand"] / AFTER["ground"] / TODAY_SAND
    plan = "return {\n"
    plan += f"\tstuds = {STUDS},\n"
    plan += f"\tstone = {three(stone)},\n"
    plan += f"\tsand = {three(sand)},\n"
    plan += "\tstones = { Rock = true, Slate = true, Basalt = true, Limestone = true },\n"
    plan += "\tloose = { Sand = true, Ground = true, Mud = true, Salt = true, Cobblestone = true, Sandstone = true },\n"
    plan += f"\tground = {{\n{lines}\t}},\n\tmodels = {{\n{models}\t}},\n}}\n"
    scripts = item("Script", "Main", source=(HERE / "NewLook.luau").read_text()) + item("ModuleScript", "Plan", source=plan)
    pathlib.Path(out).write_text(f'<roblox version="4">{item("Folder", "MechaMapNew", scripts + "".join(body))}</roblox>')
    print(round(pathlib.Path(out).stat().st_size / 1e6, 1), "MB,", sum(len(d[1]) for d in done), "pages")
    print({name: (len(sheets), round(float(texel), 2)) for name, sheets, texel in done})


if __name__ == "__main__":
    main(*sys.argv[1:])
